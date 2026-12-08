from typing import Optional
from fastapi import APIRouter, Depends

from app.schemas.crop_schema import CropInput
from app.services.predictor import predict_crop
from app.services.database_service import save_prediction
from app.services.history_service import get_history
from app.services.weather_service import get_weather
from app.services import auth_service

router = APIRouter()


@router.post("/predict")
def predict(data: CropInput, user: Optional[dict] = Depends(auth_service.get_optional_user)):

    # Predict the crop (doesn't depend on weather)
    crop = predict_crop(data)

    # Fetch weather data for the city - wrapped so a weather
    # failure doesn't block the prediction from being saved/returned
    try:
        weather = get_weather(data.city)
    except Exception as e:
        weather = {"error": str(e)}

    # Save prediction into PostgreSQL scoped to logged-in farmer if authenticated
    save_prediction(data, crop, user_id=user["id"] if user else None)

    return {
        "recommended_crop": crop,
        "weather": weather,
        "message": "Prediction saved successfully."
    }


@router.get("/history")
def history(user: Optional[dict] = Depends(auth_service.get_optional_user)):
    return get_history(user_id=user["id"] if user else None)
