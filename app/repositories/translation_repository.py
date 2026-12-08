from threading import Lock
import requests
from deep_translator import GoogleTranslator

_CACHE: dict[tuple[str, str, str], str] = {}
_CACHE_LOCK = Lock()
_HTTP = requests.Session()
_GTX_URL = "https://translate.googleapis.com/translate_a/single"

# Fallback table of widely used languages (used if offline or metadata lookup fails)
FALLBACK_LANGUAGES: dict[str, str] = {
    "afrikaans": "af",
    "albanian": "sq",
    "amharic": "am",
    "arabic": "ar",
    "armenian": "hy",
    "assamese": "as",
    "azerbaijani": "az",
    "basque": "eu",
    "belarusian": "be",
    "bengali": "bn",
    "bhojpuri": "bho",
    "bosnian": "bs",
    "bulgarian": "bg",
    "catalan": "ca",
    "cebuano": "ceb",
    "chinese (simplified)": "zh-CN",
    "chinese (traditional)": "zh-TW",
    "croatian": "hr",
    "czech": "cs",
    "danish": "da",
    "dogri": "doi",
    "dutch": "nl",
    "english": "en",
    "esperanto": "eo",
    "estonian": "et",
    "filipino": "tl",
    "finnish": "fi",
    "french": "fr",
    "galician": "gl",
    "georgian": "ka",
    "german": "de",
    "greek": "el",
    "gujarati": "gu",
    "haitian creole": "ht",
    "hausa": "ha",
    "hebrew": "iw",
    "hindi": "hi",
    "hmong": "hmn",
    "hungarian": "hu",
    "icelandic": "is",
    "igbo": "ig",
    "indonesian": "id",
    "irish": "ga",
    "italian": "it",
    "japanese": "ja",
    "javanese": "jw",
    "kannada": "kn",
    "kazakh": "kk",
    "khmer": "km",
    "konkani": "gom",
    "korean": "ko",
    "kurdish (kurmanji)": "ku",
    "kyrgyz": "ky",
    "lao": "lo",
    "latin": "la",
    "latvian": "lv",
    "lithuanian": "lt",
    "luxembourgish": "lb",
    "macedonian": "mk",
    "maithili": "mai",
    "malagasy": "mg",
    "malay": "ms",
    "malayalam": "ml",
    "maltese": "mt",
    "maori": "mi",
    "marathi": "mr",
    "meiteilon (manipuri)": "mni-Mtei",
    "mongolian": "mn",
    "myanmar (burmese)": "my",
    "nepali": "ne",
    "norwegian": "no",
    "odia (oriya)": "or",
    "pashto": "ps",
    "persian": "fa",
    "polish": "pl",
    "portuguese": "pt",
    "punjabi": "pa",
    "romanian": "ro",
    "russian": "ru",
    "samoan": "sm",
    "sanskrit": "sa",
    "scots gaelic": "gd",
    "serbian": "sr",
    "sesotho": "st",
    "shona": "sn",
    "sindhi": "sd",
    "sinhala": "si",
    "slovak": "sk",
    "slovenian": "sl",
    "somali": "so",
    "spanish": "es",
    "sundanese": "su",
    "swahili": "sw",
    "swedish": "sv",
    "tajik": "tg",
    "tamil": "ta",
    "telugu": "te",
    "thai": "th",
    "turkish": "tr",
    "ukrainian": "uk",
    "urdu": "ur",
    "uyghur": "ug",
    "uzbek": "uz",
    "vietnamese": "vi",
    "welsh": "cy",
    "xhosa": "xh",
    "yiddish": "yi",
    "yoruba": "yo",
    "zulu": "zu",
}

_SUPPORTED_MAP: dict[str, str] | None = None


def get_supported_languages() -> dict[str, str]:
    """Returns {language_name_lowercase: code} for all 130+ supported languages."""
    global _SUPPORTED_MAP
    if _SUPPORTED_MAP is not None:
        return _SUPPORTED_MAP
    try:
        langs = GoogleTranslator().get_supported_languages(as_dict=True)
        if isinstance(langs, dict) and langs:
            _SUPPORTED_MAP = {k.lower(): v for k, v in langs.items()}
            return _SUPPORTED_MAP
    except Exception:
        pass
    _SUPPORTED_MAP = dict(FALLBACK_LANGUAGES)
    return _SUPPORTED_MAP


def _gtx_translate(text: str, target_lang: str, source_lang: str = "auto") -> str | None:
    try:
        resp = _HTTP.get(
            _GTX_URL,
            params={
                "client": "gtx",
                "sl": source_lang or "auto",
                "tl": target_lang,
                "dt": "t",
                "q": text,
            },
            timeout=10,
        )
        if resp.status_code == 200:
            data = resp.json()
            if isinstance(data, list) and data and isinstance(data[0], list):
                joined = "".join(seg[0] for seg in data[0] if isinstance(seg, list) and seg and seg[0])
                if joined.strip():
                    return joined
    except Exception as e:
        print(f"GTX translate error ({source_lang}->{target_lang}): {e}")
    return None


def translate_text(text: str, target_lang: str, source_lang: str = "en") -> str:
    if not text or not str(text).strip():
        return text
    if not target_lang or (target_lang == source_lang):
        return text

    key = (source_lang or "auto", target_lang, text)
    with _CACHE_LOCK:
        if key in _CACHE:
            return _CACHE[key]

    result = _gtx_translate(text, target_lang, source_lang or "auto")
    if not result:
        try:
            result = GoogleTranslator(source=source_lang or "auto", target=target_lang).translate(text)
        except Exception as e:
            print(f"Translation fallback ({source_lang}->{target_lang}): {e}")
            result = None

    if isinstance(result, str) and result.strip():
        with _CACHE_LOCK:
            if len(_CACHE) > 6000:
                _CACHE.clear()
            _CACHE[key] = result
        return result
    return text


def translate_batch(texts: list[str], target_lang: str, source_lang: str = "en") -> list[str]:
    if not texts:
        return []
    if not target_lang or (target_lang == source_lang):
        return list(texts)

    results = list(texts)
    missing_indices: list[int] = []
    missing_texts: list[str] = []

    with _CACHE_LOCK:
        for idx, t in enumerate(texts):
            if not t or not str(t).strip():
                continue
            key = (source_lang or "auto", target_lang, t)
            if key in _CACHE:
                results[idx] = _CACHE[key]
            else:
                missing_indices.append(idx)
                missing_texts.append(t)

    if not missing_texts:
        return results

    sep = "\n@@\n"
    chunk_size = 22
    for start in range(0, len(missing_texts), chunk_size):
        chunk = [t.replace("@@", " ") for t in missing_texts[start:start + chunk_size]]
        orig_chunk = missing_texts[start:start + chunk_size]
        chunk_indices = missing_indices[start:start + chunk_size]

        translated_chunk = None
        joined_out = _gtx_translate(sep.join(chunk), target_lang, source_lang or "auto")
        if joined_out:
            parts = [p.strip() for p in joined_out.split("@@")]
            if len(parts) == len(chunk):
                translated_chunk = parts

        if not translated_chunk:
            translated_chunk = [translate_text(item, target_lang, source_lang) for item in orig_chunk]

        with _CACHE_LOCK:
            if len(_CACHE) > 6000:
                _CACHE.clear()
            for orig_idx, orig_txt, trans_txt in zip(chunk_indices, orig_chunk, translated_chunk):
                final_txt = trans_txt if isinstance(trans_txt, str) and trans_txt.strip() else orig_txt
                results[orig_idx] = final_txt
                _CACHE[(source_lang or "auto", target_lang, orig_txt)] = final_txt

    return results
