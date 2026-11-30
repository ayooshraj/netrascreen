"""Real model backend: a 5-model EfficientNet-B0 ensemble (ONNX) plus an occlusion explanation.

Model: senanurcetin/aptos-retinopathy-grader on Hugging Face (MIT licence), trained on
APTOS-2019. It outputs a regression score per model; the thresholds below turn it into a
0-4 grade. The author reports referable-DR sensitivity of about 0.96 on APTOS and 0.89 on
IDRiD, and warns that it is a research benchmark with no clinical validation.

Explanation: occlusion sensitivity. We hide square patches of the photo one at a time and
measure how much the model's score falls. Warm regions are the ones the model relied on.
This is measured on the model itself (no gradients), which matters because the author found
Grad-CAM on these weights unreliable.
"""
import threading
from pathlib import Path

import numpy as np
import onnxruntime as ort
from PIL import Image, ImageFilter, ImageOps

from .predictor import PredictionResult

WEIGHTS_DIR = Path(__file__).resolve().parent / "weights"
FOLD_FILES = [WEIGHTS_DIR / f"fold{i}.onnx" for i in range(1, 6)]
THRESHOLDS = (0.668, 1.132, 2.324, 3.3)  # score -> grade 0..4 (from the model's export.json)
SIZE = 384
PATCH, STRIDE = 80, 40                   # occlusion window: 8 x 8 = 64 positions
EXPLAIN_FOLDS = 3                        # models used for the explanation (keeps it to a few seconds)
CHUNK = 16                               # occluded copies per ONNX call (limits memory)
FILL_BLUR = 24                           # hidden patches are replaced by a blurred copy of the photo
NOISE_FLOOR = 0.12                       # smallest score drop treated as meaningful (stops noise being stretched)
HEAT_FLOOR = 0.2                         # heat below this share of the maximum is not drawn
MODEL_VERSION = "aptos-effnetb0-5fold-onnx"

_MEAN = np.array([0.485, 0.456, 0.406], dtype=np.float32)
_STD = np.array([0.229, 0.224, 0.225], dtype=np.float32)
_sessions = None
_lock = threading.Lock()


def weights_available():
    return all(p.exists() for p in FOLD_FILES)


def _load_sessions():
    global _sessions
    with _lock:
        if _sessions is None:
            opts = ort.SessionOptions()
            opts.log_severity_level = 3
            _sessions = [
                ort.InferenceSession(str(p), sess_options=opts, providers=["CPUExecutionProvider"])
                for p in FOLD_FILES
            ]
    return _sessions


def _to_grade(score):
    return int(sum(score >= t for t in THRESHOLDS))


def _square(img):
    """Pad to a square with black so the retina is never stretched."""
    w, h = img.size
    side = max(w, h)
    canvas = Image.new("RGB", (side, side), (0, 0, 0))
    canvas.paste(img, ((side - w) // 2, (side - h) // 2))
    return canvas


def _normalise(img):
    arr = np.asarray(img, dtype=np.float32) / 255.0
    arr = (arr - _MEAN) / _STD
    return arr.transpose(2, 0, 1)[None]


def _retina_mask(img):
    """1 inside the circular retina, 0 in the black border, so no heat is drawn outside it."""
    gray = ImageOps.grayscale(img).filter(ImageFilter.GaussianBlur(6))
    return (np.asarray(gray) > 14).astype(np.float32)


def _ensemble_scores(sessions, batch):
    """Mean score across the five models for each image in the batch, plus per-model scores."""
    per_model = np.stack([
        s.run(None, {s.get_inputs()[0].name: batch})[0].reshape(-1) for s in sessions
    ])
    return per_model.mean(axis=0), per_model


def _occlusion_map(sessions, x, fill, mask):
    """Return a SIZE x SIZE array in [0, 1]; higher = hiding this area lowers the score more.

    Each patch is replaced by `fill` (a blurred copy of the same photo), which removes small
    lesions but keeps the surrounding colour, so hiding the black border has no effect.
    """
    sessions = sessions[:EXPLAIN_FOLDS]
    base = float(_ensemble_scores(sessions, x)[0][0])
    starts = range(0, SIZE - PATCH + 1, STRIDE)
    boxes = [(y, xx) for y in starts for xx in starts]
    drops = []
    for i in range(0, len(boxes), CHUNK):
        part = boxes[i:i + CHUNK]
        batch = np.repeat(x, len(part), axis=0)
        for j, (y, xx) in enumerate(part):
            batch[j, :, y:y + PATCH, xx:xx + PATCH] = fill[0, :, y:y + PATCH, xx:xx + PATCH]
        scores, _ = _ensemble_scores(sessions, batch)
        drops.extend(base - scores)

    total = np.zeros((SIZE, SIZE), dtype=np.float32)
    count = np.zeros((SIZE, SIZE), dtype=np.float32)
    for (y, xx), d in zip(boxes, drops):
        total[y:y + PATCH, xx:xx + PATCH] += d
        count[y:y + PATCH, xx:xx + PATCH] += 1
    heat = np.clip(total / np.maximum(count, 1), 0, None) * mask
    # Fixed floor so a healthy eye with tiny noise is not stretched to look dramatic.
    return heat / max(float(heat.max()), NOISE_FLOOR)


def _overlay(img, square, heat):
    side = square.size[0]
    w, h = img.size
    heat_img = Image.fromarray((np.clip(heat, 0, 1) * 255).astype(np.uint8))
    heat_img = heat_img.resize((side, side), Image.BICUBIC).filter(ImageFilter.GaussianBlur(side * 0.04))
    left, top = (side - w) // 2, (side - h) // 2
    heat_img = heat_img.crop((left, top, left + w, top + h))
    colour = ImageOps.colorize(heat_img, black="#fde047", white="#dc2626").convert("RGB")
    # Transparent below HEAT_FLOOR so only areas that really mattered are coloured.
    floor = HEAT_FLOOR * 255
    alpha = heat_img.point(lambda v: int(max(0.0, (v - floor) / (255 - floor)) * 0.8 * 255))
    return Image.composite(colour, img, alpha)


def predict(image_path) -> PredictionResult:
    with Image.open(image_path) as src:
        img = ImageOps.exif_transpose(src).convert("RGB")
    img.thumbnail((1024, 1024))
    square = _square(img)
    small = square.resize((SIZE, SIZE), Image.BICUBIC)
    x = _normalise(small)
    fill = _normalise(small.filter(ImageFilter.GaussianBlur(FILL_BLUR)))

    sessions = _load_sessions()
    mean_score, per_model = _ensemble_scores(sessions, x)
    score = float(mean_score[0])
    grade = _to_grade(score)
    # "Confidence" here is agreement: the share of the five models that reach the same grade.
    agreement = float(np.mean([_to_grade(float(s)) == grade for s in per_model[:, 0]]))

    heat = _occlusion_map(sessions, x, fill, _retina_mask(small))
    return PredictionResult(grade, round(agreement, 3), _overlay(img, square, heat), MODEL_VERSION)
