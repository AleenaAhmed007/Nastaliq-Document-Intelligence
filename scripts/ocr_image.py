#!/usr/bin/env python3
"""
ocr_image.py: OCR ONE new page image end to end (line detection -> UTRNet-Large -> text).

    .venv-utrnet\\Scripts\\python scripts/ocr_image.py path\\to\\page.jpg
    .venv-utrnet\\Scripts\\python scripts/ocr_image.py page.jpg --out-dir results/single --imgW 800
    python scripts/ocr_image.py page.jpg --layout results/layout/predictions/page.json

Output (in --out-dir, default results/single/<image name>/):
    <name>.txt          recognised text, one line per detected text line (top to bottom)
    <name>_lines.tsv    crop, bbox, pred
    <name>_boxes.png    the page with the detected line boxes, to check the segmentation
    lines/*.png         the line crops

By default line detection is a simple horizontal projection profile, NOT the annotated text_line boxes the
project's evaluation used. It works for straight, clean printed pages; skewed photos, tables,
stamps and touching lines will be split or merged wrongly. Check <name>_boxes.png.
With --layout, use only the predicted text_line boxes and write <name>_evidence.json.
Uses UTRNet-Large at width 800 + the digit-order post-processing + the serial-dash rule (a leading "5-" becomes "5۔").
By default it loads the fine-tuned checkpoint models/utrnet_ft_run1/best.pt if that file exists, else the pretrained
weights; pass --weights to choose. The Tesseract routing (digit-only and English-only lines) is not included here.
UTRNet code and weights: CC BY-NC-SA 4.0, non-commercial research use only.
"""
import argparse
import hashlib
import json
import os
import sys

import cv2
import numpy as np
import torch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ocr_utrnet import build_model, ctc_greedy, load_charset, preprocess  # noqa: E402
from postprocess_ocr import fix_ltr_line                                   # noqa: E402
from serial_dash_rule import PAT as SERIAL_PAT                             # noqa: E402


def remove_rules(bw):
    """Delete table rules and page borders (long thin horizontal / vertical strokes) so cells and rows can be separated."""
    H, W = bw.shape
    hor = cv2.morphologyEx(bw, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_RECT, (max(40, W // 25), 1)))
    ver = cv2.morphologyEx(bw, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_RECT, (1, max(40, H // 30))))
    rules = cv2.dilate(cv2.bitwise_or(hor, ver), np.ones((3, 3), np.uint8))
    return cv2.bitwise_and(bw, cv2.bitwise_not(rules))


def _bands(profile, thr, gap):
    """Runs of rows whose ink density is above thr; runs closer than gap are merged (dots and diacritics)."""
    runs, start = [], None
    for y, v in enumerate(profile > thr):
        if v and start is None:
            start = y
        elif not v and start is not None:
            runs.append([start, y]); start = None
    if start is not None:
        runs.append([start, len(profile)])
    merged = []
    for r in runs:
        if merged and r[0] - merged[-1][1] < gap:
            merged[-1][1] = r[1]
        else:
            merged.append(r)
    return merged


def _split_tall(prof, y0, y1, med):
    """Split a band that is much taller than a normal line at its deepest ink valleys (merged lines)."""
    if y1 - y0 < 1.9 * med:
        return [(y0, y1)]
    lo, hi = int(y0 + 0.55 * med), int(y1 - 0.55 * med)
    if hi <= lo:
        return [(y0, y1)]
    seg = prof[lo:hi]
    cut = lo + int(np.argmin(seg))
    if prof[cut] > 0.55 * float(np.mean(prof[y0:y1])):                # no real valley: keep as one line
        return [(y0, y1)]
    return _split_tall(prof, y0, cut, med) + _split_tall(prof, cut, y1, med)


def detect_lines(gray, min_h=14, pad=4):
    """Return [(x, y, w, h, row)] boxes. row = index of the text row; cells of one table row share a row index.
    Steps: threshold, remove table rules, horizontal projection into bands, split bands that are much taller than a normal
    line at ink valleys, split each row at wide blank gaps (table cells) into separate crops."""
    bw = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY_INV, 41, 15)
    bw = cv2.morphologyEx(bw, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))       # drop speckle
    bw = remove_rules(bw)
    H, W = bw.shape
    prof = bw.sum(axis=1).astype(np.float32) / 255.0
    k = max(3, H // 300) | 1
    prof = np.convolve(prof, np.ones(k) / k, mode="same")
    thr = max(2.0, 0.015 * W, 0.08 * float(np.percentile(prof[prof > 0], 90)) if (prof > 0).any() else 2.0)
    bands = [b for b in _bands(prof, thr, max(3, min_h // 3)) if b[1] - b[0] >= min_h]
    if not bands:
        return []
    heights = sorted(b[1] - b[0] for b in bands)
    med = float(heights[len(heights) // 2])                                    # typical line height on this page
    rows = []
    for y0, y1 in bands:
        rows += _split_tall(prof, y0, y1, med)
    boxes = []
    for ri, (y0, y1) in enumerate(rows):
        if y1 - y0 < min_h:
            continue
        colp = bw[y0:y1].sum(axis=0)
        cols = np.where(colp > 0)[0]
        if len(cols) == 0:
            continue
        gap_min = max(50, int(2.2 * med))                                       # wider than any word gap: a table cell border
        segs, start, last = [], cols[0], cols[0]
        for c in cols[1:]:
            if c - last > gap_min:
                segs.append((start, last)); start = c
            last = c
        segs.append((start, last))
        for c0, c1 in segs:
            x0, x1 = max(0, c0 - pad), min(W, c1 + 1 + pad)
            ya, yb = max(0, y0 - pad), min(H, y1 + pad)
            ink = int(bw[y0:y1, c0:c1 + 1].sum() // 255)
            if x1 - x0 >= 20 and ink >= 150:                                    # skip specks and empty cell corners
                boxes.append((int(x0), int(ya), int(x1 - x0), int(yb - ya), ri))
    # reading order: top to bottom, and right to left inside one row
    boxes.sort(key=lambda b: (b[4], -(b[0] + b[2])))
    return boxes


def apply_optional_llm(preds, enabled=False, model="gemini-flash-lite-latest", edit_cap=0.35, corrector=None):
    """Optional Stage 5: Gemini API post-OCR error correction. No-op when enabled=False."""
    if not enabled:
        return preds, None
    repo_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    if repo_root not in sys.path:
        sys.path.insert(0, repo_root)
    from llm_correction import GeminiOCRCorrector
    corr = corrector or GeminiOCRCorrector(model=model, edit_cap=edit_cap)
    results = corr.correct_page_lines(preds)
    return [r.guarded_pred for r in results], results


def layout_boxes(record, image_path, width, height):
    """Reject mismatched pages and invalid crops before feeding any pixels to OCR."""
    with open(image_path, "rb") as image:
        checksum = hashlib.file_digest(image, "sha256").hexdigest()
    page_id = os.path.splitext(os.path.basename(image_path))[0]
    if (record["image_sha256"] != checksum or record["page_id"] != page_id
            or (record["image_width"], record["image_height"]) != (width, height)):
        raise ValueError("Layout does not match the supplied page")
    detections = {d["detection_id"]: d for d in record["detections"]}
    boxes = []
    for line in record["lines"]:
        x, y, right, bottom = line["bbox_xyxy"]
        detection = detections[line["detection_id"]]
        if (line["class_name"] != "text_line" or detection["class_name"] != "text_line"
                or any(line[key] != record[key] for key in ("document_id", "page_number", "page_id"))
                or detection["bbox_xyxy"] != line["bbox_xyxy"]
                or not all(isinstance(v, int) for v in line["bbox_xyxy"])
                or not (0 <= x < right <= width and 0 <= y < bottom <= height)):
            raise ValueError("Invalid layout line; refusing to crop a semantic region")
        boxes.append((x, y, right-x, bottom-y, line["row"]))
    return boxes


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("image")
    ap.add_argument("--layout", help="Page JSON from predict_layout.py with text_line detections")
    ap.add_argument("--out-dir", default=None)
    ap.add_argument("--utrnet", default=os.path.join("third_party", "UTRNet"))
    FT = os.path.join("models", "utrnet_ft_run1", "best.pt")
    ap.add_argument("--weights", default=FT if os.path.exists(FT) else os.path.join(
        "third_party", "UTRNet", "saved_models", "UTRNet-Large", "best_norm_ED.pth"),
        help="state-dict file: the fine-tuned best.pt (default if present) or the pretrained best_norm_ED.pth")
    ap.add_argument("--no-serial-rule", action="store_true", help="do not turn a leading 'N-' into 'N۔'")
    ap.add_argument("--imgH", type=int, default=32)
    ap.add_argument("--imgW", type=int, default=800)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--min-h", type=int, default=14, help="ignore ink bands shorter than this many pixels")
    ap.add_argument("--llm", action="store_true", help="enable optional Gemini API OCR error correction")
    ap.add_argument("--llm-model", default="gemini-flash-lite-latest", help="Gemini model name when --llm is enabled")
    ap.add_argument("--llm-edit-cap", type=float, default=0.35, help="max normalised char edit ratio for --llm")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")                        # Urdu on a Windows console

    name = os.path.splitext(os.path.basename(args.image))[0]
    out = args.out_dir or os.path.join("results", "single", name)
    os.makedirs(os.path.join(out, "lines"), exist_ok=True)

    data = np.fromfile(args.image, dtype=np.uint8)                  # handles non-ASCII Windows paths
    img = cv2.imdecode(data, cv2.IMREAD_COLOR)
    if img is None:
        sys.exit("cannot read image: %s" % args.image)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    layout = None
    if args.layout:
        try:
            with open(args.layout, encoding="utf-8") as f:
                layout = json.load(f)
            boxes = layout_boxes(layout, args.image, img.shape[1], img.shape[0])
        except (OSError, ValueError, KeyError, TypeError) as exc:
            ap.error(f"Cannot use layout: {exc}")
    else:
        boxes = detect_lines(gray, args.min_h)
    if not boxes:
        sys.exit("no text lines found")
    print("%d lines detected; weights: %s" % (len(boxes), args.weights), flush=True)

    vis = img.copy()
    crops = []
    for i, (x, y, w, h, row) in enumerate(boxes, 1):
        p = os.path.join(out, "lines", "L%02d.png" % i)
        cv2.imencode(".png", gray[y:y + h, x:x + w])[1].tofile(p)
        crops.append(p)
        cv2.rectangle(vis, (x, y), (x + w, y + h), (0, 0, 255), 2)
        cv2.putText(vis, str(i), (max(0, x - 30), y + 15), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 0, 0), 2)
    cv2.imencode(".png", vis)[1].tofile(os.path.join(out, name + "_boxes.png"))

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    charset = load_charset(args.utrnet)
    model = build_model(args.utrnet, args.weights, len(charset), device, args.imgH, args.imgW)
    preds = []
    with torch.no_grad():
        for p in crops:
            np.random.seed(args.seed)                               # one line per batch: deterministic
            torch.manual_seed(args.seed)
            x = preprocess(p, args.imgH, args.imgW)[None, None]
            idx = model(torch.from_numpy(x).to(device)).argmax(2)[0].cpu().tolist()
            line = fix_ltr_line(ctc_greedy(idx, charset))
            preds.append(line if args.no_serial_rule else SERIAL_PAT.sub(lambda m: m.group(1) + "۔", line))
            print("  line %d/%d: %s" % (len(preds), len(crops), preds[-1]), flush=True)

    raw_preds = list(preds)
    final_preds, llm_results = apply_optional_llm(
        raw_preds, enabled=args.llm, model=args.llm_model, edit_cap=args.llm_edit_cap,
    )
    if layout is not None:
        for line, crop, raw, text in zip(layout["lines"], crops, raw_preds, final_preds):
            line.update(crop_path=crop, raw_ocr=raw, ocr_text=text)
        with open(os.path.join(out, name + "_evidence.json"), "w", encoding="utf-8") as f:
            json.dump(layout, f, indent=2, ensure_ascii=False)

    def _join_rows(line_texts):
        rows_txt, last = [], None
        for b, p_ in zip(boxes, line_texts):
            if b[4] == last:
                rows_txt[-1].append(p_)
            else:
                rows_txt.append([p_]); last = b[4]
        return "\n".join("  |  ".join(r) for r in rows_txt) + "\n"

    with open(os.path.join(out, name + ".txt"), "w", encoding="utf-8") as f:
        f.write(_join_rows(final_preds))        # table cells of one row joined with |, right to left
    if llm_results is not None:
        with open(os.path.join(out, name + "_ocr_raw.txt"), "w", encoding="utf-8") as f:
            f.write(_join_rows(raw_preds))
        with open(os.path.join(out, name + "_lines.tsv"), "w", encoding="utf-8", newline="") as f:
            f.write("crop\tbbox\tpred\traw_ocr\tchanged\tguard_status\trejected_reason\tneeds_human_review\n")
            for p, b, res in zip(crops, boxes, llm_results):
                f.write("\t".join([
                    p,
                    ",".join(map(str, b[:4])),
                    res.guarded_pred.replace("\t", " "),
                    res.raw_ocr.replace("\t", " "),
                    "1" if res.changed_guarded else "0",
                    res.guard_status,
                    res.rejected_reason.replace("\t", " "),
                    "1" if res.needs_human_review else "0",
                ]) + "\n")
    else:
        with open(os.path.join(out, name + "_lines.tsv"), "w", encoding="utf-8", newline="") as f:
            f.write("crop\tbbox\tpred\n")
            for p, b, t in zip(crops, boxes, final_preds):
                f.write("%s\t%s\t%s\n" % (p, ",".join(map(str, b[:4])), t.replace("\t", " ")))
    print("\nwrote %s" % out)


if __name__ == "__main__":
    main()
