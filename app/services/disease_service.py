import json
import re
from app.repositories import chatbot_repository, disease_repository

TREATMENTS = {
    "Rice___Leaf_blast": {
        "symptoms": "Elliptical/spindle-shaped lesions with greyish-white centers and reddish-brown necrotic margins on leaves.",
        "treatment": "Spray Tricyclazole 75 WP (0.6 g/L) or Isoprothiolane 40 EC (1.5 mL/L); avoid excessive top-dressing nitrogen.",
        "prevention": "Use blast-resistant varieties, maintain balanced NPK fertilization, and avoid field moisture stress.",
        "medicine": "Tricyclazole 75% WP, Azoxystrobin 23% SC, Kasugamycin 3% SL",
    },
    "Tomato___Early_blight": {
        "symptoms": "Dark brown concentric target-like spots surrounded by a yellow chlorotic halo starting on older lower leaves.",
        "treatment": "Prune affected lower foliage immediately and spray Mancozeb (2 g/L) or Azoxystrobin at 7–10 day intervals.",
        "prevention": "Mulch soil surface to stop soil splash, practice 2–3 year crop rotation, and use drip irrigation.",
        "medicine": "Mancozeb 75% WP, Chlorothalonil 75% WP, Copper Oxychloride",
    },
    "Tomato___Late_blight": {
        "symptoms": "Large water-soaked dark brown to blackish lesions expanding rapidly under humid weather.",
        "treatment": "Remove heavily infected leaves cleanly and spray Metalaxyl + Mancozeb (2.5 g/L) or Cymoxanil blend.",
        "prevention": "Space plants for airflow, avoid evening overhead irrigation, and destroy infected plant debris.",
        "medicine": "Metalaxyl-M 4% + Mancozeb 64% WP, Dimethomorph, Copper Hydroxide",
    },
    "Corn___Common_rust": {
        "symptoms": "Cinnamon-brown oval pustules scattered on upper and lower leaf surfaces breaking through the epidermis.",
        "treatment": "Apply Mancozeb (2 g/L) or Propiconazole 25 EC (1 mL/L) when pustules appear on upper leaves.",
        "prevention": "Plant rust-tolerant hybrids early in the season and remove volunteer cereal hosts.",
        "medicine": "Propiconazole 25% EC, Azoxystrobin, Mancozeb 75% WP",
    },
    "Tomato___Tomato_Yellow_Leaf_Curl_Virus": {
        "symptoms": "Upward curling leaf margins, interveinal yellowing, and stunted shoot growth transmitted by whiteflies.",
        "treatment": "Control whitefly vectors promptly using Neem Oil (5 mL/L) or Imidacloprid 17.8 SL (0.5 mL/L).",
        "prevention": "Install yellow sticky traps, erect insect-proof netting early, and rogue severely curled plants.",
        "medicine": "Imidacloprid 17.8% SL, Thiamethoxam 25% WG, Cold-pressed Neem Oil",
    },
    "Squash___Powdery_mildew": {
        "symptoms": "Chalky white powdery fungal patches spreading across leaf surfaces, causing premature leaf senescence.",
        "treatment": "Spray wettable Sulfur (2 g/L) or Potassium Bicarbonate / Hexaconazole during cooler hours.",
        "prevention": "Ensure adequate sunlight penetration and avoid dense foliage crowding.",
        "medicine": "Wettable Sulfur 80% WP, Hexaconazole 5% SC, Myclobutanil",
    },
    "Leaf___Spot_Infection": {
        "symptoms": "Localized brown/grey necrotic lesions disrupting chlorophyll on green foliage.",
        "treatment": "Isolate severely spotted leaves and apply broad-spectrum Copper Oxychloride (2 g/L) or Mancozeb.",
        "prevention": "Water at root zone early morning, disinfect pruning tools, and maintain balanced potassium nutrition.",
        "medicine": "Copper Oxychloride 50% WP, Mancozeb 75% WP, Carbendazim 50% WP",
    },
    "Healthy___Leaf": {
        "symptoms": "Uniform vibrant chlorophyll distribution with minimal blemishes and intact leaf margins.",
        "treatment": "No chemical fungicide required — continue balanced irrigation, nutrition, and weekly pest scouting.",
        "prevention": "Maintain preventative bio-compost nutrition and monitor underside of leaves after rain.",
        "medicine": "None required (preventative Pseudomonas fluorescens optional)",
    },
}

DEFAULT_PLAN = {
    "symptoms": "Visible discoloration or focal lesions detected across leaf blade area.",
    "treatment": "Remove heavily affected foliage and apply Copper Oxychloride (2 g/L) or consult a local agronomist.",
    "prevention": "Improve airflow, drip-irrigate at the root zone, and maintain balanced NPK + micronutrient fertilization.",
    "medicine": "Copper Oxychloride 50% WP, Mancozeb 75% WP",
}


def _enrich_plan_with_groq(disease_name: str, is_healthy: bool) -> dict | None:
    if is_healthy:
        return None
    client = chatbot_repository._get_client()
    if not client:
        return None
    prompt = (
        f"Provide concise farmer clinical guidance for plant condition '{disease_name}' as valid JSON with keys: "
        "symptoms, treatment, prevention, medicine (each 1-2 short practical sentences). Return ONLY JSON."
    )
    for model_name in ["openai/gpt-oss-120b", "qwen/qwen3.8-27b", "openai/gpt-oss-20b"]:
        try:
            resp = client.chat.completions.create(
                model=model_name,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=450,
                temperature=0.2,
            )
            raw = (resp.choices[0].message.content or "").strip()
            raw = re.sub(r"<think>.*?</think>", "", raw, flags=re.DOTALL).strip()
            m = re.search(r"\{.*\}", raw, re.DOTALL)
            if m:
                parsed = json.loads(m.group(0))
                if isinstance(parsed, dict) and parsed.get("treatment"):
                    return parsed
        except Exception:
            continue
    return None


def diagnose_leaf_image(image_path):
    result = disease_repository.predict_disease(image_path)

    label = result["label"]
    is_healthy = "healthy" in label.lower()
    display_name = label.replace("___", " - ").replace("_", " ")
    conf = round(float(result.get("confidence", 0)), 2)

    plan = TREATMENTS.get(label)
    if not plan:
        plan = _enrich_plan_with_groq(display_name, is_healthy) or DEFAULT_PLAN

    return {
        "disease": display_name,
        "confidence": conf,
        "confidence_percent": conf,
        "is_healthy": is_healthy,
        "symptoms": plan.get("symptoms", DEFAULT_PLAN["symptoms"]),
        "treatment": plan.get("treatment", DEFAULT_PLAN["treatment"]),
        "prevention": plan.get("prevention", DEFAULT_PLAN["prevention"]),
        "medicine": plan.get("medicine", DEFAULT_PLAN["medicine"]),
    }
