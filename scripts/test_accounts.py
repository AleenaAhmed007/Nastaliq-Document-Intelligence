"""FastAPI integration tests using temporary accounts, files, and a stub OCR engine."""
from __future__ import annotations

import io
import sys
import threading
from datetime import datetime, timedelta
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from backend import app as api, auth, store  # noqa: E402

USER = {"name": "علی", "email": "ali@example.com"}
CREDENTIALS = {"email": USER["email"], "password": "example passphrase"}
ACCOUNT = {**USER, **CREDENTIALS}


class StubEngine:
    def status(self):
        return {"layout": "stub"}

    def analyze(self, path, output, *, use_llm, progress):
        assert path == output / "page.png"
        progress({"stage": "ocr", "message": "Reading lines", "current": 1, "total": 1})
        with Image.open(path) as page:
            page.save(output / "overlay.jpg")
        return {"full_text": "سلام", "llm": {"error": str(output)}, "lines": []}


@pytest.fixture(autouse=True)
def isolated(tmp_path, monkeypatch):
    monkeypatch.setattr(store, "APP_RESULTS", tmp_path / "app")
    monkeypatch.setattr(api, "get_engine", StubEngine)
    monkeypatch.setattr(api, "SAMPLE_DIR", tmp_path)
    Image.new("RGB", (40, 40)).save(tmp_path / f"{api.SAMPLE_PAGES[0]}.png")


def upload(fmt):
    buf = io.BytesIO()
    Image.new("RGB", (40, 40), "white").save(buf, format=fmt)
    return buf.getvalue()


def submit(client, monkeypatch, **kwargs):
    finished = threading.Event()
    run = api._run_job

    def tracked(*args):
        try:
            run(*args)
        finally:
            finished.set()

    with monkeypatch.context() as patch:
        patch.setattr(api, "_run_job", tracked)
        response = client.post("/api/analyze", **kwargs)
        assert response.status_code == 200, response.text
        assert response.json()["status"] == "queued"
        assert finished.wait(5)
    return response.json()["job_id"]


def test_account_lifecycle():
    with TestClient(api.app, base_url="https://testserver") as client:
        assert client.get("/api/auth/me").json() == {"user": None}
        response = client.post("/api/auth/register", json={**ACCOUNT, "email": " ALI@example.com "})
        assert response.json() == {"user": USER}
        cookie = response.headers["set-cookie"].lower()
        assert all(flag in cookie for flag in ("httponly", "secure", "samesite=lax"))
        assert "no-store" in response.headers["cache-control"]
        token = client.cookies[auth.COOKIE]
        with store.database() as db:
            password_hash = db.execute("SELECT password_hash FROM users").fetchone()[0]
            assert password_hash.startswith("$argon2id$")
            assert db.execute("SELECT digest FROM sessions").fetchone()[0] != token.encode()
        assert client.post("/api/auth/register", json=ACCOUNT).status_code == 409
        assert client.get("/api/auth/me").json() == {"user": USER}
        assert client.post("/api/auth/logout").json() == {"user": None}
        assert auth.COOKIE not in client.cookies
        assert client.get("/api/auth/me", headers={"cookie": f"{auth.COOKIE}={token}"}).json() == {"user": None}
        bad = client.post("/api/auth/login", json={**CREDENTIALS, "password": "wrong password"})
        assert bad.status_code == 401
        missing = client.post("/api/auth/login", json={**CREDENTIALS, "email": "unknown@example.com"})
        assert bad.json() == missing.json()
        assert client.post("/api/auth/login", json=CREDENTIALS).json() == {"user": USER}
        assert client.cookies[auth.COOKIE] != token
        with store.database() as db:
            db.execute("UPDATE sessions SET expires_at=0")
        assert client.get("/api/jobs").status_code == 401


def test_request_protections():
    with TestClient(api.app) as client:
        for headers in ({"Origin": "https://other.example"}, {"Sec-Fetch-Site": "cross-site"}):
            assert client.post("/api/auth/register", json=ACCOUNT, headers=headers).status_code == 403
        for change in ({"name": " "}, {"password": "1234567"}, {"email": "bad"}, {"name": None}):
            response = client.post("/api/auth/register", json={**ACCOUNT, **change})
            assert response.status_code in (400, 422)
            assert isinstance(response.json()["detail"], str)
            assert ACCOUNT["password"] not in response.text
        assert client.get("/api/auth/me").json() == {"user": None}
        response = client.post("/api/auth/register", json=ACCOUNT, headers={"origin": "http://testserver"})
        assert response.status_code == 200
        for path in ("/api/auth/logout", "/api/analyze"):
            assert client.post(path, headers={"origin": "null"}).status_code == 403
        for _ in range(11):
            response = client.post("/api/auth/login", json={})
        assert response.status_code == 429 and "retry-after" in response.headers
        assert client.post("/api/auth/logout").status_code == 200


def test_public_routes_and_anonymous_access():
    with TestClient(api.app) as client:
        for path in ("health", "evaluation", "samples", f"samples/{api.SAMPLE_PAGES[0]}/image"):
            assert client.get(f"/api/{path}").status_code == 200
        for path in ("/login", "/signup", "/workspace", "/sample"):
            page = client.get(path)
            assert page.status_code == 200
            assert "Nastaliq Document Intelligence" in page.text
        assert client.post("/api/analyze", data={"sample_id": api.SAMPLE_PAGES[0]}).status_code == 401
        for path in ("", "/any", "/any/page", "/any/overlay", "/any/result"):
            response = client.get("/api/jobs" + path)
            assert response.status_code == 401
            assert "no-store" in response.headers["cache-control"]


def test_private_history_survives_restart(monkeypatch):
    with TestClient(api.app) as owner:
        owner.post("/api/auth/register", json=ACCOUNT)
        raw = upload("PNG")
        first = submit(owner, monkeypatch, files={"file": ("page.png", raw)})
        assert (store.APP_RESULTS / first / "original.png").read_bytes() == raw
        second = submit(owner, monkeypatch, files={"file": ("../test file.pdf", upload("PDF"))})
        history = owner.get("/api/jobs").json()["jobs"]
        assert [job["job_id"] for job in history] == [second, first]
        assert [job["filename"] for job in history] == ["test file.pdf", "page.png"]
        for job in history:
            assert job["status"] == "done"
            assert datetime.fromisoformat(job["created_at"]).utcoffset() == timedelta(0)
        token = owner.cookies[auth.COOKIE]

    with TestClient(api.app) as client:
        client.cookies.set(auth.COOKIE, token, domain="testserver.local", path="/api")
        assert client.get("/api/jobs").json()["jobs"] == history
        path = f"/api/jobs/{first}"
        for suffix in ("", "/page", "/overlay", "/result"):
            response = client.get(path + suffix)
            assert response.status_code == 200
            assert "no-store" in response.headers["cache-control"]
            assert str(store.APP_RESULTS).encode() not in response.content
        result = client.get(path).json()["result"]
        assert result == client.get(path + "/result").json()
        assert result["full_text"] == "سلام"
        client.post("/api/auth/logout")
        client.post("/api/auth/register", json={**ACCOUNT, "email": "other@example.com"})
        assert client.get("/api/jobs").json() == {"jobs": []}
        for suffix in ("", "/page", "/overlay", "/result"):
            assert client.get(path + suffix).status_code == 404
        sample = submit(client, monkeypatch, data={"sample_id": api.SAMPLE_PAGES[0]})
        assert client.get(f"/api/jobs/{sample}").json()["result"]["page_id"] == api.SAMPLE_PAGES[0]


def test_invalid_uploads_do_not_create_jobs(monkeypatch):
    with TestClient(api.app) as client:
        client.post("/api/auth/register", json=ACCOUNT)
        assert client.post("/api/analyze").status_code == 400
        assert client.post("/api/analyze", data={"sample_id": "missing"}).status_code == 400
        for name, data in (("x.png", b""), ("x.bmp", b"bad"), ("x.pdf", b"invalid PDF"),
                           ("x.txt", b"text"), ("x.jpg", upload("PNG"))):
            response = client.post("/api/analyze", files={"file": (name, data)})
            assert response.status_code == 400
            assert str(store.APP_RESULTS) not in response.json()["detail"]
        monkeypatch.setattr(auth, "MAX_UPLOAD_BYTES", 10)
        assert client.post("/api/analyze", files={"file": ("x.png", upload("PNG"))}).status_code == 400
        assert client.get("/api/jobs").json() == {"jobs": []}
        assert not any(path.is_dir() for path in store.APP_RESULTS.iterdir())


def test_pipeline_error_keeps_server_paths_private(monkeypatch):
    def fail(*args, **kwargs):
        raise RuntimeError(f"Cannot access {store.APP_RESULTS}")

    monkeypatch.setattr(StubEngine, "analyze", fail)
    with TestClient(api.app) as client:
        client.post("/api/auth/register", json=ACCOUNT)
        job_id = submit(client, monkeypatch, files={"file": ("scan.jpg", upload("JPEG"))})
        response = client.get(f"/api/jobs/{job_id}")
        assert response.json()["status"] == "error"
        assert str(store.APP_RESULTS) not in response.text
