"""FastAPI backend that runs the document pipeline and serves the frontend."""
from __future__ import annotations

import json
import logging
import shutil
import threading
import uuid
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from pathlib import Path

from fastapi import Depends, FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from PIL import Image

from pipeline.engine import get_engine, render_upload
from pipeline.runtime import FRONTEND, PROCESSED_PAGES, ROOT, SAMPLE_DIR, SAMPLE_PAGES, availability

from . import auth, store

IMAGE_FORMATS = {
    ".png": "PNG", ".jpg": "JPEG", ".jpeg": "JPEG", ".webp": "WEBP",
    ".tif": "TIFF", ".tiff": "TIFF", ".bmp": "BMP",
}

_render = threading.Lock()
_worker = threading.Lock()
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    # The local app has one process; its in-process workers cannot survive restart.
    with store.database() as db:
        db.execute("""UPDATE jobs SET status='error', stage='error', message='Pipeline interrupted',
                      error='Analysis was interrupted. Please submit the page again.'
                      WHERE status IN ('queued', 'running')""")
    threading.Thread(target=get_engine, daemon=True).start()
    yield


app = FastAPI(title="Nastaliq Document Intelligence", version="1.0", lifespan=lifespan)
app.middleware("http")(auth.protect_api)
app.add_exception_handler(RequestValidationError, auth.invalid_request)
app.include_router(auth.router)


def _job_dir(job_id: str) -> Path:
    return store.APP_RESULTS / job_id


def _owned_job(request: Request, job_id: str) -> dict:
    with store.database() as db:
        row = db.execute(
            """SELECT job_id, filename, created_at, sample_id, use_llm, status,
                      stage, message, current, total, error FROM jobs
               WHERE user_id = ? AND job_id = ?""",
            (request.state.user_id, job_id),
        ).fetchone()
    if not row:
        raise HTTPException(404, "Unknown job")
    return {**row, "use_llm": bool(row["use_llm"])}


def _set_job(job_id, status, stage, message, current=None, total=None, error=None):
    with store.database() as db:
        db.execute(
            """UPDATE jobs SET status=?, stage=?, message=?, current=?, total=?, error=?
               WHERE job_id=?""",
            (status, stage, message, current, total, error, job_id),
        )


def _run_job(job_id: str, filename: str, use_llm: bool) -> None:
    output = _job_dir(job_id)

    def progress(info):
        _set_job(job_id, "running", **info)

    try:
        with _worker:
            _set_job(job_id, "running", "layout", "Starting pipeline")
            # Use the already validated, rendered page; never decode the original twice.
            result = get_engine().analyze(output / "page.png", output, use_llm=use_llm, progress=progress)
        stem = Path(filename).stem
        result["page_id"] = "".join(c if c.isalnum() or c in "-_" else "_" for c in stem)[:80]
        # The optional corrector can include raw provider exceptions in its output.
        for record in [result, *result.get("lines", [])]:
            if (record.get("llm") or {}).get("error"):
                record["llm"]["error"] = "Gemini correction was unavailable."
        (output / "result.json").write_text(json.dumps(result, ensure_ascii=False), encoding="utf-8")
        _set_job(job_id, "done", "done", "Pipeline finished")
    except Exception as exc:
        logger.exception("Pipeline failed for job %s", job_id)
        error = "Could not analyze this page. Try a clearer image or another document."
        if str(exc) == "No text lines found on this page":
            error = str(exc)
        _set_job(job_id, "error", "error", "Pipeline failed", error=error)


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


def _render_page(source: Path, output: Path):
    # PDFium isn't thread-safe. Bound the first page before allocating its bitmap.
    try:
        with _render:
            if source.suffix == ".pdf":
                import pypdfium2 as pdfium
                with pdfium.PdfDocument(source) as pdf:
                    width, height = (value * 2 for value in pdf.get_page_size(0))
            else:
                with Image.open(source, formats=[IMAGE_FORMATS[source.suffix]]) as image:
                    width, height = image.size
            if not (0 < width <= 16000 and 0 < height <= 16000 and width * height <= 25_000_000):
                raise HTTPException(400, "Page dimensions are too large or invalid.")
            render_upload(source, output / "page.png")
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(400, "Cannot read this image or PDF. Check that it is valid and unlocked.") from exc


@app.post("/api/analyze")
def analyze(
    request: Request,
    file: UploadFile | None = File(None),
    sample_id: str | None = Form(None),
    use_llm: bool = Form(False),
):
    if bool(file) == bool(sample_id):
        raise HTTPException(400, "Upload a page or choose a sample")
    if sample_id and sample_id not in SAMPLE_PAGES:
        raise HTTPException(400, "Unknown sample page")
    if use_llm and not availability().get("llm"):
        raise HTTPException(400, "Gemini correction needs GEMINI_API_KEY")

    if file:
        filename = Path((file.filename or "").replace("\\", "/")).name
        suffix = Path(filename).suffix.lower()
        if suffix not in IMAGE_FORMATS and suffix != ".pdf":
            raise HTTPException(400, "Upload a PNG, JPEG, WEBP, TIFF, BMP or PDF page")
        if len(filename) > 255 or not filename.isprintable():
            raise HTTPException(400, "Use a shorter, printable filename.")
        if not file.size:
            raise HTTPException(400, "The uploaded file is empty")
        if file.size > auth.MAX_UPLOAD_BYTES:
            raise HTTPException(400, "File is larger than 20 MB")
    else:
        filename = f"{sample_id}.png"
        source = SAMPLE_DIR / filename
        if not source.is_file():
            raise HTTPException(404, "Sample image is missing")

    job_id = uuid.uuid4().hex
    output = _job_dir(job_id)
    output.mkdir(mode=0o700)
    try:
        if file:
            source = output / f"original{suffix}"
            with source.open("wb") as target:
                shutil.copyfileobj(file.file, target)
        _render_page(source, output)
        with store.database() as db:
            db.execute(
                """INSERT INTO jobs(job_id, user_id, filename, created_at, sample_id, use_llm,
                                    status, stage, message)
                   VALUES (?, ?, ?, ?, ?, ?, 'queued', 'queued', 'Queued')""",
                (job_id, request.state.user_id, filename, datetime.now(timezone.utc).isoformat(),
                 sample_id, use_llm),
            )
    except Exception:
        shutil.rmtree(output, ignore_errors=True)
        raise
    job = _owned_job(request, job_id)
    threading.Thread(target=_run_job, args=(job_id, filename, use_llm), daemon=True).start()
    return job


@app.get("/api/jobs")
def jobs(request: Request):
    with store.database() as db:
        rows = db.execute(
            """SELECT job_id, filename, created_at, status FROM jobs
               WHERE user_id=? ORDER BY created_at DESC LIMIT 50""", (request.state.user_id,),
        ).fetchall()
    return {"jobs": [dict(row) for row in rows]}


@app.get("/api/jobs/{job_id}")
def job_status(job: dict = Depends(_owned_job)):
    if job["status"] == "done":
        job["result"] = _result(job)
        job["page_url"] = f"/api/jobs/{job['job_id']}/page"
        job["overlay_url"] = f"/api/jobs/{job['job_id']}/overlay"
    return job


def _artifact(job: dict, name: str, media: str):
    path = _job_dir(job["job_id"]) / name
    if job["status"] != "done" or not path.is_file():
        raise HTTPException(404, "Artifact is not ready")
    return FileResponse(path, media_type=media)


@app.get("/api/jobs/{job_id}/page")
def job_page(job: dict = Depends(_owned_job)):
    return _artifact(job, "page.png", "image/png")


@app.get("/api/jobs/{job_id}/overlay")
def job_overlay(job: dict = Depends(_owned_job)):
    return _artifact(job, "overlay.jpg", "image/jpeg")


def _result(job: dict):
    path = _job_dir(job["job_id"]) / "result.json"
    if job["status"] != "done" or not path.is_file():
        raise HTTPException(404, "Result is not ready")
    return json.loads(path.read_text(encoding="utf-8"))


@app.get("/api/jobs/{job_id}/result")
def job_result(job: dict = Depends(_owned_job)):
    return _result(job)


def _page():
    return FileResponse(FRONTEND / "index.html", media_type="text/html")


# The site uses real paths such as /login. StaticFiles would otherwise answer
# those URLs with {"detail":"Not Found"} because there is no login.html file.
for _path in ("/login", "/signup", "/workspace", "/sample", "/services", "/how-it-works", "/about"):
    app.add_api_route(_path, _page, methods=["GET"], include_in_schema=False)


@app.get("/job/{job_id}", include_in_schema=False)
def job_page_view(job_id: str):
    return _page()


if FRONTEND.is_dir():
    app.mount("/", StaticFiles(directory=str(FRONTEND), html=True), name="frontend")
