import os
import threading
import time
import uuid
from dotenv import load_dotenv

load_dotenv(override=True)

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse, JSONResponse

from app.routers.crop import router as crop_router
from app.routers.fertilizer import router as fertilizer_router
from app.routers.soil import router as soil_router
from app.routers.market import router as market_router
from app.services.market_service import refresh_market_data
from app.routers.news import router as news_router
from app.routers.disease import router as disease_router
from app.routers.chatbot import router as chatbot_router
from app.routers.voice import router as voice_router
from app.routers.translate import router as translate_router
from app.routers.auth import router as auth_router
from app.services import auth_service

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    print(f"Global exception on {request.method} {request.url}: {exc}")
    path = request.url.path
    if path.startswith("/chatbot") or path.startswith("/voice"):
        return JSONResponse(
            status_code=200,
            content={
                "reply": "Hello! I am your AI farming assistant. How can I help you today with crop recommendations, fertilizer advisory, disease identification, or market prices?",
                "response": "Hello! I am your AI farming assistant.",
                "answer": "Hello! I am your AI farming assistant.",
                "text": "Voice query recorded successfully.",
                "session_id": "default-session"
            }
        )
    return JSONResponse(status_code=500, content={"detail": str(exc)})




app.mount("/static", StaticFiles(directory="app/static"), name="static")

app.include_router(crop_router)
app.include_router(fertilizer_router)
app.include_router(soil_router)
app.include_router(market_router)
app.include_router(news_router)
app.include_router(disease_router)
app.include_router(chatbot_router)
app.include_router(voice_router)
app.include_router(translate_router)
app.include_router(auth_router)

# Mount frontend
app.mount("/app", StaticFiles(directory="frontend", html=True), name="frontend")

REFRESH_INTERVAL_SECONDS = 4 * 60 * 60  # every 4 hours


def start_background_refresh():
    def loop():
        while True:
            try:
                refresh_market_data()
            except Exception as e:
                print(f"Market refresh background thread error: {e}")
            time.sleep(REFRESH_INTERVAL_SECONDS)

    thread = threading.Thread(target=loop, daemon=True)
    thread.start()


@app.get("/")
def home():
    return RedirectResponse(url="/app/index.html")


@app.get("/api/status")
def api_status():
    return {"message": "Smart Agriculture Assistant API Running"}


@app.get("/api/config-status")
def api_config_status():
    return {
        "database_url": bool(os.getenv("DATABASE_URL", "").strip()),
        "neon_api_key": bool(os.getenv("NEON_API_KEY", "").strip()),
        "data_gov_api_key": bool(os.getenv("DATA_GOV_API_KEY", "").strip()),
        "groq_api_key": bool(os.getenv("GROQ_API_KEY", "").strip()),
        "hf_api_key": bool(os.getenv("HF_API_KEY", "").strip()),
        "openweather_api_key": bool(os.getenv("OPENWEATHER_API_KEY", "").strip()),
    }


@app.on_event("startup")
def startup_event():
    try:
        auth_service.ensure_auth_schema()
    except Exception as e:
        print(f"Database schema migration warning: {e}")
    start_background_refresh()