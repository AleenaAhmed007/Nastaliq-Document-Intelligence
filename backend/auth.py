"""Local accounts and opaque, revocable browser sessions."""
from __future__ import annotations

import hashlib
import secrets
import time
from urllib.parse import urlsplit

from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from email_validator import EmailNotValidError, validate_email
from fastapi import APIRouter, HTTPException, Request, Response
from fastapi.concurrency import run_in_threadpool
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from .store import database

router = APIRouter(prefix="/api/auth")
COOKIE = "nastaliq_session"
SESSION_SECONDS = 7 * 24 * 3600
MAX_UPLOAD_BYTES = 20 * 1024 * 1024
PASSWORDS = PasswordHasher()
# A missing account still performs one Argon2id verification.
_DUMMY_HASH = PASSWORDS.hash(secrets.token_urlsafe())


class Credentials(BaseModel):
    email: str
    password: str

    def normalized_email(self) -> str:
        try:
            # Accounts are local: check syntax without disclosing addresses to DNS.
            return validate_email(
                self.email.strip(), check_deliverability=False, test_environment=True
            ).normalized.lower()
        except EmailNotValidError:
            raise HTTPException(400, "Enter a valid email address.") from None


class Registration(Credentials):
    name: str


async def invalid_request(request: Request, exc: RequestValidationError):
    # FastAPI's default validation errors echo the input, including passwords.
    return JSONResponse({"detail": "Missing or invalid request fields."}, status_code=422)


def _digest(request: Request) -> bytes:
    return hashlib.sha256(request.cookies.get(COOKIE, "").encode()).digest()


def _current_user(request: Request):
    if not request.cookies.get(COOKIE):
        return None
    with database() as db:
        return db.execute(
            """SELECT users.id, name, email FROM users JOIN sessions ON users.id = sessions.user_id
               WHERE digest = ? AND expires_at > ?""",
            (_digest(request), int(time.time())),
        ).fetchone()


def _check_limit(bucket: str, maximum: int):
    now = int(time.time())
    with database() as db:
        db.execute("DELETE FROM limits WHERE expires_at <= ?", (now,))
        row = db.execute(
            """INSERT INTO limits VALUES (?, ?, 1)
               ON CONFLICT(bucket) DO UPDATE SET attempts = attempts + 1
               RETURNING attempts, expires_at""", (bucket, now + 60),
        ).fetchone()
    if row["attempts"] > maximum:
        raise HTTPException(429, "Too many requests. Try again in a minute.",
                            headers={"Retry-After": str(row["expires_at"] - now)})


def _same_origin(request: Request) -> bool:
    if request.headers.get("sec-fetch-site") in {"cross-site", "same-site"}:
        return False
    # Non-browser clients may send neither header. Browser POSTs supply Origin.
    source = request.headers.get("origin", request.headers.get("referer"))
    if source is None:
        return True
    try:
        origin = urlsplit(source)
        return origin.scheme == request.url.scheme and origin.netloc == request.url.netloc
    except ValueError:
        return False


async def protect_api(request: Request, call_next):
    path = request.scope["path"].removeprefix(request.scope.get("root_path", ""))
    private = path.startswith(("/api/auth/", "/api/jobs", "/api/analyze"))
    if not private:
        return await call_next(request)
    try:
        if request.method == "POST" and not _same_origin(request):
            raise HTTPException(403, "Cross-origin requests are not allowed.")
        if path.startswith(("/api/analyze", "/api/jobs")):
            # Authenticate before FastAPI parses or spools any uploaded files.
            user = await run_in_threadpool(_current_user, request)
            if user is None:
                raise HTTPException(401, "Please sign in to access your documents.")
            request.state.user_id = user["id"]
            if request.method == "POST":
                await run_in_threadpool(_check_limit, f"upload:{user['id']}", 10)
        elif request.method == "POST" and path.rstrip("/") != "/api/auth/logout":
            client = request.client.host if request.client else "local"
            await run_in_threadpool(_check_limit, f"auth:{client}", 15)
        if request.method == "POST" and path.rstrip("/") != "/api/auth/logout":
            # Reject excessive bodies before buffering JSON or multipart data.
            # Reserve 64 KiB for multipart headers, then check the file itself.
            size = request.headers.get("content-length", "")
            if not size.isdecimal() or len(size) > 16:
                raise HTTPException(411, "A valid Content-Length is required.")
            limit = MAX_UPLOAD_BYTES + 65536 if path.startswith("/api/analyze") else 8192
            if int(size) > limit:
                raise HTTPException(413, "Request too large. Uploads are limited to 20 MB.")
        response = await call_next(request)
    except HTTPException as exc:
        response = JSONResponse({"detail": exc.detail}, status_code=exc.status_code, headers=exc.headers)
    response.headers["Cache-Control"] = "private, no-store"
    response.headers["Cross-Origin-Resource-Policy"] = "same-origin"
    return response


def _session(db, request, response, user):
    token = secrets.token_urlsafe(32)
    now = int(time.time())
    db.execute("DELETE FROM sessions WHERE digest = ? OR expires_at <= ?", (_digest(request), now))
    db.execute("INSERT INTO sessions VALUES (?, ?, ?)",
               (hashlib.sha256(token.encode()).digest(), user["id"], now + SESSION_SECONDS))
    response.set_cookie(COOKIE, token, max_age=SESSION_SECONDS, path="/api", httponly=True,
                        secure=request.url.scheme == "https", samesite="lax")
    return {"user": {"name": user["name"], "email": user["email"]}}


@router.post("/register")
def register(data: Registration, request: Request, response: Response):
    name = data.name.strip()
    if not 1 <= len(name) <= 100 or not name.isprintable():
        raise HTTPException(400, "Enter a name of up to 100 characters.")
    email = data.normalized_email()
    if not 8 <= len(data.password) <= 256:
        raise HTTPException(400, "Use a password of 8 to 256 characters.")
    password_hash = PASSWORDS.hash(data.password)
    with database() as db:
        user = db.execute(
            """INSERT INTO users(name, email, password_hash) VALUES (?, ?, ?)
               ON CONFLICT(email) DO NOTHING RETURNING id, name, email""",
            (name, email, password_hash),
        ).fetchone()
        if not user:
            raise HTTPException(409, "An account with this email already exists.")
        return _session(db, request, response, user)


@router.post("/login")
def login(data: Credentials, request: Request, response: Response):
    email = data.normalized_email()
    with database() as db:
        user = db.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
        try:
            valid = 8 <= len(data.password) <= 256 and PASSWORDS.verify(
                user["password_hash"] if user else _DUMMY_HASH, data.password
            )
        except VerifyMismatchError:
            valid = False
        if not valid or user is None:
            raise HTTPException(401, "Incorrect email or password.")
        if PASSWORDS.check_needs_rehash(user["password_hash"]):
            db.execute("UPDATE users SET password_hash = ? WHERE id = ?",
                       (PASSWORDS.hash(data.password), user["id"]))
        return _session(db, request, response, user)


@router.post("/logout")
def logout(request: Request, response: Response):
    with database() as db:
        db.execute("DELETE FROM sessions WHERE digest = ?", (_digest(request),))
    response.delete_cookie(COOKIE, path="/api", httponly=True, secure=request.url.scheme == "https")
    return {"user": None}


@router.get("/me")
def me(request: Request):
    user = _current_user(request)
    return {"user": {"name": user["name"], "email": user["email"]} if user else None}
