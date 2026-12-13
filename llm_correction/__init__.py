"""
Gemini API-based OCR error correction for Nastaliq Document Intelligence.

Strictly acts as a conservative post-OCR corrector after UTRNet + Tesseract + serial-dash.
Never downloads or runs local LLMs; uses the official Google GenAI Python SDK (`google-genai`).
"""
from .corrector import GeminiOCRCorrector, LineCorrectionResult
from .gemini_client import DEFAULT_MODEL, GeminiClient, detect_api_keys
from .prompts import SYSTEM_PROMPT, USER_PROMPT_TEMPLATE, build_page_contexts, build_user_prompt, prompt_hash
from .validator import is_urdu_eligible, validate_correction

__all__ = [
    "DEFAULT_MODEL",
    "GeminiClient",
    "GeminiOCRCorrector",
    "LineCorrectionResult",
    "SYSTEM_PROMPT",
    "USER_PROMPT_TEMPLATE",
    "build_page_contexts",
    "build_user_prompt",
    "detect_api_keys",
    "is_urdu_eligible",
    "prompt_hash",
    "validate_correction",
]
