"""FastAPI backend that runs the document pipeline and serves the frontend."""
from __future__ import annotations

import json
import shutil
import threading
import uuid
from pathlib import Path

from contextlib import asynccontextmanager

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from pipeline.engine import get_engine, render_upload
from pipeline.runtime import APP_RESULTS, FRONTEND, PROCESSED_PAGES, ROOT, SAMPLE_DIR, SAMPLE_PAGES, availability

MAX_UPLOAD_BYTES = 20 * 1024 * 1024
ALLOWED_SUFFIXES = {".png", ".jpg", ".jpeg", ".webp", ".tif", ".tiff", ".bmp", ".pdf"}

_jobs: dict[str, dict] = {}
_lock = threading.Lock()
_worker = threading.Lock()


@asynccontextmanager
async def lifespan(_app: FastAPI):
    APP_RESULTS.mkdir(parents=True, exist_ok=True)
    threading.Thread(target=get_engine, daemon=True).start()
    yield


app = FastAPI(title="Nastaliq Document Intelligence", version="1.0", lifespan=lifespan)


def _job_dir(job_id: str) -> Path:
    return APP_RESULTS / job_id


def _public_job(job: dict) -> dict:
    payload = {
        "job_id": job["job_id"],
        "status": job["status"],
        "stage": job.get("stage"),
        "message": job.get("message"),
        "current": job.get("current"),
        "total": job.get("total"),
        "error": job.get("error"),
        "sample_id": job.get("sample_id"),
        "use_llm": job.get("use_llm"),
    }
    if job["status"] == "done":
        payload["result"] = job.get("result")
        payload["page_url"] = f"/api/jobs/{job['job_id']}/page"
        payload["overlay_url"] = f"/api/jobs/{job['job_id']}/overlay"
    return payload


def _set_job(job_id: str, **fields) -> None:
    with _lock:
        if job_id in _jobs:
            _jobs[job_id].update(fields)


def _run_job(job_id: str) -> None:
    job = _jobs[job_id]
    output = _job_dir(job_id)
    try:
        _set_job(job_id, status="running", stage="layout", message="Starting pipeline")

        def progress(info):
            _set_job(
                job_id,
                stage=info.get("stage"),
                message=info.get("message"),
                current=info.get("current"),
                total=info.get("total"),
            )

        with _worker:
            result = get_engine().analyze(
                Path(job["source_path"]),
                output,
                use_llm=job["use_llm"],
                progress=progress,
            )
        _set_job(job_id, status="done", stage="done", message="Pipeline finished", result=result)
    except Exception as exc:
        _set_job(job_id, status="error", stage="error", message="Pipeline failed", error=str(exc))


@app.get("/favicon.ico")
def favicon():
    icon = FRONTEND / "favicon.svg"
    if icon.is_file():
        return FileResponse(icon, media_type="image/svg+xml")
    raise HTTPException(404, "No favicon")


@app.get("/api/evaluation")
def evaluation() -> dict:
    fields = ROOT / "results" / "fields" / "val" / "metrics.json"
    capture = ROOT / "results" / "ocr" / "capture_compare.json"
    layout = ROOT / "reports" / "layout" / "fields" / "metrics" / "val.json"
    llm = ROOT / "results" / "ocr" / "final_ft_c1s_test_llm_gemini_v2_1_audit.summary.json"
    payload = {
        "ocr": {
            "system": "fine-tuned UTRNet + Tesseract routing + serial-dash",
            "test_cer": 0.082,
            "test_wer": 0.287,
            "test_unseen_cer": 0.123,
            "test_unseen_wer": 0.301,
            "reference": "human-verified line text",
        },
        "layout": None,
        "fields": None,
        "llm": None,
        "capture": None,
    }
    if layout.is_file():
        metrics = json.loads(layout.read_text(encoding="utf-8"))
        payload["layout"] = {
            "split": metrics.get("split"),
            "pages": metrics.get("pages"),
            "map50": metrics.get("overall", {}).get("map50"),
            "map50_95": metrics.get("overall", {}).get("map50_95"),
            "f1": metrics.get("overall", {}).get("f1"),
            "note": "Validation only; layout checkpoint is not frozen.",
        }
    if fields.is_file():
        metrics = json.loads(fields.read_text(encoding="utf-8"))
        payload["fields"] = {
            "split": metrics.get("split"),
            "pages": metrics.get("pages"),
            "engines": metrics.get("engines"),
            "exact_micro_f1": metrics.get("exact", {}).get("micro", {}).get("f1"),
            "relaxed_micro_f1": metrics.get("relaxed", {}).get("micro", {}).get("f1"),
            "exact": metrics.get("exact"),
            "relaxed": metrics.get("relaxed"),
            "note": "Validation against page annotations, not independently verified field text.",
        }
    if llm.is_file():
        summary = json.loads(llm.read_text(encoding="utf-8"))
        guarded = summary.get("candidates", {}).get("gemini_guarded", {})
        delta = guarded.get("delta") or []
        payload["llm"] = {
            "split": "test",
            "lines": summary.get("lines_scored"),
            "baseline_cer": 0.082,
            "guarded_cer": 0.078,
            "baseline_wer": 0.287,
            "guarded_wer": 0.258,
            "char_fixed": int(delta[2]) if len(delta) > 2 else None,
            "char_introduced": int(delta[3]) if len(delta) > 3 else None,
            "word_fixed": int(delta[6]) if len(delta) > 6 else None,
            "word_introduced": int(delta[7]) if len(delta) > 7 else None,
            "worsened_lines": guarded.get("worsened_lines_count"),
        }
    if capture.is_file():
        payload["capture"] = json.loads(capture.read_text(encoding="utf-8"))
    return payload


@app.get("/api/health")
def health() -> dict:
    try:
        engines = get_engine().status()
    except Exception:
        engines = availability()
    return {"ok": True, "engines": engines}


@app.get("/api/samples")
def samples() -> dict:
    items = []
    for page_id in SAMPLE_PAGES:
        image = SAMPLE_DIR / f"{page_id}.png"
        if not image.is_file():
            continue
        meta = {"page_id": page_id, "image_url": f"/api/samples/{page_id}/image"}
        record = PROCESSED_PAGES / f"{page_id}.json"
        if record.is_file():
            page = json.loads(record.read_text(encoding="utf-8"))
            meta.update({
                "split": page.get("split"),
                "type": page.get("type"),
                "source": page.get("source"),
            })
        items.append(meta)
    return {"samples": items}


@app.get("/api/samples/{page_id}/image")
def sample_image(page_id: str):
    if page_id not in SAMPLE_PAGES:
        raise HTTPException(404, "Unknown sample page")
    image = SAMPLE_DIR / f"{page_id}.png"
    if not image.is_file():
        raise HTTPException(404, "Sample image is missing")
    return FileResponse(image, media_type="image/png")


@app.post("/api/analyze")
async def analyze(
    file: UploadFile | None = File(None),
    sample_id: str | None = Form(None),
    use_llm: bool = Form(False),
):
    if not file and not sample_id:
        raise HTTPException(400, "Upload a page or choose a sample")
    if sample_id and sample_id not in SAMPLE_PAGES:
        raise HTTPException(400, "Unknown sample page")
    if use_llm and not availability().get("llm"):
        raise HTTPException(400, "Gemini correction needs GEMINI_API_KEY")

    job_id = uuid.uuid4().hex
    output = _job_dir(job_id)
    output.mkdir(parents=True, exist_ok=True)

    if sample_id:
        source = SAMPLE_DIR / f"{sample_id}.png"
        if not source.is_file():
            shutil.rmtree(output, ignore_errors=True)
            raise HTTPException(404, "Sample image is missing")
        named = output / f"{sample_id}.png"
        shutil.copyfile(source, named)
    else:
        suffix = Path(file.filename or "page.png").suffix.lower() or ".png"
        if suffix not in ALLOWED_SUFFIXES:
            shutil.rmtree(output, ignore_errors=True)
            raise HTTPException(400, "Upload a PNG, JPEG, WEBP, TIFF, BMP or PDF page")
        data = await file.read()
        if not data:
            shutil.rmtree(output, ignore_errors=True)
            raise HTTPException(400, "The uploaded file is empty")
        if len(data) > MAX_UPLOAD_BYTES:
            shutil.rmtree(output, ignore_errors=True)
            raise HTTPException(400, "File is larger than 20 MB")
        stem = Path(file.filename or "upload").stem
        safe = "".join(ch if ch.isalnum() or ch in "-_" else "_" for ch in stem)[:80] or "upload"
        named = output / f"{safe}{suffix}"
        named.write_bytes(data)

    try:
        render_upload(named, output / "page.png")
    except ValueError as exc:
        shutil.rmtree(output, ignore_errors=True)
        raise HTTPException(400, str(exc)) from exc

    job = {
        "job_id": job_id,
        "status": "queued",
        "stage": "queued",
        "message": "Queued",
        "use_llm": bool(use_llm),
        "sample_id": sample_id,
        "source_path": str(named),
    }
    with _lock:
        _jobs[job_id] = job
    threading.Thread(target=_run_job, args=(job_id,), daemon=True).start()
    return _public_job(job)


@app.get("/api/jobs/{job_id}")
def job_status(job_id: str):
    job = _jobs.get(job_id)
    if not job:
        result_path = _job_dir(job_id) / "result.json"
        if result_path.is_file():
            result = json.loads(result_path.read_text(encoding="utf-8"))
            return {
                "job_id": job_id,
                "status": "done",
                "stage": "done",
                "result": result,
                "page_url": f"/api/jobs/{job_id}/page",
                "overlay_url": f"/api/jobs/{job_id}/overlay",
            }
        raise HTTPException(404, "Unknown job")
    return _public_job(job)


def _artifact(job_id: str, name: str, media: str):
    path = _job_dir(job_id) / name
    if not path.is_file():
        raise HTTPException(404, "Artifact is not ready")
    return FileResponse(path, media_type=media)


@app.get("/api/jobs/{job_id}/page")
def job_page(job_id: str):
    return _artifact(job_id, "page.png", "image/png")


@app.get("/api/jobs/{job_id}/overlay")
def job_overlay(job_id: str):
    return _artifact(job_id, "overlay.jpg", "image/jpeg")


@app.get("/api/jobs/{job_id}/result")
def job_result(job_id: str):
    path = _job_dir(job_id) / "result.json"
    if not path.is_file():
        raise HTTPException(404, "Result is not ready")
    return json.loads(path.read_text(encoding="utf-8"))


if FRONTEND.is_dir():
    app.mount("/", StaticFiles(directory=str(FRONTEND), html=True), name="frontend")
