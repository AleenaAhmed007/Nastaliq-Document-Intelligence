"""Run layout, OCR, optional Gemini correction and field extraction on one page."""
from __future__ import annotations

import json
import shutil
import time
from pathlib import Path

from PIL import Image

from .fields import extract_fields, page_text
from .layout import LayoutEngine, add_heuristic_regions, file_digest, open_page
from .ocr import OCREngine
from .runtime import APP_RESULTS, ROOT, availability, ensure_imports

IMAGE_SUFFIXES = {".png", ".jpg", ".jpeg", ".webp", ".tif", ".tiff", ".bmp"}


def render_upload(source: Path, dest: Path) -> Path:
    dest.parent.mkdir(parents=True, exist_ok=True)
    suffix = source.suffix.lower()
    if suffix == ".pdf":
        try:
            import pypdfium2 as pdfium
        except ImportError as exc:
            raise ValueError("PDF uploads need pypdfium2 installed") from exc
        pdf = pdfium.PdfDocument(str(source))
        if len(pdf) < 1:
            raise ValueError("PDF has no pages")
        page = pdf[0]
        bitmap = page.render(scale=2)
        image = bitmap.to_pil().convert("RGB")
        image.save(dest)
        return dest
    if suffix not in IMAGE_SUFFIXES:
        raise ValueError("Upload a PNG, JPEG, WEBP, TIFF, BMP or PDF page")
    image = open_page(source)
    image.save(dest)
    return dest


class PipelineEngine:
    def __init__(self):
        ensure_imports()
        self.layout = LayoutEngine()
        self.ocr = OCREngine()
        self._llm = None

    def status(self) -> dict:
        info = availability()
        info["layout"] = self.layout.mode
        info["ocr_loaded"] = self.ocr.model is not None or bool(self.ocr.tess)
        return info

    def _corrector(self):
        if self._llm is None:
            from llm_correction import GeminiOCRCorrector
            self._llm = GeminiOCRCorrector()
        return self._llm

    def analyze(
        self,
        image_path: Path,
        output_dir: Path,
        *,
        use_llm: bool = False,
        progress=None,
    ) -> dict:
        started = time.time()
        output_dir.mkdir(parents=True, exist_ok=True)
        page_path = output_dir / "page.png"
        if image_path.resolve() != page_path.resolve():
            render_upload(image_path, page_path)
        image = open_page(page_path)
        source_stem = image_path.stem

        def note(stage, message, current=None, total=None):
            if progress:
                progress({"stage": stage, "message": message, "current": current, "total": total})

        note("layout", "Detecting regions and text lines")
        record = self.layout.detect(page_path, image, output_dir)
        if source_stem not in {"page", "upload"}:
            record["page_id"] = source_stem
            record["document_id"] = source_stem.rsplit("_p", 1)[0]
        if not record["lines"]:
            raise ValueError("No text lines found on this page")

        note("ocr", f"Reading {len(record['lines'])} lines", 0, len(record["lines"]))

        def ocr_progress(current, total, text):
            note("ocr", f"OCR line {current}/{total}", current, total)

        record["lines"] = self.ocr.recognize_page(record["lines"], progress=ocr_progress)

        llm_summary = {"enabled": False, "changed": 0, "review": 0}
        if use_llm:
            note("llm", "Applying guarded Gemini OCR correction")
            record["lines"], llm_summary = self._apply_llm(record["lines"])

        if record.get("layout_mode") == "fallback":
            record = add_heuristic_regions(record)

        note("fields", "Extracting date, department, subject and reference number")
        fields = extract_fields(record)
        overlay_path = output_dir / "overlay.jpg"
        self._write_overlay(image, record["detections"], overlay_path)

        result = {
            "page_id": record["page_id"],
            "image_width": record["image_width"],
            "image_height": record["image_height"],
            "image_sha256": file_digest(page_path),
            "layout_mode": record.get("layout_mode"),
            "engines": self.status(),
            "fields": fields,
            "full_text": page_text(record["lines"]),
            "detections": record["detections"],
            "lines": [
                {
                    "line_id": line.get("line_id"),
                    "row": line.get("row"),
                    "bbox_xyxy": line.get("bbox_xyxy"),
                    "region_type": line.get("region_type"),
                    "ocr_text": line.get("ocr_text"),
                    "raw_ocr": line.get("raw_ocr"),
                    "ocr_source": line.get("ocr_source"),
                    "ocr_why": line.get("ocr_why"),
                    "tesseract_text": line.get("tesseract_text"),
                    "llm": line.get("llm"),
                }
                for line in record["lines"]
            ],
            "llm": llm_summary,
            "elapsed_s": round(time.time() - started, 2),
            "artifacts": {
                "page": "page.png",
                "overlay": "overlay.jpg",
            },
        }
        (output_dir / "result.json").write_text(
            json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        note("done", "Pipeline finished")
        return result

    def _apply_llm(self, lines: list[dict]) -> tuple[list[dict], dict]:
        texts = [line.get("ocr_text") or "" for line in lines]
        try:
            results = self._corrector().correct_page_lines(texts)
        except Exception as exc:
            for line in lines:
                line["llm"] = {"guard_status": "api_failed", "error": str(exc)[:160]}
            return lines, {"enabled": True, "changed": 0, "review": len(lines), "error": str(exc)[:160]}
        changed = review = 0
        for line, item in zip(lines, results):
            line["raw_ocr"] = item.raw_ocr
            line["ocr_text"] = item.guarded_pred
            line["llm"] = {
                "guard_status": item.guard_status,
                "changed": item.changed_guarded,
                "needs_human_review": item.needs_human_review,
                "rejected_reason": item.rejected_reason,
            }
            changed += int(item.changed_guarded)
            review += int(item.needs_human_review)
        return lines, {"enabled": True, "changed": changed, "review": review}

    def _write_overlay(self, image: Image.Image, detections: list[dict], path: Path) -> None:
        ensure_imports()
        try:
            from visualize_layout_predictions import overlay
            overlay(image, detections, path)
        except Exception:
            image.thumbnail((1250, 1600))
            image.save(path, quality=90)


_ENGINE: PipelineEngine | None = None


def get_engine() -> PipelineEngine:
    global _ENGINE
    if _ENGINE is None:
        _ENGINE = PipelineEngine()
    return _ENGINE


def analyze_page(image_path: str | Path, output_dir: str | Path | None = None, use_llm: bool = False) -> dict:
    path = Path(image_path)
    out = Path(output_dir) if output_dir else APP_RESULTS / path.stem
    if out.exists():
        shutil.rmtree(out)
    return get_engine().analyze(path, out, use_llm=use_llm)
