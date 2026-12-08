import os
import shutil
from typing import Optional
from fastapi import APIRouter, Depends, UploadFile, File

from app.services.disease_service import diagnose_leaf_image
from app.services.translation_service import translate_dict
from app.services import auth_service

router = APIRouter(prefix="/disease", tags=["Disease Detection"])

UPLOAD_FOLDER = os.path.join("app", "static", "uploads")


@router.post("/detect")
def detect_disease(
    file: UploadFile = File(...),
    lang: str = "en",
    user: Optional[dict] = Depends(auth_service.get_optional_user),
):
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)
    safe_name = os.path.basename(file.filename or "leaf.jpg")
    save_path = os.path.join(UPLOAD_FOLDER, safe_name)

    with open(save_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    result = diagnose_leaf_image(save_path)
    if user:
        auth_service.save_disease_log(user["id"], safe_name, result)
    return translate_dict(result, lang, fields=["disease", "symptoms", "treatment", "prevention", "medicine"])
