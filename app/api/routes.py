from fastapi import APIRouter, File, UploadFile, HTTPException
from app.services.ocr_service import extract_text
from app.services.authenticity_service import check_authenticity
from app.services.nutrition_service import (
    extract_nutrients,
    calculate_nutrition_score,
    extract_product_name
)

router = APIRouter()

@router.get("/health")
def health_check():
    return {"status": "EatSafe API is running ✅"}

@router.post("/scan")
async def scan_product(
    front: UploadFile = File(...),
    back: UploadFile = File(...)
):
    try:
        print("✅ Received scan request")

        front_bytes = await front.read()
        back_bytes = await back.read()

        print("🔍 Running OCR on front image...")
        front_text = extract_text(front_bytes)
        print(f"✅ Front Text:\n{front_text}\n")

        print("🔍 Running OCR on back image...")
        back_text = extract_text(back_bytes)
        print(f"✅ Back Text:\n{back_text}\n")

        combined_text = front_text + "\n" + back_text

        print("🔍 Checking authenticity...")
        auth_result = check_authenticity(combined_text)
        print(f"✅ Auth result: {auth_result}")

        print("🔍 Extracting nutrients...")
        nutrients = extract_nutrients(back_text)
        print(f"✅ Nutrients: {nutrients}")

        score_result = calculate_nutrition_score(nutrients)
        print(f"✅ Score: {score_result}")

        # Smart product name extraction
        product_name = extract_product_name(front_text) or \
                       extract_product_name(back_text)

        if product_name == "Unknown Product":
            brand = auth_result["detectedBrand"]
            text_lower = (front_text + back_text).lower()
            if "biscuit" in text_lower:
                product_name = f"{brand} Biscuits"
            elif "noodle" in text_lower:
                product_name = f"{brand} Noodles"
            elif "chips" in text_lower:
                product_name = f"{brand} Chips"
            elif "chocolate" in text_lower:
                product_name = f"{brand} Chocolate"
            elif "juice" in text_lower:
                product_name = f"{brand} Juice"
            elif "bread" in text_lower:
                product_name = f"{brand} Bread"
            elif "gluco" in text_lower:
                product_name = f"{brand} Gluco Biscuits"
            else:
                product_name = f"{brand} Product"

        print(f"✅ Product name: {product_name}")

        return {
            "productName": product_name,
            "brand": auth_result["detectedBrand"],
            "fssaiNumber": auth_result["fssaiNumber"],
            "authenticityStatus": auth_result["status"],
            "authenticityDetails": auth_result,
            "nutritionScore": score_result["score"],
            "scoreLabel": score_result["label"],
            "nutrients": nutrients,
            "warnings": score_result["warnings"],
            "frontText": front_text,
            "backText": back_text,
        }

    except Exception as e:
        import traceback
        error_details = traceback.format_exc()
        print(f"❌ ERROR: {str(e)}")
        print(f"❌ TRACEBACK:\n{error_details}")
        raise HTTPException(
            status_code=500,
            detail=f"Analysis failed: {str(e)}"
        )