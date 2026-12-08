from typing import Optional
from fastapi import APIRouter, Depends, HTTPException

from app.schemas.fertilizer_schema import FertilizerInput
from app.services.fertilizer_service import predict_fertilizer
from app.services.fertilizer_database_service import save_fertilizer_prediction
from app.services.fertilizer_history_service import get_fertilizer_history
from app.services import auth_service

router = APIRouter()


@router.post("/fertilizer/predict")
def fertilizer_prediction(data: FertilizerInput, user: Optional[dict] = Depends(auth_service.get_optional_user)):
    try:
        fertilizer, weather = predict_fertilizer(data)
    except ValueError as e:
        raise HTTPException(status_code=502, detail=str(e))

    save_fertilizer_prediction(data, weather, fertilizer, user_id=user["id"] if user else None)

    return {
        "recommended_fertilizer": fertilizer,
        "temperature": weather["temperature"],
        "humidity": weather["humidity"],
        "message": "Prediction saved successfully.",
    }


@router.get("/fertilizer/history")
def fertilizer_history(user: Optional[dict] = Depends(auth_service.get_optional_user)):
    return get_fertilizer_history(user_id=user["id"] if user else None)
