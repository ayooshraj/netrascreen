"""The only place Django touches machine learning.

Views call `predict(path)`. Which model runs is chosen by settings.DR_BACKEND, so
swapping a demo model for a real one never changes a view or template.
"""
from dataclasses import dataclass

from django.conf import settings
from django.core.exceptions import ImproperlyConfigured
from PIL import Image


@dataclass
class PredictionResult:
    grade: int            # 0 (No DR) .. 4 (Proliferative)
    confidence: float     # 0..1
    heatmap: Image.Image  # explanation overlay on the retinal photo
    model_version: str    # starts with "demo" for the placeholder backend


def predict(image_path) -> PredictionResult:
    backend = getattr(settings, "DR_BACKEND", "auto")
    if backend == "auto":
        backend = "onnx" if _onnx_ready() else "demo"
    if backend == "demo":
        from . import demo_backend

        return demo_backend.predict(image_path)
    if backend == "onnx":
        from . import onnx_backend

        return onnx_backend.predict(image_path)
    raise ImproperlyConfigured(f"Unknown DR_BACKEND: {backend!r}")


def _onnx_ready():
    """True when onnxruntime is installed and the model files have been downloaded."""
    try:
        from . import onnx_backend
    except ImportError:
        return False
    return onnx_backend.weights_available()
