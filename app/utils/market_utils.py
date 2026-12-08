def normalize(text: str) -> str:
    """Lowercase and strip whitespace for consistent comparisons."""
    return (text or "").strip().lower()


_CITY_ALIASES = {
    "bangalore": ["bangalore", "bengaluru"],
    "bengaluru": ["bengaluru", "bangalore"],
    "mumbai": ["mumbai", "bombay"],
    "chennai": ["chennai", "madras"],
    "kolkata": ["kolkata", "calcutta"],
    "gurugram": ["gurugram", "gurgaon"],
    "gurgaon": ["gurgaon", "gurugram"],
    "prayagraj": ["prayagraj", "allahabad"],
    "allahabad": ["allahabad", "prayagraj"],
    "varanasi": ["varanasi", "benares", "banaras"],
    "ahmednagar": ["ahilyanagar", "ahmednagar"],
    "ahilyanagar": ["ahilyanagar", "ahmednagar"],
    "mysore": ["mysuru", "mysore"],
    "mysuru": ["mysuru", "mysore"],
    "baroda": ["vadodara", "baroda"],
    "trivandrum": ["thiruvananthapuram", "trivandrum"],
}

_CROP_ALIASES = {
    "rice": ["rice", "paddy"],
    "paddy": ["paddy", "rice"],
    "corn": ["corn", "maize"],
    "maize": ["maize", "corn"],
    "chilli": ["chilli", "chili"],
    "chili": ["chili", "chilli"],
    "chickpea": ["chickpea", "bengal gram", "gram"],
    "chana": ["bengal gram", "chana", "gram"],
    "arhar": ["arhar", "tur", "pigeon pea", "red gram"],
    "groundnut": ["groundnut", "ground nut"],
    "sugarcane": ["sugarcane", "sugar cane"],
}


def text_matches(query: str, field_value: str) -> bool:
    """Check if a search query (or its common Indian mandi/city alias) matches the field value."""
    q = normalize(query)
    f = normalize(field_value)
    if not q or not f:
        return False
    if q in f:
        return True
    for alias in _CITY_ALIASES.get(q, ()):
        if alias in f:
            return True
    for alias in _CROP_ALIASES.get(q, ()):
        if alias in f:
            return True
    return False
