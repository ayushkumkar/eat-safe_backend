from pydantic import BaseModel
from typing import Optional, Dict

class NutrientInfo(BaseModel):
    calories: float = 0
    protein: float = 0
    carbohydrates: float = 0
    sugar: float = 0
    fat: float = 0
    saturatedFat: float = 0
    sodium: float = 0
    fiber: float = 0

class AuthenticityResult(BaseModel):
    status: str  # AUTHENTIC / SUSPICIOUS / FAKE
    fssaiValid: bool
    fssaiNumber: str
    brandMatch: bool
    detectedBrand: str
    confidence: float

class ScanResponse(BaseModel):
    productName: str
    brand: str
    fssaiNumber: str
    authenticityStatus: str
    authenticityDetails: AuthenticityResult
    nutritionScore: float
    scoreLabel: str
    nutrients: NutrientInfo
    warnings: list[str]
    extractedText: str