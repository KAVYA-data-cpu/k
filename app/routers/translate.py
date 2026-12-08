from typing import Optional
from fastapi import APIRouter
from pydantic import BaseModel

from app.repositories import translation_repository
from app.services import translation_service

router = APIRouter(prefix="/translate", tags=["Translation"])


class TranslateRequest(BaseModel):
    text: Optional[str] = None
    texts: Optional[list[str]] = None
    target_lang: str = "en"
    source_lang: Optional[str] = "en"


@router.get("/languages")
def get_languages():
    return {
        "languages": translation_service.list_languages(),
        "count": len(translation_service.list_languages()),
    }


@router.post("")
def translate_payload(req: TranslateRequest):
    target = translation_service._normalize_lang(req.target_lang)
    source = "auto" if (req.source_lang or "").lower() == "auto" else translation_service._normalize_lang(req.source_lang or "en")

    if req.texts is not None:
        translated_list = translation_service.translate_texts(req.texts, target, source_lang=source)
        return {
            "target_lang": target,
            "language": translation_service.get_language_display_name(target),
            "translations": translated_list,
        }

    text = req.text or ""
    translated = translation_repository.translate_text(text, target, source_lang=source)
    return {
        "target_lang": target,
        "language": translation_service.get_language_display_name(target),
        "translated_text": translated,
    }
