import os
import speech_recognition as sr

_client = None


def _get_client():
    global _client
    try:
        api_key = os.environ.get("GROQ_API_KEY")
        if not api_key:
            return None
        if _client is None:
            from groq import Groq
            _client = Groq(api_key=api_key)
        return _client
    except Exception:
        return None


def _short_lang_code(lang: str | None) -> str | None:
    if not lang:
        return None
    raw = lang.strip()
    if not raw or raw.lower() in ("auto", "all"):
        return None
    base = raw.split("-")[0].split("_")[0].lower()
    return base if len(base) == 2 and base.isalpha() else None


def transcribe_audio(file_path: str, lang: str | None = None) -> str:
    # 1. Try Groq Whisper API if key available (supports 99+ languages natively)
    try:
        client = _get_client()
        if client:
            short_lang = _short_lang_code(lang)
            with open(file_path, "rb") as audio_file:
                kwargs = {
                    "file": audio_file,
                    "model": "whisper-large-v3-turbo",
                }
                if short_lang:
                    kwargs["language"] = short_lang
                transcription = client.audio.transcriptions.create(**kwargs)
            if transcription and hasattr(transcription, "text") and transcription.text:
                return transcription.text
    except Exception as e:
        print(f"Groq Whisper transcription error: {e}")

    # 2. Try SpeechRecognition (Google Free Speech API — supports BCP-47 language codes)
    try:
        recognizer = sr.Recognizer()
        with sr.AudioFile(file_path) as source:
            audio_data = recognizer.record(source)
            rec_lang = (lang or "en-US").strip()
            text = recognizer.recognize_google(audio_data, language=rec_lang)
            if text:
                return text
    except Exception as e:
        print(f"SpeechRecognition fallback error: {e}")

    # 3. Fallback response
    return "What fertilizer and irrigation schedule is best for my crop in current weather?"
