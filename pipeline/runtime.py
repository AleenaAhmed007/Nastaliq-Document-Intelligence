"""Shared paths, import setup, and engine availability for the document pipeline."""
from __future__ import annotations

import os
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"
FRONTEND = ROOT / "frontend"
APP_RESULTS = ROOT / "results" / "app"
SAMPLE_DIR = ROOT / "data" / "interim" / "images"
PROCESSED_PAGES = ROOT / "data" / "processed" / "pages"

LAYOUT_FIELD_ARGS = ROOT / "configs" / "layout_fields.args"
LAYOUT_MULTI_ARGS = ROOT / "configs" / "layout_multiscale.args"
FT_WEIGHTS = ROOT / "models" / "utrnet_ft_run1" / "best.pt"
UTRNET_DIR = ROOT / "third_party" / "UTRNet"
UTRNET_PRETRAINED = UTRNET_DIR / "saved_models" / "UTRNet-Large" / "best_norm_ED.pth"
UTRNET_CHARSET = UTRNET_DIR / "UrduGlyphs.txt"

SAMPLE_PAGES = (
    "AJK_0150_p01",
    "AJK_0023_p01",
    "AJK_0056_p01",
    "AJK_0102_p01",
)


def ensure_imports() -> None:
    """Make repo-root packages and existing scripts importable."""
    for path in (str(ROOT), str(SCRIPTS)):
        if path not in sys.path:
            sys.path.insert(0, path)


def layout_checkpoints() -> dict[str, Path]:
    return {
        "regions_ls448": ROOT / "models" / "layout" / "regions_ls448" / "weights" / "best.pt",
        "regions_ls640": ROOT / "models" / "layout" / "regions_ls640" / "weights" / "best.pt",
        "regions_416": ROOT / "models" / "layout_yolov8n" / "best.pt",
        "lines_batch4": ROOT / "models" / "layout" / "lines_batch4" / "weights" / "best.pt",
        "regions": ROOT / "models" / "layout" / "regions" / "weights" / "best.pt",
        "lines": ROOT / "models" / "layout" / "lines" / "weights" / "best.pt",
    }


def yolo_ready() -> bool:
    ckpt = layout_checkpoints()
    field = all(ckpt[name].is_file() for name in (
        "regions_ls448", "regions_ls640", "regions_416", "lines_batch4"
    ))
    simple = ckpt["regions"].is_file()
    return field or simple


def utrnet_weights() -> Path | None:
    if FT_WEIGHTS.is_file():
        return FT_WEIGHTS
    if UTRNET_PRETRAINED.is_file() and UTRNET_CHARSET.is_file():
        return UTRNET_PRETRAINED
    return None


def tesseract_exe() -> str | None:
    found = shutil.which("tesseract")
    return found if found else None


def gemini_ready() -> bool:
    ensure_imports()
    try:
        from llm_correction import detect_api_keys
        return bool(detect_api_keys().get("found"))
    except Exception:
        return bool(os.getenv("GEMINI_API_KEY"))


def availability() -> dict:
    weights = utrnet_weights()
    tess = tesseract_exe()
    return {
        "layout": "yolo" if yolo_ready() else "fallback",
        "ocr": (
            "utrnet+tesseract" if weights and tess
            else "utrnet" if weights
            else "tesseract" if tess
            else "unavailable"
        ),
        "utrnet_weights": (
            "fine-tuned" if weights == FT_WEIGHTS
            else "pretrained" if weights
            else None
        ),
        "tesseract": bool(tess),
        "llm": gemini_ready(),
        "yolo_checkpoints": yolo_ready(),
    }
