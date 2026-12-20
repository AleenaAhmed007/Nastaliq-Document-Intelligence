"""Page layout: YOLO field preset when checkpoints exist, otherwise line projection."""
from __future__ import annotations

import hashlib
from argparse import Namespace
from pathlib import Path

from PIL import Image, ImageOps

from .runtime import LAYOUT_FIELD_ARGS, ROOT, ensure_imports, layout_checkpoints, yolo_ready

CLASSES = (
    "header_department", "reference_no", "date", "subject", "body",
    "table", "stamp_signature", "distribution_list", "text_line",
)


def open_page(path: Path) -> Image.Image:
    with Image.open(path) as image:
        return ImageOps.exif_transpose(image).convert("RGB")


def file_digest(path: Path) -> str:
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def _parse_field_args() -> Namespace | None:
    if not LAYOUT_FIELD_ARGS.is_file():
        return None
    ensure_imports()
    from predict_layout import detector_args
    import argparse

    parser = argparse.ArgumentParser(fromfile_prefix_chars="@")
    detector_args(parser)
    try:
        args = parser.parse_args(["@" + str(LAYOUT_FIELD_ARGS)])
    except SystemExit:
        return None
    # The checked-in preset uses repository-relative paths, even when the
    # backend or CLI is launched from a different working directory.
    args.regions = ROOT / args.regions
    if args.lines:
        args.lines = ROOT / args.lines
    args.region_view = [(ROOT / path, size) for path, size in args.region_view]
    return args


def _simple_yolo_args() -> Namespace | None:
    ckpt = layout_checkpoints()
    if not ckpt["regions"].is_file():
        return None
    args = Namespace(
        regions=ckpt["regions"],
        lines=ckpt["lines"] if ckpt["lines"].is_file() else None,
        region_size=1024,
        region_view=[],
        region_fusion_iou=None,
        line_size=1024,
        line_height_scale=1.0,
        conf=0.25,
        field_conf={},
        line_conf=0.25,
        iou=0.4,
        device="cpu",
    )
    return args


class LayoutEngine:
    def __init__(self):
        self.mode = "fallback"
        self._detectors = None
        self._settings = {"mode": "fallback"}
        if not yolo_ready():
            return
        ensure_imports()
        from predict_layout import Detectors, detector_settings

        args = None
        ckpt = layout_checkpoints()
        if all(ckpt[name].is_file() for name in (
            "regions_ls448", "regions_ls640", "regions_416", "lines_batch4"
        )):
            args = _parse_field_args()
        if args is None:
            args = _simple_yolo_args()
        if args is None:
            return
        try:
            self._detectors = Detectors(args)
            self._settings = detector_settings(args)
            self._settings["mode"] = "yolo"
            self.mode = "yolo"
        except Exception as exc:
            self._settings = {"mode": "fallback", "yolo_error": str(exc)}
            self._detectors = None
            self.mode = "fallback"

    def detect(self, image_path: Path, image: Image.Image, output: Path) -> dict:
        if self._detectors is not None:
            return self._detect_yolo(image_path, image, output)
        return self._detect_fallback(image_path, image, output)

    def _identity(self, image_path: Path) -> dict:
        stem = image_path.stem
        if "_p" in stem:
            doc, _, number = stem.rpartition("_p")
            if number.isdigit():
                return {"document_id": doc, "page_number": int(number), "page_id": stem}
        return {"document_id": stem, "page_number": 1, "page_id": stem}

    def _detect_yolo(self, image_path: Path, image: Image.Image, output: Path) -> dict:
        ensure_imports()
        from predict_layout import page_record

        record = page_record(image_path, image, self._detectors.predict(image), output)
        record["settings"] = self._settings
        record["layout_mode"] = "yolo"
        return record

    def _detect_fallback(self, image_path: Path, image: Image.Image, output: Path) -> dict:
        ensure_imports()
        import cv2
        import numpy as np
        from ocr_image import detect_lines

        gray = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2GRAY)
        boxes = detect_lines(gray)
        identity = self._identity(image_path)
        detections = []
        lines = []
        crop_dir = output / "crops"
        crop_dir.mkdir(parents=True, exist_ok=True)
        for index, (x, y, w, h, row) in enumerate(boxes, 1):
            bbox = [int(x), int(y), int(x + w), int(y + h)]
            det_id = f"DET_{index:03d}"
            line_id = f"LINE_{index:03d}"
            detection = {
                "class_name": "text_line",
                "class_id": CLASSES.index("text_line"),
                "bbox_xyxy": bbox,
                "confidence": 0.5,
                "detection_id": det_id,
            }
            detections.append(detection)
            crop = crop_dir / f"{image_path.stem}_{line_id}.png"
            image.crop(bbox).save(crop)
            lines.append({
                **identity,
                **detection,
                "line_id": line_id,
                "row": int(row),
                "region_id": None,
                "region_ids": [],
                "region_type": None,
                "crop_path": crop.as_posix(),
                "ocr_text": None,
            })
        return {
            **identity,
            "image": image_path.as_posix(),
            "image_sha256": file_digest(image_path),
            "image_width": image.width,
            "image_height": image.height,
            "detections": detections,
            "lines": lines,
            "settings": self._settings,
            "layout_mode": "fallback",
        }


def add_heuristic_regions(record: dict) -> dict:
    """Attach coarse field boxes from OCR text when YOLO field regions are missing."""
    detections = record["detections"]
    if any(d["class_name"] != "text_line" for d in detections):
        return record
    from .fields import guess_field_lines

    guessed = guess_field_lines(record.get("lines") or [])
    next_id = len(detections) + 1
    class_for = {
        "department": "header_department",
        "reference_no": "reference_no",
        "date": "date",
        "subject": "subject",
    }
    for field, line in guessed.items():
        if not line:
            continue
        class_name = class_for[field]
        detections.append({
            "class_name": class_name,
            "class_id": CLASSES.index(class_name),
            "bbox_xyxy": list(line["bbox_xyxy"]),
            "confidence": 0.35,
            "detection_id": f"DET_{next_id:03d}",
            "source": "heuristic",
        })
        line["region_id"] = f"DET_{next_id:03d}"
        line["region_type"] = class_name
        line["region_ids"] = [f"DET_{next_id:03d}"]
        next_id += 1
    record["detections"] = detections
    return record
