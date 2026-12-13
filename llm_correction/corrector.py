"""
Line- and page-level Gemini OCR error corrector shared by batch runs and single-page OCR integration.
"""
from __future__ import annotations

from dataclasses import dataclass

from .gemini_client import DEFAULT_MODEL, GeminiClient, GeminiResponse
from .prompts import SYSTEM_PROMPT, build_user_prompt
from .validator import is_urdu_eligible, sanitize_tsv_field, validate_correction


@dataclass
class LineCorrectionResult:
    raw_ocr: str
    raw_pred: str
    guarded_pred: str
    changed_raw: bool
    changed_guarded: bool
    guard_status: str           # accepted | unchanged | rejected | skipped_empty | skipped_no_urdu | api_failed
    rejected_reason: str
    needs_human_review: bool
    latency_s: float
    raw_response: str | None = None
    api_ok: bool | None = None
    api_error: str = ""
    finish_reason: str = ""
    prompt_tokens: int | None = None
    output_tokens: int | None = None
    edit_ratio: float | None = None


class GeminiOCRCorrector:
    """Applies conservative Gemini post-OCR correction with strict validation and fallback."""

    def __init__(
        self,
        client: GeminiClient | None = None,
        model: str = DEFAULT_MODEL,
        edit_cap: float = 0.35,
        context_window: int = 2,
        temperature: float = 0.0,
        timeout_s: float = 45.0,
        max_retries: int = 3,
        min_delay_s: float = 0.0,
    ):
        self.client = client or GeminiClient(
            model=model,
            temperature=temperature,
            timeout_s=timeout_s,
            max_retries=max_retries,
            min_delay_s=min_delay_s,
        )
        self.model = self.client.model
        self.edit_cap = float(edit_cap)
        self.context_window = int(context_window)

    def correct_line(
        self,
        target_line: str,
        prev_lines: list[str] | None = None,
        next_lines: list[str] | None = None,
        cached_response: dict | None = None,
    ) -> LineCorrectionResult:
        """Correct a single OCR line using up to ±context_window read-only neighbor lines."""
        raw_ocr = target_line or ""

        if not raw_ocr.strip():
            return LineCorrectionResult(
                raw_ocr=raw_ocr,
                raw_pred=raw_ocr,
                guarded_pred=raw_ocr,
                changed_raw=False,
                changed_guarded=False,
                guard_status="skipped_empty",
                rejected_reason="",
                needs_human_review=False,
                latency_s=0.0,
            )

        if not is_urdu_eligible(raw_ocr):
            return LineCorrectionResult(
                raw_ocr=raw_ocr,
                raw_pred=raw_ocr,
                guarded_pred=raw_ocr,
                changed_raw=False,
                changed_guarded=False,
                guard_status="skipped_no_urdu",
                rejected_reason="",
                needs_human_review=False,
                latency_s=0.0,
            )

        if cached_response is not None and cached_response.get("status") == "ok":
            resp = GeminiResponse(
                ok=True,
                text=cached_response.get("raw_response"),
                latency_s=float(cached_response.get("latency_s", 0.0)),
                model=cached_response.get("model", self.model),
                finish_reason=cached_response.get("finish_reason", ""),
                prompt_tokens=cached_response.get("prompt_tokens"),
                output_tokens=cached_response.get("output_tokens"),
            )
        else:
            user_prompt = build_user_prompt(prev_lines or [], raw_ocr, next_lines or [])
            max_out = max(96, min(512, len(raw_ocr) * 3 + 32))
            resp = self.client.generate(SYSTEM_PROMPT, user_prompt, max_output_tokens=max_out)

        if not resp.ok:
            reason = "api_failed:" + sanitize_tsv_field(resp.error)[:120]
            return LineCorrectionResult(
                raw_ocr=raw_ocr,
                raw_pred=raw_ocr,
                guarded_pred=raw_ocr,
                changed_raw=False,
                changed_guarded=False,
                guard_status="api_failed",
                rejected_reason=reason,
                needs_human_review=True,
                latency_s=resp.latency_s,
                raw_response=None,
                api_ok=False,
                api_error=resp.error,
            )

        verdict = validate_correction(raw_ocr, resp.text, edit_cap=self.edit_cap)
        reason_str = ";".join(verdict["reasons"])
        raw_pred_tsv = sanitize_tsv_field(resp.text)
        guarded_pred = verdict["guarded_pred"]

        return LineCorrectionResult(
            raw_ocr=raw_ocr,
            raw_pred=raw_pred_tsv,
            guarded_pred=guarded_pred,
            changed_raw=(raw_pred_tsv != raw_ocr),
            changed_guarded=(guarded_pred != raw_ocr),
            guard_status=verdict["guard_status"],
            rejected_reason=reason_str,
            needs_human_review=verdict["needs_human_review"],
            latency_s=resp.latency_s,
            raw_response=resp.text,
            api_ok=True,
            finish_reason=resp.finish_reason,
            prompt_tokens=resp.prompt_tokens,
            output_tokens=resp.output_tokens,
            edit_ratio=verdict["edit_ratio"],
        )

    def correct_page_lines(self, lines: list[str]) -> list[LineCorrectionResult]:
        """Correct an ordered list of OCR lines from a single page using ±context_window read-only neighbors."""
        w = self.context_window
        results: list[LineCorrectionResult] = []
        for idx, text in enumerate(lines):
            prev_l = lines[max(0, idx - w):idx]
            next_l = lines[idx + 1:idx + 1 + w]
            results.append(self.correct_line(text, prev_lines=prev_l, next_lines=next_l))
        return results
