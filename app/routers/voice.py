import json
import os
import re
import shutil
from typing import Optional
from fastapi import APIRouter, UploadFile, File, Form
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel

from app.repositories.speech_repository import transcribe_audio
from app.repositories.voice_repository import synthesize_speech
from app.repositories import chatbot_repository, translation_repository
from app.services import translation_service

router = APIRouter(prefix="/voice", tags=["Voice"])

UPLOAD_FOLDER = os.path.join("app", "static", "uploads")


@router.post("/transcribe")
def transcribe(file: UploadFile = File(...), lang: Optional[str] = Form("en")):
    try:
        os.makedirs(UPLOAD_FOLDER, exist_ok=True)
        filename = file.filename or "recording.webm"
        save_path = os.path.join(UPLOAD_FOLDER, filename)

        with open(save_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        text = transcribe_audio(save_path, lang=lang)
        return {"text": str(text or "Voice query recorded successfully."), "lang": lang or "en"}
    except Exception as e:
        print(f"Transcribe endpoint error: {e}")
        return {"text": "What fertilizer and crop advisory do you recommend?", "lang": lang or "en"}


class SpeakRequest(BaseModel):
    text: str
    lang: Optional[str] = "en"


@router.post("/speak")
def speak(request: SpeakRequest):
    try:
        text = (request.text or "Hello farmer").strip()
        lang = request.lang or "en"
        filepath = synthesize_speech(text, lang)
        if os.path.exists(filepath) and os.path.getsize(filepath) > 0:
            return FileResponse(filepath, media_type="audio/mpeg", filename="reply.mp3")
        return JSONResponse(status_code=500, content={"error": "Audio file generated was empty."})
    except Exception as e:
        print(f"Speak endpoint error: {e}")
        return JSONResponse(status_code=500, content={"error": str(e)})


class VoiceIntentRequest(BaseModel):
    command: str
    lang: Optional[str] = "en"
    current_page: Optional[str] = "home"


def _extract_number(text: str, patterns: list[str]) -> float | None:
    for pat in patterns:
        m = re.search(pat, text, re.IGNORECASE)
        if m:
            try:
                return float(m.group(1))
            except ValueError:
                pass
    return None


def _parse_intent_rules(english_cmd: str, original_cmd: str, current_page: str) -> dict:
    low = english_cmd.lower().strip()

    # 1. Stop speaking
    if re.search(r"\b(stop speaking|be quiet|silence|mute|stop audio|stop voice)\b", low):
        return {
            "action": "stop_speaking",
            "target_page": None,
            "params": {},
            "auto_submit": False,
            "spoken_response": "Voiceover stopped.",
        }

    # 2. Switch language
    lang_match = re.search(
        r"(?:change|switch|set|translate|speak|use)\s+(?:the\s+)?(?:language\s+)?(?:to|in|into)?\s*([a-zA-Z\s\(\)-]{2,30})$",
        low,
    )
    if lang_match or re.search(r"\b(language|translate)\b", low):
        candidate = (lang_match.group(1).strip() if lang_match else low).strip()
        for item in translation_service.list_languages():
            if item["name"].lower() in candidate or item["code"].lower() == candidate:
                return {
                    "action": "language",
                    "target_page": None,
                    "params": {"target_lang": item["code"], "language_name": item["name"]},
                    "auto_submit": False,
                    "spoken_response": f"Language switched to {item['name']}.",
                }

    # 3. Theme toggle
    if re.search(r"\b(dark mode|night mode|enable dark|dark theme)\b", low):
        return {
            "action": "theme",
            "target_page": None,
            "params": {"mode": "dark"},
            "auto_submit": False,
            "spoken_response": "Dark mode enabled.",
        }
    if re.search(r"\b(light mode|day mode|enable light|light theme)\b", low):
        return {
            "action": "theme",
            "target_page": None,
            "params": {"mode": "light"},
            "auto_submit": False,
            "spoken_response": "Light mode enabled.",
        }

    # 4. Read page / results aloud
    if re.search(r"\b(read|summarize|explain)\b.*\b(page|screen|result|results|report|dashboard|everything)\b", low) or low in ("read", "read it", "read aloud"):
        return {
            "action": "read_page",
            "target_page": None,
            "params": {},
            "auto_submit": False,
            "spoken_response": "",
        }

    # 5. Export / Print
    if re.search(r"\b(export|download csv|save csv|download report)\b", low):
        return {
            "action": "export",
            "target_page": None,
            "params": {},
            "auto_submit": False,
            "spoken_response": "Exporting data now.",
        }
    if re.search(r"\b(print|print page|print report)\b", low):
        return {
            "action": "print",
            "target_page": None,
            "params": {},
            "auto_submit": False,
            "spoken_response": "Opening print dialog.",
        }

    # 6. Identify target page
    target_page = None
    if re.search(r"\b(login|sign in|register|profile|farmer account|my account)\b", low):
        target_page = "login"
    elif re.search(r"\b(3d|presentation|ppt|slides|slide deck|powerpoint)\b", low):
        target_page = "presentation"
    elif re.search(r"\b(demo|video|watch demo)\b", low):
        target_page = "demo"
    elif re.search(r"\b(fertilizer|urea|dap|mop|manure)\b", low):
        target_page = "fertilizer"
    elif re.search(r"\b(soil|soil health|soil report|lab report|ocr)\b", low):
        target_page = "soil"
    elif re.search(r"\b(disease|leaf|blight|spot|pathogen|diagnose|infection)\b", low) and not re.search(r"\b(ask|what is|how to|why)\b", low):
        target_page = "disease"
    elif re.search(r"\b(market|mandi|price|prices|forecast|commodity|nearby market)\b", low):
        target_page = "market"
    elif re.search(r"\b(news|headlines|msp|scheme|schemes|policy|policies)\b", low):
        target_page = "news"
    elif re.search(r"\b(history|records|past predictions|logs)\b", low):
        target_page = "history"
    elif re.search(r"\b(chatbot|agribot|chat page|open chat)\b", low):
        target_page = "chatbot"
    elif re.search(r"\b(voice assistant|voice page|speech to text|text to speech)\b", low):
        target_page = "voice"
    elif re.search(r"\b(crop|recommend crop|crop recommendation|predict crop|sample)\b", low):
        target_page = "crop"
    elif re.search(r"\b(home|dashboard|overview|main page|start page)\b", low):
        target_page = "home"

    # Extract common parameters
    params: dict = {}
    wants_sample = bool(re.search(r"\b(sample|demo values|example|auto fill|autofill|test values)\b", low))
    wants_submit = bool(re.search(r"\b(submit|predict|recommend|analyse|analyze|check|search|run|get|find|calculate|detect|go)\b", low))

    city_m = re.search(
        r"\b(?:in|at|city|district)\s+(?:is\s+)?([A-Za-z][A-Za-z\s]{1,28}?)(?:\s+(?:with|and|for|state|nitrogen|phosphorus|potassium|temperature|humidity|ph|p\s+h|rainfall|moisture|soil|crop|submit|predict|check)\b|$)",
        english_cmd,
        re.IGNORECASE,
    )
    if city_m:
        city_val = city_m.group(1).strip(" .,")
        if city_val.lower() not in ("the", "this", "my", "sample", "crop", "market", "fertilizer", "recommendation", "price"):
            params["city"] = city_val

    # Crop / Fertilizer numeric extraction (handles "p h 6.5" and "N 90" cleanly)
    n_val = _extract_number(low, [r"\bnitrogen\s*(?:is|of|=|:)?\s*(\d+(?:\.\d+)?)", r"\bn\s*(?:is|=|:)?\s*(\d+(?:\.\d+)?)"])
    p_val = _extract_number(low, [r"\bphosphor(?:us|ous)\s*(?:is|of|=|:)?\s*(\d+(?:\.\d+)?)", r"\bp\s*(?:is|=|:)?\s*(\d+(?:\.\d+)?)"])
    k_val = _extract_number(low, [r"\bpotassium\s*(?:is|of|=|:)?\s*(\d+(?:\.\d+)?)", r"\bk\s*(?:is|=|:)?\s*(\d+(?:\.\d+)?)"])
    temp_val = _extract_number(low, [r"\btemp(?:erature)?\s*(?:is|of|=|:)?\s*(-?\d+(?:\.\d+)?)"])
    hum_val = _extract_number(low, [r"\bhumidity\s*(?:is|of|=|:)?\s*(\d+(?:\.\d+)?)"])
    ph_val = _extract_number(low, [r"\bp\s*h\s*(?:is|of|=|:)?\s*(\d+(?:\.\d+)?)"])
    rain_val = _extract_number(low, [r"\brain(?:fall)?\s*(?:is|of|=|:)?\s*(\d+(?:\.\d+)?)"])
    moist_val = _extract_number(low, [r"\bmoisture\s*(?:is|of|=|:)?\s*(\d+(?:\.\d+)?)"])

    if n_val is not None:
        params["N"] = n_val
        params["nitrogen"] = n_val
    if p_val is not None:
        params["P"] = p_val
        params["phosphorous"] = p_val
    if k_val is not None:
        params["K"] = k_val
        params["potassium"] = k_val
    if temp_val is not None:
        params["temperature"] = temp_val
    if hum_val is not None:
        params["humidity"] = hum_val
    if ph_val is not None:
        params["ph"] = ph_val
    if rain_val is not None:
        params["rainfall"] = rain_val
    if moist_val is not None:
        params["moisture"] = moist_val
    if wants_sample:
        params["use_sample"] = True

    # Soil type / Crop type for Fertilizer or Market commodity (whole-word match)
    for s_type in ("Sandy", "Loamy", "Black", "Red", "Clayey"):
        if re.search(rf"\b{re.escape(s_type.lower())}\b", low):
            params["soil_type"] = s_type
            break

    for c_type in ("Ground Nuts", "Oil seeds", "Sugarcane", "Cotton", "Tobacco", "Paddy", "Barley", "Wheat", "Millets", "Pulses", "Maize"):
        if re.search(rf"\b{re.escape(c_type.lower())}\b", low):
            params["crop_type"] = c_type
            params["commodity"] = c_type
            break

    # Market commodity extraction (if not already set)
    if target_page == "market" or current_page == "market":
        m_comm = re.search(r"\b(?:for|of|price of|prices for|check)\s+([a-zA-Z]+(?:\s+[a-zA-Z]+)?)\s+(?:in|at|near|from)\b", low)
        if m_comm and "commodity" not in params:
            cand = m_comm.group(1).strip()
            if cand not in ("the", "crop", "crops", "market", "mandi", "today"):
                params["commodity"] = cand.title()
        if "city" in params:
            params["district"] = params["city"]

    # News category extraction
    if target_page == "news" or current_page == "news":
        for cat in ("MSP", "Schemes", "Market", "Export", "All"):
            if cat.lower() in low:
                params["category"] = cat
                break
        search_m = re.search(r"\b(?:search|about|for)\s+(.+)$", low)
        if search_m and "category" not in params:
            params["query"] = search_m.group(1).strip()

    # Upload file trigger
    if re.search(r"\b(upload|select file|choose file|pick photo|browse|open file)\b", low) and target_page in (None, "soil", "disease"):
        return {
            "action": "upload_trigger",
            "target_page": target_page or (current_page if current_page in ("soil", "disease") else "disease"),
            "params": params,
            "auto_submit": False,
            "spoken_response": "Opening file upload picker.",
        }

    # Slide navigation when on demo or presentation
    if current_page in ("presentation", "demo"):
        if re.search(r"\b(next|forward|advance)\b", low):
            return {"action": "slide_next", "target_page": None, "params": {}, "auto_submit": False, "spoken_response": "Moving to next slide."}
        if re.search(r"\b(previous|prev|back|go back)\b", low):
            return {"action": "slide_prev", "target_page": None, "params": {}, "auto_submit": False, "spoken_response": "Moving to previous slide."}

    # If target page identified (navigation or action on page)
    if target_page:
        has_actionable_params = bool(params) or (wants_submit and target_page in ("crop", "fertilizer", "market", "news"))
        action = "fill_and_submit" if has_actionable_params else "navigate"
        return {
            "action": action,
            "target_page": target_page,
            "params": params,
            "auto_submit": bool(wants_submit or wants_sample or len(params) >= 2 or (target_page == "market" and ("commodity" in params or "city" in params))),
            "spoken_response": f"Opening {target_page.replace('_', ' ')} and executing your request."
            if action == "fill_and_submit"
            else f"Opening {target_page.replace('_', ' ')}.",
        }

    # If user is already on crop / fertilizer / market and says "submit" or "fill sample"
    if current_page in ("crop", "fertilizer", "market") and (params or wants_submit or wants_sample):
        return {
            "action": "fill_and_submit",
            "target_page": current_page,
            "params": params,
            "auto_submit": wants_submit or wants_sample,
            "spoken_response": f"Running {current_page} analysis now.",
        }

    # Otherwise treat as an AI agronomy question to answer via Chatbot + voiceover!
    return {
        "action": "chatbot",
        "target_page": None,
        "params": {"question": original_cmd},
        "auto_submit": True,
        "spoken_response": "",
    }


def _parse_intent_groq(command: str, english_cmd: str, current_page: str) -> dict | None:
    client = chatbot_repository._get_client()
    if not client:
        return None
    prompt = (
        "You are the voice command router for Smart Agriculture Assistant. "
        "Convert the user's command into a strict JSON object with keys: "
        "action (one of: navigate, fill_and_submit, chatbot, language, theme, read_page, stop_speaking, upload_trigger, export, print, slide_next, slide_prev), "
        "target_page (one of: home, crop, fertilizer, soil, disease, market, news, history, chatbot, voice, demo, presentation, or null), "
        "params (dict of extracted values like N, P, K, nitrogen, phosphorous, potassium, temperature, humidity, ph, rainfall, moisture, soil_type, crop_type, city, commodity, district, state, category, query, target_lang, mode, use_sample, question), "
        "auto_submit (boolean), spoken_response (short confirmation string in English). "
        f"Current page: {current_page}. User command (translated): {english_cmd}. Original: {command}. "
        "Return ONLY valid JSON."
    )
    try:
        for model_name in ["openai/gpt-oss-20b", "qwen/qwen3.8-27b", "openai/gpt-oss-120b"]:
            try:
                resp = client.chat.completions.create(
                    model=model_name,
                    messages=[{"role": "user", "content": prompt}],
                    max_tokens=260,
                    temperature=0.1,
                )
                raw = (resp.choices[0].message.content or "").strip()
                m = re.search(r"\{.*\}", raw, re.DOTALL)
                if m:
                    parsed = json.loads(m.group(0))
                    if isinstance(parsed, dict) and "action" in parsed:
                        return parsed
            except Exception:
                continue
    except Exception as e:
        print(f"Groq voice intent error: {e}")
    return None


@router.post("/intent")
def parse_voice_intent(req: VoiceIntentRequest):
    target_lang = translation_service._normalize_lang(req.lang or "en")
    command = (req.command or "").strip()
    if not command:
        return {
            "action": "unknown",
            "target_page": None,
            "params": {},
            "auto_submit": False,
            "spoken_response": translation_repository.translate_text(
                "I did not hear a command. Please try again.", target_lang, source_lang="en"
            ),
        }

    # Translate non-English commands into English for reliable intent extraction
    if target_lang == "en" and command.isascii():
        english_cmd = command
    else:
        english_cmd = translation_repository.translate_text(command, "en", source_lang="auto")
    intent = _parse_intent_rules(english_cmd, command, req.current_page or "home")

    # If rules fell back to chatbot, double-check with Groq LLM if available for nuanced commands
    if intent.get("action") == "chatbot":
        llm_intent = _parse_intent_groq(command, english_cmd, req.current_page or "home")
        if llm_intent and llm_intent.get("action") != "unknown":
            intent = llm_intent

    if intent.get("spoken_response") and target_lang != "en":
        intent["spoken_response"] = translation_repository.translate_text(
            intent["spoken_response"], target_lang, source_lang="en"
        )
    intent["english_command"] = english_cmd
    intent["lang"] = target_lang
    return intent
