"""Placeholder backend so the whole site runs without ML libraries.

It is NOT a medical model: the grade is derived from a hash of the image, and the
heatmap is a simple contrast map. The UI labels every demo result clearly.
"""
import hashlib

from PIL import Image, ImageFilter, ImageOps

from .predictor import PredictionResult

MODEL_VERSION = "demo-placeholder"


def predict(image_path) -> PredictionResult:
    with Image.open(image_path) as src:
        img = src.convert("RGB")
    img.thumbnail((1024, 1024))

    digest = hashlib.sha256(img.resize((64, 64)).tobytes()).digest()
    roll = digest[0] % 100
    grade = 0 if roll < 45 else 1 if roll < 65 else 2 if roll < 85 else 3 if roll < 95 else 4
    confidence = round(0.62 + digest[1] / 255 * 0.3, 3)

    # Contrast map of the green channel, blurred and colourised like a Grad-CAM overlay.
    green = img.split()[1]
    gray = ImageOps.autocontrast(ImageOps.invert(green)).filter(ImageFilter.GaussianBlur(14))
    heat = ImageOps.colorize(gray, black="#1e3a8a", mid="#facc15", white="#ef4444").convert("RGB")
    overlay = Image.blend(img, heat, 0.45)

    return PredictionResult(grade, confidence, overlay, MODEL_VERSION)
