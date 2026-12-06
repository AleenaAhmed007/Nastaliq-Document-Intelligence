"""Image preprocessing (OpenCV): grayscale, deskew, denoise, contrast."""
from __future__ import annotations

import cv2
import numpy as np


def load_bgr(path: str) -> np.ndarray:
    img = cv2.imdecode(np.fromfile(path, dtype=np.uint8), cv2.IMREAD_COLOR)
    if img is None:
        raise FileNotFoundError("cannot read image: %s" % path)
    return img


def to_gray(bgr: np.ndarray) -> np.ndarray:
    return cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)


def estimate_skew_degrees(gray: np.ndarray) -> float:
    """Estimate page skew from the dominant text-edge orientation (degrees, CCW)."""
    thr = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)[1]
    edges = cv2.Canny(thr, 50, 150, apertureSize=3)
    lines = cv2.HoughLinesP(edges, 1, np.pi / 180, threshold=120,
                            minLineLength=max(40, gray.shape[1] // 20), maxLineGap=20)
    if lines is None:
        return 0.0
    angles = []
    for x1, y1, x2, y2 in lines[:, 0]:
        if x2 == x1:
            continue
        ang = np.degrees(np.arctan2(y2 - y1, x2 - x1))
        if abs(ang) < 15:                       # near-horizontal text lines
            angles.append(ang)
    if not angles:
        return 0.0
    return float(np.median(angles))


def deskew(gray: np.ndarray, max_degrees: float = 12.0) -> tuple[np.ndarray, float]:
    angle = estimate_skew_degrees(gray)
    if abs(angle) < 0.15 or abs(angle) > max_degrees:
        return gray, 0.0
    h, w = gray.shape[:2]
    m = cv2.getRotationMatrix2D((w / 2.0, h / 2.0), angle, 1.0)
    out = cv2.warpAffine(gray, m, (w, h), flags=cv2.INTER_CUBIC,
                         borderMode=cv2.BORDER_REPLICATE)
    return out, angle


def denoise(gray: np.ndarray) -> np.ndarray:
    return cv2.fastNlMeansDenoising(gray, None, h=8, templateWindowSize=7, searchWindowSize=21)


def enhance_contrast(gray: np.ndarray) -> np.ndarray:
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    return clahe.apply(gray)


def preprocess(bgr: np.ndarray, deskew_page: bool = True) -> dict:
    """
    Run the preprocessing stack from the architecture diagram.

    Returns dict with keys: gray, binary, skew_degrees, processed (enhanced gray).
    """
    gray = to_gray(bgr)
    skew = 0.0
    if deskew_page:
        gray, skew = deskew(gray)
    clean = denoise(gray)
    enhanced = enhance_contrast(clean)
    binary = cv2.threshold(enhanced, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)[1]
    return {"gray": gray, "processed": enhanced, "binary": binary, "skew_degrees": skew}
