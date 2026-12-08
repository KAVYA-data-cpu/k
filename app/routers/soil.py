import os
import shutil
from typing import Optional

from fastapi import APIRouter, Depends, UploadFile, File, HTTPException

from app.services.ocr_service import extract_text, SUPPORTED_EXTENSIONS
from app.services.soil_service import extract_soil_values
from app.services import auth_service

router = APIRouter()


@router.post("/soil/upload")
def upload_soil_report(
    file: UploadFile = File(...),
    user: Optional[dict] = Depends(auth_service.get_optional_user),
):
    ext = os.path.splitext(file.filename or "")[1].lower()

    if ext not in SUPPORTED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type '{ext or 'unknown'}'. Please upload a PDF or an image (PNG/JPG).",
        )

    os.makedirs("uploads", exist_ok=True)
    safe_name = os.path.basename(file.filename or "soil_report.pdf")
    file_path = os.path.join("uploads", safe_name)
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    try:
        text = extract_text(file_path)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    soil_values = extract_soil_values(text)
    if user:
        auth_service.save_soil_report_log(user["id"], safe_name, soil_values, text)

    return {
        "ocr_text": text,
        "soil_values": soil_values,
    }
