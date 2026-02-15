from fuzzywuzzy import fuzz
from app.services.fssai_service import extract_fssai, validate_fssai

# Known authentic Indian food brands database
KNOWN_BRANDS = [
    "maggi", "nestle", "britannia", "amul", "parle",
    "haldiram", "lays", "pepsico", "coca cola", "pepsi",
    "mcdonald", "cadbury", "mondelez", "itc", "dabur",
    "marico", "patanjali", "mother dairy", "kwality walls",
    "hindustan unilever", "hul", "godrej", "bikaji",
    "priya gold", "sunfeast", "yippee", "top ramen",
    "knorr", "kissan", "heinz", "kelloggs", "quaker",
    "mtr", "gits", "everest", "mdh", "catch",
    "tata", "tata salt", "tata tea", "taj mahal",
    "red label", "brooke bond", "lipton", "bru",
    "nescafe", "boost", "horlicks", "complan",
    "fortune", "saffola", "aashirvaad", "pillsbury",
    "annapurna", "ching's", "smith jones"
]

def detect_brand(text: str) -> dict:
    """Detect brand name from OCR text using fuzzy matching"""
    text_lower = text.lower()
    words = text_lower.split()

    best_match = ""
    best_score = 0

    # Check each known brand against extracted text
    for brand in KNOWN_BRANDS:
        # Direct contains check
        if brand in text_lower:
            return {
                "detected": brand.title(),
                "confidence": 100,
                "matched": True
            }

        # Fuzzy match against each word/phrase
        score = fuzz.partial_ratio(brand, text_lower)
        if score > best_score:
            best_score = score
            best_match = brand

    if best_score >= 80:
        return {
            "detected": best_match.title(),
            "confidence": best_score,
            "matched": True
        }
    elif best_score >= 60:
        return {
            "detected": best_match.title(),
            "confidence": best_score,
            "matched": False  # Suspicious
        }

    return {
        "detected": "Unknown",
        "confidence": best_score,
        "matched": False
    }

def check_authenticity(text: str) -> dict:
    """Full authenticity check combining FSSAI + brand"""

    # Extract and validate FSSAI
    fssai_number = extract_fssai(text)
    fssai_result = validate_fssai(fssai_number)

    # Detect brand
    brand_result = detect_brand(text)

    # Determine overall status
    fssai_valid = fssai_result["valid"]
    brand_matched = brand_result["matched"]
    brand_confidence = brand_result["confidence"]

    if fssai_valid and brand_matched:
        status = "AUTHENTIC"
        confidence = (100 + brand_confidence) / 2
    elif fssai_valid and not brand_matched:
        status = "SUSPICIOUS"
        confidence = 50.0
    elif not fssai_valid and brand_matched:
        status = "SUSPICIOUS"
        confidence = 40.0
    else:
        status = "FAKE"
        confidence = 10.0

    return {
        "status": status,
        "fssaiValid": fssai_valid,
        "fssaiNumber": fssai_number or "Not Found",
        "brandMatch": brand_matched,
        "detectedBrand": brand_result["detected"],
        "confidence": confidence
    }