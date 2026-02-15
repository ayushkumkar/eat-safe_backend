import re

# Known valid FSSAI number prefixes by state
VALID_STATE_CODES = [
    '10', '11', '12', '13', '14', '21', '22', '23',
    '24', '25', '26', '27', '28', '29', '30', '31',
    '32', '33', '34', '35', '36', '37', '38'
]

def extract_fssai(text: str) -> str:
    """Extract FSSAI number from OCR text"""

    # Pattern 1: FSSAI followed by number
    patterns = [
        r'FSSAI[:\s#]*([0-9]{14})',
        r'Lic[:\s.]*No[:\s.]*([0-9]{14})',
        r'License[:\s]*No[:\s]*([0-9]{14})',
        r'FSSAI[:\s]*Lic[:\s]*([0-9]{14})',
        r'\b([0-9]{14})\b',  # Any 14-digit number
    ]

    text_upper = text.upper()

    for pattern in patterns:
        matches = re.findall(pattern, text_upper, re.IGNORECASE)
        if matches:
            return matches[0]

    return ""

def validate_fssai(fssai_number: str) -> dict:
    """Validate FSSAI number format and structure"""

    if not fssai_number:
        return {
            "valid": False,
            "reason": "FSSAI number not found on label"
        }

    # Remove spaces and dashes
    cleaned = re.sub(r'[\s\-]', '', fssai_number)

    # Check length — must be 14 digits
    if len(cleaned) != 14:
        return {
            "valid": False,
            "reason": f"Invalid length: {len(cleaned)} digits (expected 14)"
        }

    # Check all digits
    if not cleaned.isdigit():
        return {
            "valid": False,
            "reason": "FSSAI number must contain only digits"
        }

    # Check state code (first 2 digits)
    state_code = cleaned[:2]
    if state_code not in VALID_STATE_CODES:
        return {
            "valid": False,
            "reason": f"Invalid state code: {state_code}"
        }

    return {
        "valid": True,
        "reason": "Valid FSSAI number",
        "formatted": cleaned
    }