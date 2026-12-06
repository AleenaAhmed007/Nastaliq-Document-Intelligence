"""Word / line detection: annotated lines + projection-gap word splits, optional YOLO."""
from __future__ import annotations

import os
from typing import Any

import cv2
import numpy as np


def _xywh_to_xyxy(bbox):
    x, y, w, h = bbox
    return [float(x), float(y), float(x + w), float(y + h)]


def _clamp_box(x0, y0, x1, y1, W, H, pad=1):
    return [max(0, int(x0) - pad), max(0, int(y0) - pad),
            min(W, int(x1) + pad), min(H, int(y1) + pad)]


def lines_from_page_json(page: dict) -> list[dict]:
    """Use annotated text_line (and field) boxes as line detectors when available."""
    lines = []
    for r in page.get("regions") or []:
        if r.get("label") != "text_line" or not r.get("bbox"):
            continue
        x, y, w, h = r["bbox"]
        if w < 4 or h < 4:
            continue
        lines.append({
            "line_id": r.get("id") or "line_%d" % len(lines),
            "bbox": [float(x), float(y), float(w), float(h)],
            "gold_text": r.get("text") or "",
            "source": "annotation",
        })
    lines.sort(key=lambda L: (L["bbox"][1], -L["bbox"][0]))
    return lines


def detect_lines_projection(binary: np.ndarray, min_h: int = 12) -> list[dict]:
    """Fallback line finder when page annotations are missing."""
    H, W = binary.shape[:2]
    row = (binary > 0).sum(axis=1)
    thr = max(3, int(0.02 * W))
    lines, in_run, y0 = [], False, 0
    for y, v in enumerate(row):
        if v >= thr and not in_run:
            in_run, y0 = True, y
        elif v < thr and in_run:
            in_run = False
            if y - y0 >= min_h:
                band = binary[y0:y, :]
                cols = (band > 0).sum(axis=0)
                xs = np.where(cols > 0)[0]
                if len(xs) == 0:
                    continue
                x0, x1 = int(xs[0]), int(xs[-1]) + 1
                lines.append({
                    "line_id": "proj_%02d" % len(lines),
                    "bbox": [float(x0), float(y0), float(x1 - x0), float(y - y0)],
                    "gold_text": "",
                    "source": "projection",
                })
    return lines


def _projection_cut_points(col: np.ndarray, line_h: int, gap_frac: float) -> list[int]:
    """
    Find x positions to cut a line into words.

    Uses both true zero-ink gaps and deep valleys in the smoothed projection
    (dense Nastaliq often has almost no empty columns between words).
    """
    n = len(col)
    if n < 8:
        return []
    k = max(3, (line_h // 10) | 1)
    smooth = cv2.GaussianBlur(col.reshape(1, -1).astype(np.float32), (k, 1), 0).ravel()
    mx = float(smooth.max()) if smooth.max() > 0 else 1.0
    # Zero / near-zero gaps (classic whitespace)
    near0 = smooth <= max(1.0, 0.06 * mx)
    cuts = []
    i = 0
    min_gap = max(2, int(round(gap_frac * line_h)))
    while i < n:
        if not near0[i]:
            i += 1
            continue
        j = i
        while j < n and near0[j]:
            j += 1
        if j - i >= min_gap:
            cuts.append((i + j) // 2)
        i = j

    # Valley cuts: local minima much lower than neighbouring peaks
    # Typical Urdu word width ≈ 0.9–2.2 × line height; ignore tighter valleys.
    min_word = max(10, int(0.55 * line_h))
    valley_thr = 0.28 * mx
    for x in range(2, n - 2):
        v = smooth[x]
        if v > valley_thr:
            continue
        if not (smooth[x] <= smooth[x - 1] and smooth[x] <= smooth[x + 1]):
            continue
        # require a real peak on both sides within a word-sized window
        left = smooth[max(0, x - min_word):x]
        right = smooth[x + 1:min(n, x + min_word + 1)]
        if len(left) == 0 or len(right) == 0:
            continue
        if float(left.max()) < 0.45 * mx or float(right.max()) < 0.45 * mx:
            continue
        if float(left.max()) - v < 0.18 * mx or float(right.max()) - v < 0.18 * mx:
            continue
        cuts.append(x)

    # Deduplicate cuts that are too close
    cuts = sorted(set(cuts))
    pruned = []
    for c in cuts:
        if not pruned or c - pruned[-1] >= min_word:
            pruned.append(c)
    return pruned


def split_words_in_line(binary: np.ndarray, line_bbox_xywh, gap_frac: float = 0.04,
                        min_word_w: int = 8) -> list[list[float]]:
    """
    Split a line crop into word boxes via ink-projection gaps + valleys.

    Returns page-absolute xywh boxes, ordered left→right inside the line.
    """
    x, y, w, h = line_bbox_xywh
    x0, y0, x1, y1 = int(x), int(y), int(x + w), int(y + h)
    H, W = binary.shape[:2]
    x0, y0 = max(0, x0), max(0, y0)
    x1, y1 = min(W, x1), min(H, y1)
    lh = max(1, y1 - y0)
    if x1 - x0 < 4 or lh < 4:
        return [[float(x0), float(y0), float(max(1, x1 - x0)), float(max(1, y1 - y0))]]

    crop = binary[y0:y1, x0:x1]
    col = (crop > 0).sum(axis=0).astype(np.float32)
    if col.max() <= 0:
        return [[float(x0), float(y0), float(x1 - x0), float(y1 - y0)]]

    # Ink span (trim left/right padding)
    xs = np.where(col > max(1.0, 0.05 * col.max()))[0]
    if len(xs) == 0:
        return [[float(x0), float(y0), float(x1 - x0), float(y1 - y0)]]
    left, right = int(xs[0]), int(xs[-1]) + 1
    cuts = _projection_cut_points(col[left:right], lh, gap_frac)
    cuts = [left + c for c in cuts]
    bounds = [left] + cuts + [right]

    words = []
    for a, b in zip(bounds[:-1], bounds[1:]):
        if b - a < min_word_w:
            continue
        band = crop[:, a:b]
        rows = (band > 0).sum(axis=1)
        ys = np.where(rows > 0)[0]
        if len(ys) == 0:
            continue
        wy0, wy1 = y0 + int(ys[0]), y0 + int(ys[-1]) + 1
        words.append([float(x0 + a), float(wy0), float(b - a), float(max(1, wy1 - wy0))])
    return words or [[float(x0), float(y0), float(x1 - x0), float(y1 - y0)]]


def detect_words_yolo(image_bgr: np.ndarray, weights: str, conf: float = 0.25) -> list[dict]:
    """Optional YOLO word/line detector when weights are available."""
    try:
        from ultralytics import YOLO
    except ImportError as e:
        raise RuntimeError("ultralytics is required for --yolo-weights") from e
    model = YOLO(weights)
    res = model.predict(source=image_bgr, conf=conf, verbose=False)[0]
    names = res.names or {}
    words = []
    for i, box in enumerate(res.boxes):
        xyxy = box.xyxy[0].tolist()
        cls = int(box.cls[0].item()) if box.cls is not None else -1
        label = names.get(cls, str(cls))
        x0, y0, x1, y1 = xyxy
        words.append({
            "word_id": "yolo_%04d" % i,
            "bbox": [x0, y0, x1 - x0, y1 - y0],
            "line_id": None,
            "score": float(box.conf[0].item()) if box.conf is not None else 0.0,
            "label": label,
            "source": "yolo",
        })
    return words


def split_n_words_in_line(binary: np.ndarray, line_bbox_xywh, n_words: int,
                          min_word_w: int = 8) -> list[list[float]]:
    """
    Cut a line into exactly n_words boxes using the deepest ink-projection valleys.

    Used for true word-by-word OCR when a draft token count is known (from a
    quick line pass). Falls back to unconstrained splitting when n_words < 2.
    """
    if n_words is None or n_words < 2:
        return split_words_in_line(binary, line_bbox_xywh)

    x, y, w, h = line_bbox_xywh
    x0, y0, x1, y1 = int(x), int(y), int(x + w), int(y + h)
    H, W = binary.shape[:2]
    x0, y0 = max(0, x0), max(0, y0)
    x1, y1 = min(W, x1), min(H, y1)
    lh = max(1, y1 - y0)
    if x1 - x0 < 4 or lh < 4:
        return [[float(x0), float(y0), float(max(1, x1 - x0)), float(max(1, y1 - y0))]]

    crop = binary[y0:y1, x0:x1]
    col = (crop > 0).sum(axis=0).astype(np.float32)
    if col.max() <= 0:
        return [[float(x0), float(y0), float(x1 - x0), float(y1 - y0)]]

    xs = np.where(col > max(1.0, 0.05 * col.max()))[0]
    if len(xs) == 0:
        return [[float(x0), float(y0), float(x1 - x0), float(y1 - y0)]]
    left, right = int(xs[0]), int(xs[-1]) + 1
    seg = col[left:right].astype(np.float32)
    if len(seg) < n_words * min_word_w:
        # too narrow for n boxes — equal splits
        edges = np.linspace(left, right, n_words + 1).astype(int)
    else:
        k = max(3, (lh // 10) | 1)
        smooth = cv2.GaussianBlur(seg.reshape(1, -1), (k, 1), 0).ravel()
        min_gap = max(min_word_w, int(0.45 * lh))
        # score candidate cut positions (prefer low ink)
        candidates = []
        for i in range(min_gap, len(smooth) - min_gap):
            if smooth[i] <= smooth[i - 1] and smooth[i] <= smooth[i + 1]:
                candidates.append((float(smooth[i]), i))
        candidates.sort()
        chosen = []
        for _, i in candidates:
            if len(chosen) >= n_words - 1:
                break
            abs_i = left + i
            if all(abs(abs_i - c) >= min_gap for c in chosen):
                chosen.append(abs_i)
        if len(chosen) < n_words - 1:
            # fill remaining with equal spacing
            edges = np.linspace(left, right, n_words + 1).astype(int)
        else:
            chosen = sorted(chosen)
            edges = [left] + chosen + [right]

    words = []
    for a, b in zip(edges[:-1], edges[1:]):
        a, b = int(a), int(b)
        la, lb = max(0, a - x0), min(crop.shape[1], b - x0)
        if lb - la < 1:
            continue
        band = crop[:, la:lb]
        rows = (band > 0).sum(axis=1)
        ys = np.where(rows > 0)[0]
        if len(ys) == 0:
            wy0, wy1 = y0, y1
        else:
            wy0, wy1 = y0 + int(ys[0]), y0 + int(ys[-1]) + 1
        words.append([float(a), float(wy0), float(max(1, b - a)), float(max(1, wy1 - wy0))])
    return words or [[float(x0), float(y0), float(x1 - x0), float(y1 - y0)]]


def detect_words(binary: np.ndarray, page: dict | None = None,
                 yolo_weights: str | None = None, image_bgr: np.ndarray | None = None,
                 gap_frac: float = 0.35,
                 target_counts: dict | None = None) -> tuple[list[dict], list[dict]]:
    """
    Detect lines then words.

    Prefer annotated text_line boxes; otherwise projection lines.
    If yolo_weights is set, YOLO word boxes are returned directly (lines empty).
    target_counts: optional {line_id: n_words} for guided N-way splits.
    """
    if yolo_weights:
        if image_bgr is None:
            raise ValueError("image_bgr required with yolo_weights")
        words = detect_words_yolo(image_bgr, yolo_weights)
        return [], words

    lines = lines_from_page_json(page) if page else []
    if not lines:
        lines = detect_lines_projection(binary)

    words: list[dict] = []
    for li, line in enumerate(lines):
        n = None
        if target_counts and line["line_id"] in target_counts:
            n = int(target_counts[line["line_id"]])
        if n and n >= 2:
            boxes = split_n_words_in_line(binary, line["bbox"], n)
            src = "guided_n"
        else:
            boxes = split_words_in_line(binary, line["bbox"], gap_frac=gap_frac)
            src = "projection_in_line"
        # Nastaliq reading order inside a line is right-to-left
        boxes = sorted(boxes, key=lambda b: -(b[0] + b[2] / 2.0))
        for wi, bb in enumerate(boxes):
            words.append({
                "word_id": "%s_W%02d" % (line["line_id"], wi + 1),
                "bbox": bb,
                "line_id": line["line_id"],
                "line_index": li,
                "word_index": wi,
                "score": 1.0,
                "source": src,
            })
    return lines, words


def crop_words(image_bgr: np.ndarray, words: list[dict], out_dir: str,
               page_id: str, pad: int = 2) -> list[dict]:
    """Write each word crop and attach crop path + absolute xyxy on the word dict."""
    os.makedirs(out_dir, exist_ok=True)
    H, W = image_bgr.shape[:2]
    out = []
    for w in words:
        x, y, bw, bh = w["bbox"]
        x0, y0, x1, y1 = _clamp_box(x, y, x + bw, y + bh, W, H, pad=pad)
        crop = image_bgr[y0:y1, x0:x1]
        rel = os.path.join("words", "%s_%s.png" % (page_id, w["word_id"])).replace("\\", "/")
        abs_path = os.path.join(out_dir, os.path.basename(rel))
        # keep flat under out_dir/words/
        words_dir = out_dir
        os.makedirs(words_dir, exist_ok=True)
        abs_path = os.path.join(words_dir, "%s_%s.png" % (page_id, w["word_id"]))
        cv2.imencode(".png", crop)[1].tofile(abs_path)
        item = dict(w)
        item["crop"] = abs_path.replace("\\", "/")
        item["bbox_xyxy"] = [x0, y0, x1, y1]
        item["bbox"] = [float(x0), float(y0), float(x1 - x0), float(y1 - y0)]
        out.append(item)
    return out
