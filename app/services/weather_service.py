import os
import requests

DEFAULT_API_KEY = "bd9f750ab7d416df7cb128c94184968e"


def get_weather(city: str):
    api_key = os.getenv("OPENWEATHER_API_KEY", "").strip() or DEFAULT_API_KEY
    url = (
        f"https://api.openweathermap.org/data/2.5/weather"
        f"?q={city}&appid={api_key}&units=metric"
    )

    response = requests.get(url, timeout=15)
    data = response.json()

    if response.status_code != 200:
        return {
            "error": data.get("message", "unable to fetch weather")
        }

    weather = {
        "city": data["name"],
        "temperature": data["main"]["temp"],
        "humidity": data["main"]["humidity"],
        "weather": data["weather"][0]["description"],
    }
    return weather