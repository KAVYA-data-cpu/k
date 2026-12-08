import json
import re
from app.repositories import chatbot_repository


def _to_number(value: str):
    value = value.strip()
    return float(value) if "." in value else int(value)


def _extract_with_groq(text: str) -> dict:
    client = chatbot_repository._get_client()
    if not client or not text.strip():
        return {}
    prompt = (
        "Extract soil laboratory parameters from this OCR text into a flat JSON object. "
        "Include only clearly present fields using snake_case keys such as: "
        "nitrogen, phosphorous, potassium, ph, moisture, organic_carbon, ec, "
        "soil_type, crop_type, city, liquid_limit, plastic_limit, free_swelling_index, soluble_solids. "
        "Use numeric values where applicable. Return ONLY valid JSON.\n\n"
        f"OCR TEXT:\n{text[:3000]}"
    )
    for model_name in ["openai/gpt-oss-20b", "qwen/qwen3.8-27b"]:
        try:
            resp = client.chat.completions.create(
                model=model_name,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=260,
                temperature=0.0,
            )
            raw = (resp.choices[0].message.content or "").strip()
            m = re.search(r"\{.*\}", raw, re.DOTALL)
            if m:
                parsed = json.loads(m.group(0))
                if isinstance(parsed, dict):
                    return {k: v for k, v in parsed.items() if v is not None and v != ""}
        except Exception:
            continue
    return {}


def extract_soil_values(text: str) -> dict:
    numeric_patterns = {
        "nitrogen": r"(?:Available\s+)?Nitrogen(?:\s*\(N\))?[^\d\n]{0,25}(\d+(?:\.\d+)?)",
        "phosphorous": r"(?:Available\s+)?Phosphor(?:ous|us)(?:\s*\(P\))?[^\d\n]{0,25}(\d+(?:\.\d+)?)",
        "potassium": r"(?:Available\s+)?Potassium(?:\s*\(K\))?[^\d\n]{0,25}(\d+(?:\.\d+)?)",
        "ph": r"\bpH\b[^\d\n]{0,20}(\d+(?:\.\d+)?)",
        "moisture": r"(?:Optimum\s+)?Moisture(?:\s+Content)?[^\d\n]{0,25}(\d+(?:\.\d+)?)",
        "ec": r"(?:\bEC\b|Electrical\s+Conductivity)[^\d\n]{0,25}(\d+(?:\.\d+)?)",
        "organic_carbon": r"Organic\s+Carbon[^\d\n]{0,25}(\d+(?:\.\d+)?)",
        "liquid_limit": r"Liquid\s+Limit[^\d\n]{0,25}(\d+(?:\.\d+)?)",
        "free_swelling_index": r"Free\s+Swelling\s+Index[^\d\n]{0,25}(\d+(?:\.\d+)?)",
        "soluble_solids": r"(?:Total\s+)?Soluble\s+Solids[^\d\n]{0,25}(\d+(?:\.\d+)?)",
    }

    text_patterns = {
        "soil_type": r"Soil\s+Type\s*[:\-]?\s*\n?\s*([A-Za-z]+)",
        "crop_type": r"Crop\s+Type\s*[:\-]?\s*\n?\s*([A-Za-z]+)",
        "city": r"(?:City|Distt?\.?|District)\s*[:\-]?\s*([A-Za-z][A-Za-z\s]{1,30})",
    }

    values = {}
    for key, pattern in numeric_patterns.items():
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            try:
                values[key] = _to_number(match.group(1))
            except ValueError:
                pass

    for key, pattern in text_patterns.items():
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            raw = match.group(1).strip().split("\n")[0].strip(" .,")
            if raw:
                values[key] = raw

    if len(values) < 3:
        ai_vals = _extract_with_groq(text)
        for k, v in ai_vals.items():
            if k not in values:
                values[k] = v

    return values
