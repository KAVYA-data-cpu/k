import base64
import hashlib
import hmac
import json
import os
import secrets
import time
from typing import Optional
from fastapi import Header, HTTPException

from app.database.connection import get_connection

_TOKEN_TTL_SECONDS = 30 * 24 * 60 * 60  # 30 days
_SCHEMA_READY = False


def _signing_key() -> bytes:
    raw = os.getenv("AUTH_SECRET") or os.getenv("DATABASE_URL") or "smart-agriculture-assistant-local-secret"
    return hashlib.sha256(raw.encode("utf-8")).digest()


def _hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 150_000)
    return f"{salt.hex()}${dk.hex()}"


def _verify_password(password: str, stored: str) -> bool:
    try:
        salt_hex, dk_hex = stored.split("$", 1)
        salt = bytes.fromhex(salt_hex)
        expected = bytes.fromhex(dk_hex)
        actual = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 150_000)
        return hmac.compare_digest(actual, expected)
    except Exception:
        return False


def create_token(user_id: int) -> str:
    payload = {"uid": int(user_id), "exp": int(time.time()) + _TOKEN_TTL_SECONDS}
    body = base64.urlsafe_b64encode(json.dumps(payload, separators=(",", ":")).encode("utf-8")).decode("ascii").rstrip("=")
    sig = hmac.new(_signing_key(), body.encode("ascii"), hashlib.sha256).digest()
    sig_b64 = base64.urlsafe_b64encode(sig).decode("ascii").rstrip("=")
    return f"{body}.{sig_b64}"


def verify_token(token: str) -> Optional[int]:
    try:
        body, sig_b64 = token.strip().split(".", 1)
        expected_sig = hmac.new(_signing_key(), body.encode("ascii"), hashlib.sha256).digest()
        expected_b64 = base64.urlsafe_b64encode(expected_sig).decode("ascii").rstrip("=")
        if not hmac.compare_digest(sig_b64, expected_b64):
            return None
        padded = body + "=" * (-len(body) % 4)
        payload = json.loads(base64.urlsafe_b64decode(padded).decode("utf-8"))
        if int(payload.get("exp", 0)) < int(time.time()):
            return None
        return int(payload["uid"])
    except Exception:
        return None


def ensure_auth_schema(force: bool = False):
    """Safely creates users/logs tables and adds user_id/city columns without dropping existing data."""
    global _SCHEMA_READY
    if _SCHEMA_READY and not force:
        return
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id SERIAL PRIMARY KEY,
                full_name VARCHAR(120) NOT NULL,
                email VARCHAR(160) UNIQUE,
                phone VARCHAR(40) UNIQUE,
                password_hash TEXT NOT NULL,
                farm_city VARCHAR(100) DEFAULT '',
                farm_state VARCHAR(100) DEFAULT '',
                soil_type VARCHAR(60) DEFAULT '',
                farm_size_acres DOUBLE PRECISION,
                preferred_crop VARCHAR(80) DEFAULT '',
                preferred_lang VARCHAR(20) DEFAULT 'en',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS soil_reports (
                id SERIAL PRIMARY KEY,
                user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
                filename VARCHAR(255),
                soil_values JSONB,
                ocr_preview TEXT,
                uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS disease_logs (
                id SERIAL PRIMARY KEY,
                user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
                filename VARCHAR(255),
                disease VARCHAR(160),
                confidence_percent DOUBLE PRECISION,
                is_healthy BOOLEAN,
                treatment TEXT,
                diagnosed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        """)
        cur.execute("ALTER TABLE crop_predictions ADD COLUMN IF NOT EXISTS user_id INTEGER;")
        cur.execute("ALTER TABLE crop_predictions ADD COLUMN IF NOT EXISTS city VARCHAR(100);")
        cur.execute("ALTER TABLE fertilizer_predictions ADD COLUMN IF NOT EXISTS user_id INTEGER;")
        cur.execute("ALTER TABLE fertilizer_predictions ADD COLUMN IF NOT EXISTS city VARCHAR(100);")
        conn.commit()
        _SCHEMA_READY = True
    finally:
        cur.close()
        conn.close()


def _row_to_user(row) -> dict:
    return {
        "id": row[0],
        "full_name": row[1],
        "email": row[2],
        "phone": row[3],
        "farm_city": row[4] or "",
        "farm_state": row[5] or "",
        "soil_type": row[6] or "",
        "farm_size_acres": row[7],
        "preferred_crop": row[8] or "",
        "preferred_lang": row[9] or "en",
        "created_at": str(row[10]) if row[10] else None,
    }


_USER_COLS = (
    "id, full_name, email, phone, farm_city, farm_state, "
    "soil_type, farm_size_acres, preferred_crop, preferred_lang, created_at"
)


def register_user(
    full_name: str,
    password: str,
    email: Optional[str] = None,
    phone: Optional[str] = None,
    farm_city: str = "",
    farm_state: str = "",
    soil_type: str = "",
    farm_size_acres: Optional[float] = None,
    preferred_crop: str = "",
    preferred_lang: str = "en",
) -> tuple[dict, str]:
    clean_name = (full_name or "").strip()
    clean_email = (email or "").strip().lower() or None
    clean_phone = (phone or "").strip() or None
    if not clean_name:
        raise ValueError("Full name is required.")
    if not clean_email and not clean_phone:
        raise ValueError("Please provide an email address or phone number.")
    if not password or len(password) < 4:
        raise ValueError("Password must be at least 4 characters.")

    ensure_auth_schema()
    pw_hash = _hash_password(password)
    conn = get_connection()
    cur = conn.cursor()
    try:
        if clean_email:
            cur.execute("SELECT id FROM users WHERE LOWER(email) = LOWER(%s)", (clean_email,))
            if cur.fetchone():
                raise ValueError("An account with this email already exists.")
        if clean_phone:
            cur.execute("SELECT id FROM users WHERE phone = %s", (clean_phone,))
            if cur.fetchone():
                raise ValueError("An account with this phone number already exists.")

        cur.execute(
            f"""
            INSERT INTO users (
                full_name, email, phone, password_hash,
                farm_city, farm_state, soil_type, farm_size_acres,
                preferred_crop, preferred_lang
            )
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
            RETURNING {_USER_COLS};
            """,
            (
                clean_name, clean_email, clean_phone, pw_hash,
                (farm_city or "").strip(), (farm_state or "").strip(),
                (soil_type or "").strip(), farm_size_acres,
                (preferred_crop or "").strip(), (preferred_lang or "en").strip(),
            ),
        )
        user = _row_to_user(cur.fetchone())
        conn.commit()
        return user, create_token(user["id"])
    finally:
        cur.close()
        conn.close()


def authenticate_user(identifier: str, password: str) -> tuple[dict, str]:
    ensure_auth_schema()
    ident = (identifier or "").strip()
    if not ident or not password:
        raise ValueError("Email/phone and password are required.")

    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute(
            f"SELECT {_USER_COLS}, password_hash FROM users WHERE LOWER(email) = LOWER(%s) OR phone = %s LIMIT 1",
            (ident, ident),
        )
        row = cur.fetchone()
        if not row or not _verify_password(password, row[-1]):
            raise ValueError("Invalid email/phone or password.")
        user = _row_to_user(row[:-1])
        return user, create_token(user["id"])
    finally:
        cur.close()
        conn.close()


def get_user_by_id(user_id: int) -> Optional[dict]:
    ensure_auth_schema()
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute(f"SELECT {_USER_COLS} FROM users WHERE id = %s", (user_id,))
        row = cur.fetchone()
        return _row_to_user(row) if row else None
    finally:
        cur.close()
        conn.close()


def update_user_profile(user_id: int, updates: dict) -> dict:
    allowed = {
        "full_name", "phone", "farm_city", "farm_state",
        "soil_type", "farm_size_acres", "preferred_crop", "preferred_lang",
    }
    sets = []
    vals = []
    for k, v in updates.items():
        if k not in allowed:
            continue
        if k == "phone":
            v = (v or "").strip() or None
        elif isinstance(v, str):
            v = v.strip()
        sets.append(f"{k} = %s")
        vals.append(v)

    if not sets:
        user = get_user_by_id(user_id)
        if not user:
            raise ValueError("User not found.")
        return user

    vals.append(user_id)
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute(
            f"UPDATE users SET {', '.join(sets)} WHERE id = %s RETURNING {_USER_COLS}",
            tuple(vals),
        )
        row = cur.fetchone()
        if not row:
            raise ValueError("User not found.")
        conn.commit()
        return _row_to_user(row)
    finally:
        cur.close()
        conn.close()


def get_user_summary(user_id: int) -> dict:
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute("SELECT COUNT(*) FROM crop_predictions WHERE user_id = %s", (user_id,))
        crop_count = cur.fetchone()[0]
        cur.execute("SELECT COUNT(*) FROM fertilizer_predictions WHERE user_id = %s", (user_id,))
        fert_count = cur.fetchone()[0]
        cur.execute("SELECT COUNT(*) FROM soil_reports WHERE user_id = %s", (user_id,))
        soil_count = cur.fetchone()[0]
        cur.execute("SELECT COUNT(*) FROM disease_logs WHERE user_id = %s", (user_id,))
        disease_count = cur.fetchone()[0]

        cur.execute(
            "SELECT id, filename, soil_values, uploaded_at FROM soil_reports WHERE user_id = %s ORDER BY id DESC LIMIT 5",
            (user_id,),
        )
        recent_soil = [
            {"id": r[0], "filename": r[1], "soil_values": r[2], "uploaded_at": str(r[3])}
            for r in cur.fetchall()
        ]

        cur.execute(
            "SELECT id, filename, disease, confidence_percent, is_healthy, diagnosed_at FROM disease_logs WHERE user_id = %s ORDER BY id DESC LIMIT 5",
            (user_id,),
        )
        recent_diseases = [
            {
                "id": r[0], "filename": r[1], "disease": r[2],
                "confidence_percent": r[3], "is_healthy": r[4], "diagnosed_at": str(r[5]),
            }
            for r in cur.fetchall()
        ]

        return {
            "stats": {
                "crop_count": crop_count,
                "fertilizer_count": fert_count,
                "soil_count": soil_count,
                "disease_count": disease_count,
            },
            "recent_soil": recent_soil,
            "recent_diseases": recent_diseases,
        }
    finally:
        cur.close()
        conn.close()


def save_soil_report_log(user_id: Optional[int], filename: str, soil_values: dict, ocr_text: str):
    if not user_id:
        return
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute(
            "INSERT INTO soil_reports (user_id, filename, soil_values, ocr_preview) VALUES (%s, %s, %s::jsonb, %s)",
            (user_id, filename, json.dumps(soil_values or {}), (ocr_text or "")[:1200]),
        )
        conn.commit()
    except Exception as e:
        print(f"Save soil_reports log warning: {e}")
    finally:
        cur.close()
        conn.close()


def save_disease_log(user_id: Optional[int], filename: str, result: dict):
    if not user_id:
        return
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute(
            """
            INSERT INTO disease_logs (user_id, filename, disease, confidence_percent, is_healthy, treatment)
            VALUES (%s, %s, %s, %s, %s, %s)
            """,
            (
                user_id,
                filename,
                result.get("disease"),
                result.get("confidence_percent"),
                bool(result.get("is_healthy")),
                result.get("treatment"),
            ),
        )
        conn.commit()
    except Exception as e:
        print(f"Save disease_logs warning: {e}")
    finally:
        cur.close()
        conn.close()


def get_optional_user(authorization: Optional[str] = Header(default=None)) -> Optional[dict]:
    if not authorization or not authorization.lower().startswith("bearer "):
        return None
    token = authorization.split(" ", 1)[1].strip()
    uid = verify_token(token)
    if not uid:
        return None
    try:
        return get_user_by_id(uid)
    except Exception:
        return None


def get_required_user(authorization: Optional[str] = Header(default=None)) -> dict:
    user = get_optional_user(authorization)
    if not user:
        raise HTTPException(status_code=401, detail="Authentication required. Please log in.")
    return user
