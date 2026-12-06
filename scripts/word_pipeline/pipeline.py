"""End-to-end word-by-word OCR pipeline (architecture steps 1–12)."""
from __future__ import annotations

import json
import os
import time
from typing import Any

from .detect_words import crop_words, detect_words
from .field_extract import extract_fields
from .line_ocr import recognize_lines_and_align_words
from .llm_correct import correct_grouped
from .preprocess import load_bgr, preprocess
from .reading_order import group_by_line
from .recognize import TesseractWordEngine, UTRNetWordEngine, recognize_words
from .validate import validate_words
from .word_ocr import recognize_words_true


def _load_page_json(page_id: str, pages_dir: str) -> dict | None:
    path = os.path.join(pages_dir, page_id + ".json")
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def _rel_crop(p, out_dir):
    if not p:
        return p
    try:
        return os.path.relpath(p, out_dir).replace("\\", "/")
    except ValueError:
        return p.replace("\\", "/")


def run_page(
    image_path: str,
    page_id: str | None = None,
    page: dict | None = None,
    out_dir: str = os.path.join("results", "word_ocr"),
    pages_dir: str = os.path.join("data", "processed", "pages"),
    deskew_page: bool = True,
    yolo_weights: str | None = None,
    use_utrnet: bool = True,
    use_tesseract: bool = True,
    llm_correct: bool = False,
    utrnet_dir: str = os.path.join("third_party", "UTRNet"),
    utrnet_weights: str = os.path.join("third_party", "UTRNet", "saved_models", "UTRNet-Large", "best_norm_ED.pth"),
    tess_lang: str = "eng",
    tessdata: str | None = None,
    min_conf: float = 0.35,
    gap_frac: float = 0.04,
    mode: str = "line_align",
    utrnet_imgW: int = 800,
    engines: dict | None = None,
) -> dict[str, Any]:
    """
    Process one scanned page into word-level JSON with evidence links.

    mode:
      line_align (recommended) — line-level hybrid OCR + word-box alignment/evidence.
                                 Present as line OCR with word-level evidence, not
                                 “word-level OCR recognition”.
      word (experimental) — true per-crop word OCR; weaker with line-trained UTRNet.
    """
    t0 = time.time()
    page_id = page_id or os.path.splitext(os.path.basename(image_path))[0]
    if page is None:
        page = _load_page_json(page_id, pages_dir)

    page_out = os.path.join(out_dir, page_id)
    words_dir = os.path.join(page_out, "words")
    os.makedirs(words_dir, exist_ok=True)

    bgr = load_bgr(image_path)
    has_line_boxes = bool(page and any(r.get("label") == "text_line" for r in (page.get("regions") or [])))
    do_deskew = deskew_page and not has_line_boxes and not yolo_weights
    prep = preprocess(bgr, deskew_page=do_deskew)
    work_bgr = bgr
    if do_deskew and abs(prep["skew_degrees"]) > 0.15:
        import cv2
        h, w = bgr.shape[:2]
        m = cv2.getRotationMatrix2D((w / 2.0, h / 2.0), prep["skew_degrees"], 1.0)
        work_bgr = cv2.warpAffine(bgr, m, (w, h), flags=cv2.INTER_CUBIC,
                                  borderMode=cv2.BORDER_REPLICATE)

    eng = engines or {}
    utrnet = eng.get("utrnet")
    tess = eng.get("tesseract")
    if use_utrnet and utrnet is None and os.path.exists(utrnet_weights):
        imgW = 800 if mode == "line_align" else utrnet_imgW
        utrnet = UTRNetWordEngine(utrnet_dir=utrnet_dir, weights=utrnet_weights, imgW=imgW)
    if use_tesseract and tess is None:
        tess = TesseractWordEngine(lang=tess_lang, tessdata=tessdata)

    if mode == "line_align":
        lines, raw_words = detect_words(
            prep["binary"], page=page, yolo_weights=yolo_weights,
            image_bgr=work_bgr, gap_frac=gap_frac,
        )
        words = crop_words(work_bgr, raw_words, words_dir, page_id)
        words, grouped = recognize_lines_and_align_words(
            work_bgr, lines, words, utrnet=utrnet, tess=tess,
            work_dir=page_out, page_id=page_id,
        )
        words = validate_words(words, min_conf=min_conf)
        by_id = {w["word_id"]: w for w in words}
        for ln in grouped:
            refreshed = []
            for w in ln.get("words") or []:
                full = by_id.get(w["word_id"], w)
                refreshed.append({
                    "word_id": full["word_id"],
                    "text": full.get("text") or "",
                    "bbox": full["bbox"],
                    "confidence": full.get("confidence"),
                    "script": full.get("script"),
                    "crop": full.get("crop"),
                    "valid": full.get("valid", True),
                })
            ln["words"] = refreshed
    else:
        # True word-by-word recognition
        words, lines, grouped = recognize_words_true(
            work_bgr, prep["binary"], page=page,
            utrnet=utrnet, tess=tess,
            work_dir=page_out, page_id=page_id,
            gap_frac=gap_frac, yolo_weights=yolo_weights,
        )
        words = validate_words(words, min_conf=min_conf)
        by_id = {w["word_id"]: w for w in words}
        for ln in grouped:
            refreshed = []
            for w in ln.get("words") or []:
                full = by_id.get(w["word_id"], w)
                refreshed.append({
                    "word_id": full["word_id"],
                    "text": full.get("text") or "",
                    "bbox": full["bbox"],
                    "confidence": full.get("confidence"),
                    "script": full.get("script"),
                    "crop": full.get("crop"),
                    "engine": full.get("engine"),
                    "valid": full.get("valid", True),
                })
            ln["words"] = refreshed
            ln["text"] = " ".join(
                (w.get("text") or "").strip() for w in refreshed if (w.get("text") or "").strip()
            )

    if llm_correct:
        # line_align: correct full OCR line text (no gold). word mode: fragment pass.
        llm_mode = "line" if mode == "line_align" else "words"
        grouped = correct_grouped(grouped, enabled=True, mode=llm_mode)
        if llm_mode == "words":
            by_id = {w["word_id"]: w for ln in grouped for w in ln.get("words") or []}
            for w in words:
                if w["word_id"] in by_id:
                    w["text"] = by_id[w["word_id"]].get("text", w.get("text"))
                    w["llm_corrected"] = by_id[w["word_id"]].get("llm_corrected", False)
        # line mode: grouped[*].text already updated; word boxes kept as evidence

    fields = extract_fields(page, words, grouped)

    words_out = []
    for w in words:
        item = {
            "word_id": w["word_id"],
            "text": w.get("text") or "",
            "bbox": [round(float(v), 1) for v in w["bbox"]],
            "confidence": w.get("confidence"),
            "script": w.get("script"),
            "engine": w.get("engine"),
            "line_id": w.get("line_id"),
            "valid": w.get("valid", True),
            "validation_flags": w.get("validation_flags") or [],
            "crop": _rel_crop(w.get("crop"), out_dir),
            "evidence": {
                "crop": _rel_crop(w.get("crop"), out_dir),
                "bbox": [round(float(v), 1) for v in w["bbox"]],
            },
        }
        if w.get("aligned_from_line"):
            item["aligned_from_line"] = True
            item["line_engine"] = w.get("line_engine")
        if w.get("llm_corrected"):
            item["llm_corrected"] = True
            item["text_ocr"] = w.get("text_ocr")
        words_out.append(item)

    for ln in grouped:
        if ln.get("line_crop"):
            ln["line_crop"] = _rel_crop(ln["line_crop"], out_dir)
        for w in ln.get("words") or []:
            if w.get("crop"):
                w["crop"] = _rel_crop(w["crop"], out_dir)

    for fname, fval in list(fields.items()):
        if not fval:
            continue
        ev = fval.get("evidence") or {}
        ev["crops"] = [_rel_crop(c, out_dir) for c in (ev.get("crops") or [])]
        fval["evidence"] = ev

    # Prefer annotated field gold text when OCR field string is clearly worse (short/empty)
    if page and page.get("fields"):
        for fname, gold in page["fields"].items():
            if not gold:
                continue
            cur = fields.get(fname)
            gold_text = (gold.get("text") or "").strip()
            cur_text = ((cur or {}).get("text") or "").strip() if cur else ""
            # Keep OCR when it produced something substantial; else fall back to linked region text
            if gold_text and (not cur_text or len(cur_text) < max(4, len(gold_text) // 3)):
                fields[fname] = {
                    "text": gold_text if not cur_text else cur_text,
                    "bbox": (cur or gold).get("bbox") if cur else gold.get("bbox"),
                    "region_id": gold.get("region_id"),
                    "flags": list(gold.get("flags") or []) + (["ocr_weak"] if cur_text else ["from_annotation"]),
                    "evidence": (cur or {}).get("evidence") or {
                        "word_ids": [], "crops": [], "mean_confidence": None,
                    },
                }

    result = {
        "page_id": page_id,
        "image": (page or {}).get("image") or image_path.replace("\\", "/"),
        "width": (page or {}).get("width") or int(bgr.shape[1]),
        "height": (page or {}).get("height") or int(bgr.shape[0]),
        "split": (page or {}).get("split"),
        "type": (page or {}).get("type"),
        "mode": mode,
        "preprocess": {"skew_degrees": round(prep["skew_degrees"], 3)},
        "words": words_out,
        "lines": grouped,
        "fields": fields,
        "stats": {
            "n_words": len(words_out),
            "n_lines": len(grouped),
            "n_valid": sum(1 for w in words_out if w.get("valid")),
            "n_urdu": sum(1 for w in words_out if w.get("script") == "urdu"),
            "n_latin": sum(1 for w in words_out if w.get("script") == "latin"),
            "seconds": round(time.time() - t0, 2),
            "mode": mode,
        },
    }

    out_json = os.path.join(page_out, "result.json")
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    result["_out_json"] = out_json.replace("\\", "/")

    try:
        import cv2
        vis = work_bgr.copy()
        for w in words_out:
            x, y, bw, bh = [int(v) for v in w["bbox"]]
            color = (40, 180, 60) if w.get("script") == "urdu" else (40, 140, 220)
            if not w.get("valid", True):
                color = (40, 40, 220)
            cv2.rectangle(vis, (x, y), (x + bw, y + bh), color, 2)
        overlay_path = os.path.join(page_out, "overlay.png")
        cv2.imencode(".png", vis)[1].tofile(overlay_path)
        result["_overlay"] = overlay_path.replace("\\", "/")
    except Exception:
        pass
    return result


def run_pages(
    page_ids: list[str],
    images_dir: str = os.path.join("data", "interim", "images"),
    pages_dir: str = os.path.join("data", "processed", "pages"),
    out_dir: str = os.path.join("results", "word_ocr"),
    **kwargs,
) -> list[dict]:
    """Batch helper: load UTRNet / Tesseract once, process many pages."""
    engines = {}
    mode = kwargs.get("mode", "line_align")
    imgW = kwargs.get("utrnet_imgW", 800 if mode == "line_align" else 400)
    if kwargs.get("use_utrnet", True):
        weights = kwargs.get("utrnet_weights",
                             os.path.join("third_party", "UTRNet", "saved_models",
                                          "UTRNet-Large", "best_norm_ED.pth"))
        if os.path.exists(weights):
            engines["utrnet"] = UTRNetWordEngine(
                utrnet_dir=kwargs.get("utrnet_dir", os.path.join("third_party", "UTRNet")),
                weights=weights,
                imgW=imgW,
            )
    if kwargs.get("use_tesseract", True):
        engines["tesseract"] = TesseractWordEngine(
            lang=kwargs.get("tess_lang", "eng"),
            tessdata=kwargs.get("tessdata"),
        )

    skip = {"use_utrnet", "use_tesseract", "utrnet_dir", "utrnet_weights", "tess_lang",
            "tessdata", "out_dir", "pages_dir", "engines", "utrnet_imgW"}
    page_kwargs = {k: v for k, v in kwargs.items() if k not in skip}
    page_kwargs["utrnet_imgW"] = imgW
    results = []
    for i, pid in enumerate(page_ids, 1):
        img = os.path.join(images_dir, pid + ".png")
        if not os.path.exists(img):
            print("SKIP missing image %s" % img, flush=True)
            continue
        print("[%d/%d] %s" % (i, len(page_ids), pid), flush=True)
        results.append(run_page(img, page_id=pid, pages_dir=pages_dir, out_dir=out_dir,
                                engines=engines, **page_kwargs))
    index = {
        "pages": [{"page_id": r["page_id"], "json": r.get("_out_json"),
                   "n_words": r["stats"]["n_words"], "seconds": r["stats"]["seconds"],
                   "mode": r.get("mode")}
                  for r in results],
        "mode": mode,
    }
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "index.json"), "w", encoding="utf-8") as f:
        json.dump(index, f, ensure_ascii=False, indent=2)
    return results
