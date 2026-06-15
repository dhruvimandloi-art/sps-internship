import cv2
import numpy as np
import pytesseract
from PIL import Image
from flask import current_app


def preprocess_image(image_path: str) -> np.ndarray:
    img = cv2.imread(image_path)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    denoised = cv2.medianBlur(gray, 3)
    threshold = cv2.adaptiveThreshold(
        denoised, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 31, 11
    )
    return threshold


def extract_text(image_path: str) -> str:
    tesseract_cmd = current_app.config.get("TESSERACT_CMD")
    if tesseract_cmd:
        pytesseract.pytesseract.tesseract_cmd = tesseract_cmd

    processed = preprocess_image(image_path)
    pil_image = Image.fromarray(processed)
    text = pytesseract.image_to_string(pil_image, config="--oem 3 --psm 6")
    return text.strip()
