import os
from dotenv import load_dotenv

load_dotenv()

TESSERACT_PATH = os.getenv(
    "TESSERACT_PATH",
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)
APP_NAME = os.getenv("APP_NAME", "EatSafe API")
VERSION = os.getenv("VERSION", "1.0.0")