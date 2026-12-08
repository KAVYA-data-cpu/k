from app.repositories import chatbot_repository, translation_repository
from app.services import translation_service

SYSTEM_PROMPT = (
    "You are an agricultural assistant helping farmers with crop health, "
    "plant diseases, and farming best practices. Keep answers practical, "
    "concise, and specific to farming. If asked about something unrelated "
    "to agriculture, politely redirect the conversation back to farming."
)

_sessions: dict[str, list[dict]] = {}
MAX_HISTORY_MESSAGES = 10


def _get_session(session_id: str) -> list[dict]:
    if session_id not in _sessions:
        _sessions[session_id] = [{"role": "system", "content": SYSTEM_PROMPT}]
    return _sessions[session_id]


def ask(session_id: str, question: str, lang: str = "en") -> str:
    try:
        target_lang = translation_service._normalize_lang(lang or "en")
        lang_name = translation_service.get_language_display_name(target_lang)

        history = _get_session(session_id)
        history.append({"role": "user", "content": question})

        system_msg = SYSTEM_PROMPT
        if target_lang != "en":
            system_msg = (
                f"{SYSTEM_PROMPT} Always respond naturally and clearly in {lang_name} ({target_lang})."
            )

        trimmed = [{"role": "system", "content": system_msg}] + history[1:][-MAX_HISTORY_MESSAGES:]

        # If no Groq key, translate user query to English so fallback matcher handles any language,
        # then translate the fallback reply back to target_lang!
        has_groq = bool(chatbot_repository._get_client())
        if not has_groq and target_lang != "en":
            english_q = translation_repository.translate_text(question, "en", source_lang="auto")
            trimmed[-1] = {"role": "user", "content": english_q}

        reply = chatbot_repository.get_chat_response(trimmed)

        if not has_groq and target_lang != "en":
            reply = translation_repository.translate_text(reply, target_lang, source_lang="en")

        history.append({"role": "assistant", "content": reply})

        return reply
    except Exception as e:
        print(f"Chatbot ask service error: {e}")
        return "Hello! I am your AI farming assistant. How can I help you with crop recommendation, fertilizers, or pest management today?"


def get_all_sessions() -> list[dict]:
    sessions = []
    for session_id, history in _sessions.items():
        first_user_msg = next((m["content"] for m in history if m["role"] == "user"), "New conversation")
        preview = first_user_msg[:60] + ("..." if len(first_user_msg) > 60 else "")
        sessions.append({"session_id": session_id, "preview": preview})
    return sessions


def get_session_history(session_id: str) -> list[dict]:
    history = _sessions.get(session_id, [])
    return [m for m in history if m["role"] != "system"]
