"""End-to-end Nastaliq document pipeline: layout, OCR, optional LLM correction, field extraction."""

from .engine import PipelineEngine, analyze_page
from .runtime import ROOT, availability

__all__ = ["PipelineEngine", "analyze_page", "ROOT", "availability"]
