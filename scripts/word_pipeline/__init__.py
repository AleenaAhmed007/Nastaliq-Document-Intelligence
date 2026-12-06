"""
Nastaliq word-evidence pipeline.

Recommended mode: line_align
  = line-level hybrid OCR + word-level alignment and evidence
  (do not present as "word-level OCR recognition")

Experimental mode: word
  = true per-crop word OCR (weaker with line-trained UTRNet weights)
"""

from .pipeline import run_page, run_pages

__all__ = ["run_page", "run_pages"]
