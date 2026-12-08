import os
import re
import uuid
from gtts import gTTS
from gtts.lang import tts_langs

OUTPUT_FOLDER = os.path.join("app", "static", "audio")
_GTTS_LANGS = None


def _get_gtts_langs() -> dict[str, str]:
    global _GTTS_LANGS
    if _GTTS_LANGS is None:
        try:
            _GTTS_LANGS = tts_langs()
        except Exception:
            _GTTS_LANGS = {"en": "English", "hi": "Hindi", "te": "Telugu", "ta": "Tamil"}
    return _GTTS_LANGS


def resolve_gtts_lang(lang: str | None) -> str:
    langs = _get_gtts_langs()
    if not lang:
        return "en"
    raw = lang.strip()
    if raw in langs:
        return raw
    lower = raw.lower()
    for code in langs:
        if code.lower() == lower:
            return code
    if "-" in raw or "_" in raw:
        sep = "-" if "-" in raw else "_"
        base = raw.split(sep)[0].lower()
        if base in langs:
            return base
    # Map common aliases
    aliases = {"he": "iw", "jv": "jw", "fil": "tl", "zh": "zh-CN", "zh-hans": "zh-CN", "zh-hant": "zh-TW"}
    mapped = aliases.get(lower)
    if mapped and mapped in langs:
        return mapped
    return "en"


def clean_text_for_speech(text: str) -> str:
    if not text:
        return ""
    # Strip markdown headers, bold, italics, bullets, links, HTML
    s = re.sub(r"#{1,6}\s*", "", text)
    s = re.sub(r"\*+|_+", "", s)
    s = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", s)
    s = re.sub(r"`{1,3}.*?`{1,3}", "", s, flags=re.DOTALL)
    s = re.sub(r"<[^>]+>", "", s)
    s = re.sub(r"[\r\n]+", ". ", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s


def synthesize_speech(text: str, lang: str = "en") -> str:
    os.makedirs(OUTPUT_FOLDER, exist_ok=True)
    clean_txt = clean_text_for_speech(text)
    if not clean_txt:
        clean_txt = "Smart Agriculture Assistant speech synthesis complete."

    filename = f"{uuid.uuid4()}.mp3"
    filepath = os.path.join(OUTPUT_FOLDER, filename)
    gtts_code = resolve_gtts_lang(lang)

    try:
        tts = gTTS(text=clean_txt[:1500], lang=gtts_code)
        tts.save(filepath)
    except Exception as e:
        print(f"gTTS synthesis error ({gtts_code}): {e}")
        tts = gTTS(text=clean_txt[:1000] if gtts_code == "en" else "Smart Agriculture Assistant audio advisory.", lang="en")
        tts.save(filepath)

    return filepath
