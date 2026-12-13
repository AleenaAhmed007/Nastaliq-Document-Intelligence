"""
Official Google Gemini API client wrapper (`google-genai` Python SDK) for OCR error correction.

Security & reliability:
  * Loads API keys ONLY from `GEMINI_API_KEY` (and optional `GEMINI_API_KEY_FALLBACK`) or git-ignored `.gemini_keys`.
  * Never hardcodes, prints, logs, or returns API keys in any output or error string.
  * Handles timeouts, transient errors, and HTTP 429 rate limits with backoff and optional key rotation.
"""
from __future__ import annotations

import os
import re
import time
from dataclasses import dataclass

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_MODEL = "gemini-flash-lite-latest"

_KEY_IN_URL_RE = re.compile(r"([?&]key=)[^&\s\"']+", re.IGNORECASE)


def _parse_dotenv(path: str) -> dict[str, str]:
    """Minimal stdlib .env parser (KEY=VALUE, strips optional surrounding quotes, ignores comments)."""
    out: dict[str, str] = {}
    if not path or not os.path.exists(path):
        return out
    with open(path, encoding="utf-8") as f:
        for raw in f:
            line = raw.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            k = k.strip()
            v = v.strip()
            if len(v) >= 2 and v[0] == v[-1] and v[0] in ('"', "'"):
                v = v[1:-1].strip()
            if k:
                out[k] = v
    return out


def _load_keys_internal(keys_file: str | None = None, env_file: str | None = None) -> tuple[list[str], str]:
    """Load API keys from env vars, git-ignored .env, or git-ignored .gemini_keys. Returns (keys, source_label)."""
    env_keys = [
        (os.getenv("GEMINI_API_KEY") or "").strip(),
        (os.getenv("GEMINI_API_KEY_FALLBACK") or "").strip(),
    ]
    env_keys = [k for k in env_keys if k]
    if env_keys:
        return env_keys, "env:GEMINI_API_KEY"

    env_candidates = [env_file] if env_file else [os.path.join(ROOT, ".env"), ".env"]
    for ef in env_candidates:
        if ef and os.path.exists(ef):
            vals = _parse_dotenv(ef)
            dotenv_keys = [vals.get("GEMINI_API_KEY", "").strip(), vals.get("GEMINI_API_KEY_FALLBACK", "").strip()]
            dotenv_keys = [k for k in dotenv_keys if k]
            if dotenv_keys:
                return dotenv_keys, f"file:{os.path.basename(ef)}"

    candidates = [keys_file] if keys_file else [os.path.join(ROOT, ".gemini_keys"), ".gemini_keys"]
    for kf in candidates:
        if kf and os.path.exists(kf):
            with open(kf, encoding="utf-8") as f:
                file_keys = [ln.strip() for ln in f if ln.strip() and not ln.lstrip().startswith("#")]
            if file_keys:
                return file_keys, f"file:{os.path.basename(kf)}"
    return [], "none"


def detect_api_keys(keys_file: str | None = None, env_file: str | None = None) -> dict:
    """Detect whether Gemini API key(s) are available WITHOUT exposing any key material."""
    keys, source = _load_keys_internal(keys_file=keys_file, env_file=env_file)
    return {
        "found": bool(keys),
        "source": source,
        "count": len(keys),
    }


def _redact_secrets(msg: str, keys: list[str]) -> str:
    """Strip any accidental key substring or ?key=... query value from an exception message."""
    out = _KEY_IN_URL_RE.sub(r"\1<REDACTED>", str(msg))
    for k in keys:
        if k and len(k) >= 6:
            out = out.replace(k, "<REDACTED>")
    return out


def _is_rate_limit(err: Exception) -> bool:
    s = str(err).lower()
    code = getattr(err, "code", None) or getattr(err, "status_code", None)
    return code == 429 or "429" in s or "resource_exhausted" in s or "quota" in s or "rate limit" in s


def _is_transient(err: Exception) -> bool:
    s = str(err).lower()
    code = getattr(err, "code", None) or getattr(err, "status_code", None)
    if code in (408, 429, 500, 502, 503, 504):
        return True
    return any(tok in s for tok in (
        "timeout", "timed out", "temporarily unavailable", "503", "502", "500", "504",
        "connection", "reset by peer", "unavailable", "deadline",
    ))


@dataclass
class GeminiResponse:
    ok: bool
    text: str | None
    latency_s: float
    model: str
    error: str = ""
    finish_reason: str = ""
    prompt_tokens: int | None = None
    output_tokens: int | None = None
    attempts: int = 1


class GeminiClient:
    """Thin, reliable wrapper around the official `google-genai` SDK."""

    def __init__(
        self,
        model: str = DEFAULT_MODEL,
        temperature: float = 0.0,
        top_p: float = 1.0,
        timeout_s: float = 45.0,
        max_retries: int = 3,
        base_backoff_s: float = 2.0,
        min_delay_s: float = 0.0,
        api_version: str = "v1beta",
        thinking_budget: int | None = None,
        keys_file: str | None = None,
    ):
        self.model = model
        self.temperature = float(temperature)
        self.top_p = float(top_p)
        self.timeout_s = float(timeout_s)
        self.max_retries = int(max_retries)
        self.base_backoff_s = float(base_backoff_s)
        self.min_delay_s = float(min_delay_s)
        self.api_version = api_version
        self.thinking_budget = thinking_budget

        self._keys, self.key_source = _load_keys_internal(keys_file=keys_file)
        if not self._keys:
            raise RuntimeError(
                "Gemini API key not found. Set the GEMINI_API_KEY environment variable "
                "or place your key in a git-ignored .gemini_keys file in the repository root."
            )
        self._key_idx = 0
        self._last_call_ts = 0.0
        self._clients: dict[int, object] = {}

    @property
    def key_count(self) -> int:
        return len(self._keys)

    def _get_sdk_client(self, idx: int):
        if idx not in self._clients:
            try:
                from google import genai
                from google.genai import types
            except ImportError as e:
                raise RuntimeError(
                    "Official Google Gemini SDK (`google-genai`) is not installed. "
                    "Install it with: pip install google-genai"
                ) from e
            timeout_ms = max(1000, int(self.timeout_s * 1000))
            self._clients[idx] = genai.Client(
                api_key=self._keys[idx],
                http_options=types.HttpOptions(api_version=self.api_version, timeout=timeout_ms),
            )
        return self._clients[idx]

    def generate(self, system_prompt: str, user_prompt: str, max_output_tokens: int = 256) -> GeminiResponse:
        """Send one text-only correction request with timeout, retry, and rate-limit handling."""
        from google.genai import types

        if self.min_delay_s > 0 and self._last_call_ts > 0:
            gap = time.monotonic() - self._last_call_ts
            if gap < self.min_delay_s:
                time.sleep(self.min_delay_s - gap)

        cfg_kwargs = {
            "system_instruction": system_prompt,
            "temperature": self.temperature,
            "top_p": self.top_p,
            "max_output_tokens": int(max_output_tokens),
        }
        if self.thinking_budget is not None:
            cfg_kwargs["thinking_config"] = types.ThinkingConfig(thinking_budget=int(self.thinking_budget))
        config = types.GenerateContentConfig(**cfg_kwargs)

        total_attempts = max(1, self.max_retries + 1)
        last_err = ""
        t_start = time.perf_counter()

        for attempt in range(1, total_attempts + 1):
            key_i = self._key_idx
            t0 = time.perf_counter()
            try:
                client = self._get_sdk_client(key_i)
                self._last_call_ts = time.monotonic()
                resp = client.models.generate_content(
                    model=self.model,
                    contents=user_prompt,
                    config=config,
                )
                latency = time.perf_counter() - t0

                text = getattr(resp, "text", None)
                if text is None and getattr(resp, "candidates", None):
                    cand0 = resp.candidates[0]
                    parts = getattr(getattr(cand0, "content", None), "parts", None) or []
                    joined = "".join(getattr(p, "text", "") or "" for p in parts)
                    text = joined if joined else None

                finish_reason = ""
                if getattr(resp, "candidates", None):
                    fr = getattr(resp.candidates[0], "finish_reason", None)
                    finish_reason = str(fr) if fr is not None else ""

                usage = getattr(resp, "usage_metadata", None)
                p_tok = getattr(usage, "prompt_token_count", None) if usage else None
                o_tok = getattr(usage, "candidates_token_count", None) if usage else None

                return GeminiResponse(
                    ok=True,
                    text=text,
                    latency_s=latency,
                    model=self.model,
                    finish_reason=finish_reason,
                    prompt_tokens=p_tok,
                    output_tokens=o_tok,
                    attempts=attempt,
                )
            except Exception as e:
                last_err = _redact_secrets(f"{type(e).__name__}: {e}", self._keys)[:300]
                if attempt >= total_attempts:
                    break
                if _is_rate_limit(e):
                    if len(self._keys) > 1:
                        self._key_idx = (self._key_idx + 1) % len(self._keys)
                        time.sleep(min(10.0, self.base_backoff_s * attempt))
                    else:
                        time.sleep(min(30.0, self.base_backoff_s * (2 ** attempt)))
                elif _is_transient(e):
                    time.sleep(min(15.0, self.base_backoff_s * attempt))
                else:
                    # Non-transient API error (e.g. invalid model name or auth error): stop retrying
                    break

        return GeminiResponse(
            ok=False,
            text=None,
            latency_s=time.perf_counter() - t_start,
            model=self.model,
            error=last_err or "unknown_api_error",
            attempts=total_attempts,
        )

    def test_connection(self) -> GeminiResponse:
        """Minimal read-only health check verifying API key & configured model respond."""
        return self.generate(
            system_prompt="Reply with the single word OK.",
            user_prompt="Health check.",
            max_output_tokens=16,
        )
