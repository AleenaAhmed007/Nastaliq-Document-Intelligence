"""Detect regions and optional lines on one or more original page images."""
import argparse
import math
import os
import re
from pathlib import Path

import numpy as np
from PIL import Image, ImageOps

from export_layout_annotations import CLASSES, ROOT, TASKS, digest, write_json

AP_FLOOR = 0.001
MAX_DETECTIONS = 500


def area(box):
    x, y, right, bottom = box
    return (right - x) * (bottom - y)


def intersection(a, b):
    return max(0, min(a[2], b[2]) - max(a[0], b[0])) * max(0, min(a[3], b[3]) - max(a[1], b[1]))


def pixel_box(coords, size):
    """Ultralytics xyxy is already unletterboxed. Round outwards for lossless cropping."""
    if not all(math.isfinite(v) for v in coords):
        return None
    x, y, right, bottom = coords
    if right <= x or bottom <= y:
        return None
    box = [max(0, math.floor(x)), max(0, math.floor(y)),
           min(size[0], math.ceil(right)), min(size[1], math.ceil(bottom))]
    return box if box[0] < box[2] and box[1] < box[3] else None


def open_page(path):
    try:
        with Image.open(path) as im:
            return ImageOps.exif_transpose(im).convert("RGB")
    except (OSError, ValueError) as exc:
        raise ValueError(f"Cannot decode page {path}: {exc}") from exc


def image_sizes(value):
    sizes = [int(item) for item in value.split(",")]
    if min(sizes) <= 0 or len(set(sizes)) != len(sizes):
        raise argparse.ArgumentTypeError("Use distinct positive image sizes")
    return sizes[0] if len(sizes) == 1 else sizes


def field_confidence(value):
    """Optional class-specific operating points; AP always uses the same low floor."""
    thresholds = {}
    for pair in value.split(","):
        name, _, raw = pair.partition("=")
        if name not in TASKS["regions"] or name in thresholds:
            raise argparse.ArgumentTypeError(f"Unknown or repeated region: {name}")
        score = float(raw)
        if not AP_FLOOR <= score <= 1:
            raise argparse.ArgumentTypeError(f"Confidence must be in [{AP_FLOOR}, 1]")
        thresholds[name] = score
    return thresholds


def fuse_scales(views, iou_threshold):
    """Fuse same-class boxes in original pixels, one vote per checkpoint/scale view."""
    groups = {}
    for scale, detections in enumerate(views):
        for detection in detections:
            groups.setdefault(detection["class_id"], []).append((scale, detection))
    fused = []
    for candidates in groups.values():
        candidates.sort(key=lambda item: -item[1]["confidence"])
        boxes = np.array([d["bbox_xyxy"] for _, d in candidates], dtype=float)
        scores = np.array([d["confidence"] for _, d in candidates])
        areas = np.prod(boxes[:, 2:] - boxes[:, :2], axis=1)
        available = np.ones(len(boxes), dtype=bool)
        for i, (_, seed) in enumerate(candidates):
            if not available[i]:
                continue
            extent = np.minimum(boxes[:, 2:], boxes[i, 2:]) - np.maximum(boxes[:, :2], boxes[i, :2])
            common = np.prod(extent.clip(min=0), axis=1)
            iou = common / (areas + areas[i] - common)
            cluster = np.flatnonzero(available & (iou >= iou_threshold))
            available[cluster] = False
            votes = {}
            for index in cluster:
                votes.setdefault(candidates[index][0], index)
            keep = list(votes.values())
            # A missed view contributes zero: isolated false positives rank below consensus.
            confidence = float(scores[keep].sum() / len(views))
            if confidence >= AP_FLOOR:
                box = np.average(boxes[keep], axis=0, weights=scores[keep]).round().astype(int)
                if box[0] < box[2] and box[1] < box[3]:
                    fused.append(dict(seed, bbox_xyxy=box.tolist(), confidence=confidence))
    return sorted(fused, key=lambda d: -d["confidence"])[:MAX_DETECTIONS]


def detector_args(parser):
    parser.add_argument("--regions", type=Path, default=Path("models/layout/regions/weights/best.pt"))
    parser.add_argument("--lines", type=Path, help="Optional pass-2 text_line checkpoint")
    parser.add_argument("--region-size", type=image_sizes, default=1024,
                        help="One resolution, or comma-separated resolutions for box fusion")
    parser.add_argument("--region-view", action="append", nargs=2, default=[],
                        metavar=("WEIGHTS", "SIZE"), help="Additional region checkpoint and size")
    parser.add_argument("--region-fusion-iou", type=float,
                        help="Region box fusion IoU; defaults to the NMS IoU")
    parser.add_argument("--line-size", type=image_sizes, default=1024,
                        help="One resolution, or comma-separated resolutions for box fusion")
    parser.add_argument("--line-height-scale", type=float, default=1.0,
                        help="Scale line heights about their centers to remove excess padding (0,1]")
    parser.add_argument("--conf", type=float, default=0.25)
    parser.add_argument("--field-conf", type=field_confidence, default={},
                        help="Override region thresholds, e.g. date=0.1,reference_no=0.3")
    parser.add_argument("--line-conf", type=float, default=0.25)
    parser.add_argument("--iou", type=float, default=0.4, help="Class-aware NMS IoU")
    parser.add_argument("--device", default=None)


def detector_settings(args):
    extra = {}
    if args.region_view:
        extra["region_views"] = [{"sha256": digest(Path(path)), "size": int(size)}
                                 for path, size in args.region_view]
    if args.region_fusion_iou is not None:
        extra["region_fusion_iou"] = args.region_fusion_iou
    if args.field_conf:
        extra["field_conf"] = args.field_conf.copy()
    return {"classes": list(CLASSES if args.lines else CLASSES[:-1]),
            "regions_sha256": digest(args.regions),
            "lines_sha256": digest(args.lines) if args.lines else None,
            "region_size": args.region_size, "line_size": args.line_size,
            "line_height_scale": args.line_height_scale,
            **extra,
            "conf": args.conf, "line_conf": args.line_conf, "iou": args.iou,
            "class_aware_nms": True, "max_det": MAX_DETECTIONS, "device": args.device}


class Detectors:
    def __init__(self, args):
        if not all(AP_FLOOR <= v <= 1 for v in (args.conf, args.line_conf, args.iou)):
            raise ValueError(f"Confidence and NMS thresholds must be in [{AP_FLOOR}, 1]")
        if not 0 < args.line_height_scale <= 1:
            raise ValueError("Line height scale must be in (0, 1]")
        if args.region_fusion_iou is not None and not 0 < args.region_fusion_iou <= 1:
            raise ValueError("Region fusion IoU must be in (0, 1]")
        os.environ.setdefault("YOLO_CONFIG_DIR", str(Path(ROOT) / "build/yolo-config"))
        from ultralytics import YOLO

        def load(task, weights):
            if not weights.is_file():
                raise ValueError(f"Missing {task} checkpoint: {weights}")
            model = YOLO(str(weights))
            if model.task != "detect" or model.names != dict(enumerate(TASKS[task])):
                raise ValueError(f"Unexpected class mapping for {task}: {model.names}")
            return model

        self.args = args
        self.models = {"regions": (load("regions", args.regions), args.region_size)}
        if args.lines:
            self.models["lines"] = (load("lines", args.lines), args.line_size)
        self.region_views = []
        seen = {args.regions.resolve()}
        for path, size in args.region_view:
            weights = Path(path).resolve()
            if weights in seen or int(size) <= 0:
                raise ValueError("Region views require distinct checkpoints and positive sizes")
            seen.add(weights)
            self.region_views.append((load("regions", weights), int(size)))

    def _view(self, model, image, size, conf):
        result = model.predict(image, imgsz=size, conf=conf, iou=self.args.iou,
                               device=self.args.device, verbose=False, agnostic_nms=False,
                               max_det=MAX_DETECTIONS)[0]
        if tuple(result.orig_shape) != image.size[::-1]:
            raise ValueError("Detector returned coordinates for a different page size")
        detections = []
        for x, y, right, bottom, score, cls in result.boxes.data.cpu().tolist():
            box = pixel_box((x, y, right, bottom), image.size)
            if box and math.isfinite(score):
                name = model.names[int(cls)]
                detections.append({"class_name": name, "class_id": CLASSES.index(name),
                                   "bbox_xyxy": box, "confidence": score})
        return detections

    def predict(self, image, *, for_ap=False):
        detections = []
        for task, (model, size) in self.models.items():
            conf = self.args.line_conf if task == "lines" else self.args.conf
            overrides = getattr(self.args, "field_conf", {}) if task == "regions" else {}
            extra = getattr(self, "region_views", []) if task == "regions" else []
            if isinstance(size, list) or extra:
                # Threshold after fusion, otherwise evaluation and inference see different votes.
                scales = size if isinstance(size, list) else [size]
                views = [self._view(model, image, scale, AP_FLOOR) for scale in scales]
                views.extend(self._view(m, image, scale, AP_FLOOR) for m, scale in extra)
                fusion = getattr(self.args, "region_fusion_iou", None) if task == "regions" else None
                boxes = fuse_scales(views, fusion or self.args.iou)
            else:
                boxes = self._view(model, image, size, AP_FLOOR if for_ap or overrides else conf)
            if not for_ap:
                boxes = [d for d in boxes if d["confidence"] >= overrides.get(d["class_name"], conf)]
            if task == "lines" and self.args.line_height_scale != 1:
                for detection in boxes:
                    x, y, right, bottom = detection["bbox_xyxy"]
                    height = bottom - y
                    pad = min((height - 1) // 2, round(height * (1 - self.args.line_height_scale) / 2))
                    detection["bbox_xyxy"] = [x, y + pad, right, bottom - pad]
            detections.extend(boxes)
        return detections


def ordered_lines(detections):
    """Group lines by the tightest containing region; read blocks and rows in Urdu order."""
    regions = [d for d in detections if d["class_name"] != "text_line"]
    blocks = {}
    for line in detections:
        if line["class_name"] != "text_line":
            continue
        box = line["bbox_xyxy"]
        overlaps = [(intersection(box, r["bbox_xyxy"]) / area(box), r) for r in regions]
        matches = [r for fraction, r in sorted(overlaps, key=lambda pair: (
            -pair[0], area(pair[1]["bbox_xyxy"]))) if fraction >= 0.5]
        line["region_ids"] = [r["detection_id"] for r in matches]
        region = matches[0] if matches else None
        line["region_id"] = region["detection_id"] if region else None
        line["region_type"] = region["class_name"] if region else None
        # Only group multi-line regions. Unassigned lines must not form a page-sized block.
        key = region["detection_id"] if region else line["detection_id"]
        blocks.setdefault(key, []).append(line)

    def rows(items):
        # At least half of the shorter item's height must align with the row anchor.
        pending = sorted(items, key=lambda item: item[0][1])
        while pending:
            _, top, _, bottom = pending[0][0]
            row, rest = [], []
            for item in pending:
                _, y, _, end = item[0]
                overlap = min(end, bottom) - max(y, top)
                (row if overlap >= min(end-y, bottom-top) / 2 else rest).append(item)
            yield sorted(row, key=lambda item: -item[0][2])
            pending = rest

    groups = []
    for lines in blocks.values():
        coords = list(zip(*(line["bbox_xyxy"] for line in lines)))
        bounds = [min(coords[0]), min(coords[1]), max(coords[2]), max(coords[3])]
        groups.append((bounds, lines))
    row_id = 0
    for peers in rows(groups):
        for _, lines in peers:
            for row in rows([(line["bbox_xyxy"], line) for line in lines]):
                for _, line in row:
                    yield row_id, line
                row_id += 1


def page_record(path, image, detections, output):
    match = re.fullmatch(r"(.+)_p(\d+)", path.stem)
    doc, number = (match[1], int(match[2])) if match else (path.stem, 1)
    identity = {"document_id": doc, "page_number": number, "page_id": path.stem}
    for i, detection in enumerate(detections, 1):
        detection["detection_id"] = f"DET_{i:03d}"
    lines = []
    for i, (row, line) in enumerate(ordered_lines(detections), 1):
        line_id = f"LINE_{i:03d}"
        crop = output / "crops" / f"{path.stem}_{line_id}.png"
        crop.parent.mkdir(parents=True, exist_ok=True)
        image.crop(line["bbox_xyxy"]).save(crop)
        lines.append({**identity, **line, "line_id": line_id, "row": row,
                      "crop_path": crop.as_posix(), "ocr_text": None})
    return {**identity, "image": path.as_posix(), "image_sha256": digest(path),
            "image_width": image.width, "image_height": image.height,
            "detections": detections, "lines": lines}


def main():
    parser = argparse.ArgumentParser(description=__doc__, fromfile_prefix_chars="@")
    detector_args(parser)
    parser.add_argument("images", type=Path, nargs="+")
    parser.add_argument("--out", type=Path, default=Path("results/layout"))
    args = parser.parse_args()
    if len({p.stem.casefold() for p in args.images}) != len(args.images):
        parser.error("Duplicate page IDs: use unique image stems within a batch")
    from visualize_layout_predictions import overlay
    try:
        detectors = Detectors(args)
        settings = detector_settings(args)
        for path in args.images:
            image = open_page(path)
            record = page_record(path, image, detectors.predict(image), args.out)
            record["settings"] = settings
            target = args.out / "predictions" / f"{path.stem}.json"
            write_json(target, record)
            overlay(image, record["detections"], args.out / "overlays" / f"{path.stem}.jpg")
            print(f"{target}: {len(record['detections'])} detections, {len(record['lines'])} lines")
    except (OSError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
