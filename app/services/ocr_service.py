"""
ocr_service.py — Fast multi-engine OCR for digital/scanned PDFs and images.

Priority order for scanned images / PDFs:
  1. PyMuPDF native text layer (instant for digital PDFs)
  2. Tesseract CLI (if installed)
  3. Windows Built-in WinRT OCR (Windows 10/11, ~2s for multi-page PDFs)
  4. EasyOCR (resized fallback)
"""
import importlib.util
import os
import shutil
import subprocess
import sys
import tempfile
import pymupdf as fitz  # PyMuPDF
from PIL import Image

try:
    import pytesseract
    _PYTESSERACT_IMPORTED = True
except ImportError:
    _PYTESSERACT_IMPORTED = False

_EASYOCR_AVAILABLE = importlib.util.find_spec("easyocr") is not None
_easyocr_reader = None

IMAGE_EXTENSIONS = {'.png', '.jpg', '.jpeg', '.bmp', '.tiff', '.webp'}
PDF_EXTENSIONS = {'.pdf'}
SUPPORTED_EXTENSIONS = IMAGE_EXTENSIONS | PDF_EXTENSIONS

_PS_WIN_OCR = r"""
param([Parameter(ValueFromRemainingArguments=$true)][string[]]$Paths)
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Runtime.WindowsRuntime
$null = [Windows.Media.Ocr.OcrEngine, Windows.Foundation, ContentType=WindowsRuntime]
$null = [Windows.Graphics.Imaging.BitmapDecoder, Windows.Foundation, ContentType=WindowsRuntime]
$null = [System.IO.WindowsRuntimeStreamExtensions]
$asTask = ([System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object {
    $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1'
})[0]
function Await($op, $t) { $asTask.MakeGenericMethod($t).Invoke($null, @($op)).GetAwaiter().GetResult() }
$engine = [Windows.Media.Ocr.OcrEngine]::TryCreateFromUserProfileLanguages()
if ($null -eq $engine) { exit 2 }
foreach ($imgPath in $Paths) {
    $fs = [System.IO.File]::OpenRead($imgPath)
    try {
        $stream = [System.IO.WindowsRuntimeStreamExtensions]::AsRandomAccessStream($fs)
        try {
            $dec = Await ([Windows.Graphics.Imaging.BitmapDecoder]::CreateAsync($stream)) ([Windows.Graphics.Imaging.BitmapDecoder])
            $bmp = Await ($dec.GetSoftwareBitmapAsync()) ([Windows.Graphics.Imaging.SoftwareBitmap])
            $res = Await ($engine.RecognizeAsync($bmp)) ([Windows.Media.Ocr.OcrResult])
            foreach ($line in $res.Lines) { Write-Output $line.Text }
            Write-Output ""
        } finally {
            $stream.Dispose()
        }
    } finally {
        $fs.Dispose()
    }
}
"""


def _tesseract_cmd() -> str | None:
    if not _PYTESSERACT_IMPORTED:
        return None
    found = shutil.which("tesseract")
    if found:
        return found
    for candidate in (
        r"C:\Program Files\Tesseract-OCR\tesseract.exe",
        r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
    ):
        if os.path.exists(candidate):
            pytesseract.pytesseract.tesseract_cmd = candidate
            return candidate
    return None


def _win_ocr_batch(image_paths: list[str]) -> str | None:
    if sys.platform != "win32" or not image_paths:
        return None
    ps_path = None
    try:
        abs_imgs = [os.path.abspath(p) for p in image_paths]
        with tempfile.NamedTemporaryFile(mode="w", suffix=".ps1", delete=False, encoding="utf-8") as tmp:
            ps_path = tmp.name
            tmp.write(_PS_WIN_OCR)
        res = subprocess.run(
            ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", ps_path, *abs_imgs],
            capture_output=True,
            text=True,
            timeout=45,
        )
        if res.returncode == 0 and res.stdout.strip():
            return res.stdout.strip()
    except Exception as e:
        print(f"Windows OCR error: {e}")
    finally:
        if ps_path and os.path.exists(ps_path):
            try:
                os.remove(ps_path)
            except OSError:
                pass
    return None


def _easyocr_image(image_path: str) -> str | None:
    global _easyocr_reader
    if not _EASYOCR_AVAILABLE:
        return None
    try:
        import easyocr
        if _easyocr_reader is None:
            _easyocr_reader = easyocr.Reader(['en'], gpu=False)
        # Resize very large scans to keep CPU inference fast
        with Image.open(image_path) as im:
            if max(im.size) > 1250:
                im = im.convert("RGB")
                im.thumbnail((1250, 1250))
                with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as tmp:
                    resized_path = tmp.name
                try:
                    im.save(resized_path)
                    results = _easyocr_reader.readtext(resized_path, detail=0)
                    return "\n".join(results)
                finally:
                    if os.path.exists(resized_path):
                        os.remove(resized_path)
        results = _easyocr_reader.readtext(image_path, detail=0)
        return "\n".join(results)
    except Exception as e:
        print(f"EasyOCR error: {e}")
        return None


def _extract_text_from_images(image_paths: list[str]) -> str:
    if not image_paths:
        return ""

    # 1. Tesseract if binary is actually installed
    if _tesseract_cmd():
        try:
            parts = [pytesseract.image_to_string(Image.open(p)) for p in image_paths]
            joined = "\n".join(parts).strip()
            if joined:
                return joined
        except Exception:
            pass

    # 2. Fast Windows Built-in WinRT OCR (~1-2s per document)
    win_txt = _win_ocr_batch(image_paths)
    if win_txt:
        return win_txt

    # 3. EasyOCR fallback
    parts = []
    for p in image_paths:
        txt = _easyocr_image(p)
        if txt:
            parts.append(txt)
    if parts:
        return "\n".join(parts)

    return "Could not extract readable text from this file."


def _extract_text_from_image(image_path: str) -> str:
    return _extract_text_from_images([image_path])


def _extract_text_from_pdf_native(pdf_path: str) -> str:
    """Use PyMuPDF's native text layer (no OCR needed for digital PDFs)."""
    text_parts = []
    doc = fitz.open(pdf_path)
    try:
        for page in doc:
            text_parts.append(page.get_text())
    finally:
        doc.close()
    return "\n".join(text_parts)


def _extract_text_from_pdf_ocr(pdf_path: str) -> str:
    """Render pages to PNG and OCR them in one fast batch."""
    tmp_paths: list[str] = []
    doc = fitz.open(pdf_path)
    try:
        max_pages = min(len(doc), 8)
        for page_index in range(max_pages):
            page = doc.load_page(page_index)
            pixmap = page.get_pixmap(dpi=150)
            with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as tmp:
                tmp_path = tmp.name
            pixmap.save(tmp_path)
            tmp_paths.append(tmp_path)
    finally:
        doc.close()

    try:
        return _extract_text_from_images(tmp_paths)
    finally:
        for tmp_path in tmp_paths:
            if os.path.exists(tmp_path):
                try:
                    os.remove(tmp_path)
                except OSError:
                    pass


def _extract_text_from_pdf(pdf_path: str) -> str:
    text = _extract_text_from_pdf_native(pdf_path)
    if text.strip():
        return text
    return _extract_text_from_pdf_ocr(pdf_path)


def extract_text(file_path: str) -> str:
    ext = os.path.splitext(file_path)[1].lower()

    if ext in PDF_EXTENSIONS:
        return _extract_text_from_pdf(file_path)

    if ext in IMAGE_EXTENSIONS:
        return _extract_text_from_image(file_path)

    raise ValueError(
        f"Unsupported file type '{ext or 'unknown'}'. Please upload a PDF or an image (PNG/JPG)."
    )
