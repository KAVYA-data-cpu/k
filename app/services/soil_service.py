import json
import re
from app.repositories import chatbot_repository

_INVALID_TEXT_VALUES = {
    "crop", "type", "soil", "report", "analysis", "value", "values", "test",
    "date", "city", "district", "moisture", "ph", "unknown", "na", "n/a",
    "observed", "requirement", "conformity", "method", "limit", "notes", "sample",
}


def _to_number(value: str):
    cleaned = str(value).strip().replace(",", ".")
    return float(cleaned) if "." in cleaned else int(cleaned)


def _normalize_soil_dict(raw: dict) -> dict:
    """Validate and sanity-check extracted numeric/text soil values (fix OCR dot drops & header leaks)."""
    if not isinstance(raw, dict):
        return {}
    out = {}
    float_ranges = {
        "nitrogen": (0.0, 2000.0),
        "phosphorous": (0.0, 2000.0),
        "potassium": (0.0, 3000.0),
        "moisture": (0.0, 100.0),
        "ec": (0.0, 50.0),
        "organic_carbon": (0.0, 25.0),
        "liquid_limit": (0.0, 250.0),
        "free_swelling_index": (0.0, 500.0),
        "maximum_dry_density": (0.5, 4.0),
        "cbr_soaked": (0.0, 150.0),
        "soluble_solids": (0.0, 100.0),
    }

    for k, v in raw.items():
        if v is None or v == "":
            continue
        key = str(k).strip().lower()
        if key == "phosphorus":
            key = "phosphorous"

        if key == "ph":
            try:
                num = float(str(v).replace(",", ".").strip())
                # Common Tesseract OCR error: drops decimal dot in e.g. '6.5' -> '65' or '7.2' -> '72'
                if 14.0 < num <= 140.0:
                    num = round(num / 10.0, 2)
                if 0.0 < num <= 14.0:
                    out["ph"] = round(num, 2) if num % 1 else int(num)
            except (ValueError, TypeError):
                pass
            continue

        if key in float_ranges:
            lo, hi = float_ranges[key]
            try:
                num = _to_number(str(v))
                if key == "maximum_dry_density" and 10.0 <= num <= 350.0:
                    num = round(num / 100.0, 2)
                if lo <= float(num) <= hi:
                    out[key] = num
            except (ValueError, TypeError):
                pass
            continue

        if key in {"soil_type", "crop_type", "city", "report_type"}:
            s = re.sub(r"\s+", " ", str(v)).strip(" .,:;-|")
            if not s or s.lower() in _INVALID_TEXT_VALUES:
                continue
            if len(s) <= 45:
                out[key] = s
            continue

        out[key] = v

    return out


def _extract_with_groq(text: str) -> dict:
    """Use Groq LLM to accurately align tabular soil OCR text & distinguish agronomy vs lab fields."""
    client = chatbot_repository._get_client()
    if not client or not text.strip():
        return {}
    prompt = (
        "Extract ONLY verified laboratory parameters present in this soil report OCR text into a flat JSON object.\n"
        "Use snake_case keys when present:\n"
        "- Agricultural fields: nitrogen, phosphorous, potassium, ph (0-14 scale, fix OCR dropped dots like 65->6.5), "
        "moisture, organic_carbon, ec, soil_type, crop_type, city\n"
        "- Engineering/Geotech lab fields (if report is geotechnical/embankment soil): liquid_limit, plastic_limit, "
        "free_swelling_index, moisture (from Optimum Moisture Content), maximum_dry_density, cbr_soaked (Observed Value ONLY, e.g. 6.4 not '6 min'), soluble_solids, city, report_type\n"
        "Strict rules:\n"
        "1) Match each parameter strictly with ITS OWN row value (do NOT confuse CBR with Total Soluble Solids or soil_type with 'Crop Type').\n"
        "2) Omit any field not actually printed in the report.\n"
        "3) Return ONLY valid JSON.\n\n"
        f"OCR TEXT:\n{text[:6500]}"
    )
    for model_name in ["openai/gpt-oss-120b", "qwen/qwen3.8-27b", "openai/gpt-oss-20b"]:
        try:
            resp = client.chat.completions.create(
                model=model_name,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=900,
                temperature=0.0,
            )
            raw = (resp.choices[0].message.content or "").strip()
            raw = re.sub(r"<think>.*?</think>", "", raw, flags=re.DOTALL).strip()
            m = re.search(r"\{.*\}", raw, re.DOTALL)
            if m:
                parsed = json.loads(m.group(0))
                if isinstance(parsed, dict):
                    return _normalize_soil_dict(parsed)
        except Exception:
            continue
    return {}


def _extract_regex(text: str) -> dict:
    numeric_patterns = {
        "nitrogen": r"(?:Available\s+)?Nitrogen(?:\s*\(N\))?[^\d\n]{0,25}(\d+(?:[.,]\d+)?)",
        "phosphorous": r"(?:Available\s+)?Phosphor(?:ous|us)(?:\s*\(P\))?[^\d\n]{0,25}(\d+(?:[.,]\d+)?)",
        "potassium": r"(?:Available\s+)?Potassium(?:\s*\(K\))?[^\d\n]{0,25}(\d+(?:[.,]\d+)?)",
        "ph": r"\b(?:Soil\s+)?pH\b[^\d\n]{0,18}(\d+(?:[.,]\d+)?)",
        "moisture": r"(?:Optimum|Opti\w*)\s+Moisture(?:\s+Content)?(?:,\s*%)?[^\d\n]{0,25}(\d+(?:[.,]\d+)?)|\bMoisture(?:\s+Content)?(?:,\s*%)?[^\d\n]{0,25}(\d+(?:[.,]\d+)?)",
        "ec": r"(?:\bEC\b|Electrical\s+Conductivity)[^\d\n]{0,25}(\d+(?:[.,]\d+)?)",
        "organic_carbon": r"Organic\s+Carbon[^\d\n]{0,25}(\d+(?:[.,]\d+)?)",
        "liquid_limit": r"Liquid\s+Limit(?:,\s*%)?[^\d\n]{0,25}(\d+(?:[.,]\d+)?)",
        "free_swelling_index": r"Free\s+Swelling\s+Index(?:,\s*%)?[^\d\n]{0,25}(\d+(?:[.,]\d+)?)",
        "maximum_dry_density": r"Maximum\s+Dry\s+Density(?:,\s*g/cc)?[^\d\n]{0,25}(\d+(?:[.,]\d+)?)",
        "cbr_soaked": r"At\s*[5S]\.?[0O]\s*mm[^\d\n]{0,16}(\d+\.\d+)(?!\s*min)",
        "soluble_solids": r"(?:Total\s+)?Soluble\s+Solids(?:,\s*%)?[^\d\n]{0,25}(\d+(?:[.,]\d+)?)",
    }

    text_patterns = {
        "soil_type": r"Soil\s+Type\s*[:\-]?[ \t]+([A-Za-z][A-Za-z\s]{1,25})",
        "crop_type": r"Crop\s+Type\s*[:\-]?[ \t]+([A-Za-z][A-Za-z\s]{1,25})",
        "city": r"(?:City|Distt?\.?|District)\s*[:\-]?[ \t]+([A-Za-z][A-Za-z\s]{1,30})",
    }

    values = {}
    for key, pattern in numeric_patterns.items():
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            raw_num = next((g for g in match.groups() if g is not None), None)
            if raw_num:
                try:
                    values[key] = _to_number(raw_num)
                except ValueError:
                    pass

    for key, pattern in text_patterns.items():
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            raw = match.group(1).strip().split("\n")[0].strip(" .,(|")
            # Trim trailing common parenthetical state like "(Uttar Pradesh)"
            raw = re.split(r"\s+\(", raw)[0].strip()
            if raw and raw.lower() not in _INVALID_TEXT_VALUES:
                values[key] = raw

    return _normalize_soil_dict(values)


def extract_soil_values(text: str) -> dict:
    # 1. Clean regex extraction from row-ordered OCR lines
    regex_vals = _extract_regex(text)

    # 2. Always enrich & cross-check with Groq LLM so tabular/scanned OCR errors are resolved cleanly
    ai_vals = _extract_with_groq(text)

    merged = dict(regex_vals)
    for k, v in ai_vals.items():
        if v is None or v == "":
            continue
        # Trust LLM alignment for fields where multi-column alignment helps, keeping regex decimal hits over rounded ones
        if k not in merged or (k in {"ph", "soluble_solids", "maximum_dry_density", "soil_type", "crop_type"}):
            merged[k] = v
        elif k == "cbr_soaked" and (float(v) % 1 != 0 or float(merged[k]) % 1 == 0):
            merged[k] = v

    return _normalize_soil_dict(merged)
