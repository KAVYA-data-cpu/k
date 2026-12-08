from app.repositories import translation_repository

# Core code -> display name mapping (augmented dynamically by 130+ GoogleTranslator languages)
SUPPORTED_LANGUAGES: dict[str, str] = {
    code: name.title()
    for name, code in translation_repository.FALLBACK_LANGUAGES.items()
}

# Reverse lookup: "telugu" -> "te", "hindi" -> "hi", etc.
NAME_TO_CODE: dict[str, str] = {
    name.lower(): code for code, name in SUPPORTED_LANGUAGES.items()
}


def _all_lang_maps() -> tuple[dict[str, str], dict[str, str]]:
    name_to_code = dict(translation_repository.get_supported_languages())
    code_to_name: dict[str, str] = {}
    for name, code in name_to_code.items():
        code_to_name[code.lower()] = name.title()
        # Preserve canonical casing like zh-CN / zh-TW
        code_to_name[code] = name.title()
    return code_to_name, name_to_code


def _normalize_lang(target_lang: str) -> str:
    if not target_lang:
        return "en"
    raw = target_lang.strip()
    lower = raw.lower()
    if lower in ("auto", "default"):
        return "en"

    code_to_name, name_to_code = _all_lang_maps()

    # Exact code match (e.g. "hi", "te", "zh-CN")
    for name, code in name_to_code.items():
        if code.lower() == lower:
            return code
        if name == lower:
            return code

    # Handle BCP-47 tags like "te-IN", "hi-IN", "es-ES", "pt-BR"
    if "-" in raw or "_" in raw:
        sep = "-" if "-" in raw else "_"
        base = raw.split(sep)[0].lower()
        for _, code in name_to_code.items():
            if code.lower() == base:
                return code

    if lower in SUPPORTED_LANGUAGES:
        return lower
    if lower in NAME_TO_CODE:
        return NAME_TO_CODE[lower]

    # Allow valid 2-letter ISO code passthrough
    if len(lower) == 2 and lower.isalpha():
        return lower
    return "en"


def get_language_display_name(code: str) -> str:
    norm = _normalize_lang(code)
    code_to_name, _ = _all_lang_maps()
    return code_to_name.get(norm) or code_to_name.get(norm.lower()) or SUPPORTED_LANGUAGES.get(norm, norm.upper())


def list_languages() -> list[dict]:
    _, name_to_code = _all_lang_maps()
    items = []
    seen = set()
    for name, code in sorted(name_to_code.items(), key=lambda kv: kv[0]):
        if code in seen:
            continue
        seen.add(code)
        items.append({"code": code, "name": name.title()})
    return items


def translate_dict(data: dict, target_lang: str, fields: list[str]) -> dict:
    target_lang = _normalize_lang(target_lang)

    translated = dict(data)
    for field in fields:
        if field in translated and isinstance(translated[field], str):
            translated[field] = translation_repository.translate_text(translated[field], target_lang, source_lang="en")

    translated["language"] = get_language_display_name(target_lang)
    translated["language_code"] = target_lang
    return translated


def translate_texts(texts: list[str], target_lang: str, source_lang: str = "en") -> list[str]:
    norm_target = _normalize_lang(target_lang)
    norm_source = "auto" if (source_lang or "").lower() == "auto" else _normalize_lang(source_lang or "en")
    return translation_repository.translate_batch(texts, norm_target, source_lang=norm_source)
