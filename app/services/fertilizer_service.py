import joblib
import pandas as pd

from app.services.weather_service import get_weather

model = joblib.load("models/fertilizer_model.pkl")
soil_encoder = joblib.load("models/soil_encoder.pkl")
crop_encoder = joblib.load("models/crop_encoder.pkl")
fertilizer_encoder = joblib.load("models/fertilizer_encoder.pkl")

_SOIL_ALIASES = {c.lower(): c for c in soil_encoder.classes_}
_CROP_ALIASES = {c.lower(): c for c in crop_encoder.classes_}
_CROP_ALIASES.update({
    "rice": "Paddy",
    "corn": "Maize",
    "groundnut": "Ground Nuts",
    "peanut": "Ground Nuts",
    "millet": "Millets",
    "pulse": "Pulses",
    "chickpea": "Pulses",
    "lentil": "Pulses",
})


def _resolve_soil(raw: str) -> str:
    key = (raw or "").strip().lower()
    if key in _SOIL_ALIASES:
        return _SOIL_ALIASES[key]
    for k, target in _SOIL_ALIASES.items():
        if k in key or key in k:
            return target
    return "Loamy"


def _resolve_crop(raw: str) -> str:
    key = (raw or "").strip().lower()
    if key in _CROP_ALIASES:
        return _CROP_ALIASES[key]
    for k, target in _CROP_ALIASES.items():
        if k in key or key in k:
            return target
    return crop_encoder.classes_[0]


def predict_fertilizer(data):
    weather = get_weather(data.city)

    if "error" in weather:
        raise ValueError(f"Couldn't get weather for '{data.city}': {weather['error']}")

    temperature = weather["temperature"]
    humidity = weather["humidity"]

    soil_label = _resolve_soil(data.soil_type)
    crop_label = _resolve_crop(data.crop_type)

    soil = soil_encoder.transform([soil_label])[0]
    crop = crop_encoder.transform([crop_label])[0]

    sample = pd.DataFrame([{
        "Temparature": temperature,
        "Humidity": humidity,
        "Moisture": data.moisture,
        "Soil Type": soil,
        "Crop Type": crop,
        "Nitrogen": data.nitrogen,
        "Potassium": data.potassium,
        "Phosphorous": data.phosphorous,
    }])

    prediction = model.predict(sample)
    fertilizer = fertilizer_encoder.inverse_transform(prediction)[0]
    return fertilizer, weather
