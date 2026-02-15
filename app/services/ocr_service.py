import pytesseract
import cv2
import numpy as np
from PIL import Image
import io
from app.core.config import TESSERACT_PATH

pytesseract.pytesseract.tesseract_cmd = TESSERACT_PATH

def preprocess_image(image_bytes: bytes) -> np.ndarray:
    """Preprocess image for better OCR accuracy"""
    # Convert bytes to numpy array
    nparr = np.frombuffer(image_bytes, np.uint8)
    img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

    # Resize if too small
    height, width = img.shape[:2]
    if width < 800:
        scale = 800 / width
        img = cv2.resize(img, None, fx=scale, fy=scale,
                        interpolation=cv2.INTER_CUBIC)

    # Convert to grayscale
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    # Apply denoising
    denoised = cv2.fastNlMeansDenoising(gray, h=10)

    # Apply adaptive thresholding
    thresh = cv2.adaptiveThreshold(
        denoised, 255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY, 11, 2
    )

    return thresh

def extract_text(image_bytes: bytes) -> str:
    """Extract all text from image using OCR"""
    try:
        processed = preprocess_image(image_bytes)

        # OCR config for best accuracy
        config = r'--oem 3 --psm 6'
        text = pytesseract.image_to_string(
            processed,
            config=config,
            lang='eng'
        )
        return text.strip()
    except Exception as e:
        print(f"OCR Error: {e}")
        return ""

def extract_text_with_data(image_bytes: bytes) -> dict:
    """Extract text with position data"""
    try:
        processed = preprocess_image(image_bytes)
        data = pytesseract.image_to_data(
            processed,
            output_type=pytesseract.Output.DICT
        )
        return data
    except Exception as e:
        print(f"OCR Data Error: {e}")
        return {}