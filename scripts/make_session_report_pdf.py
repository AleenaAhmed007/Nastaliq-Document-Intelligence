#!/usr/bin/env python3
"""Build a detailed PDF report of the WordByWord evaluation session (Priorities 1–5)."""
from __future__ import annotations

import os
from datetime import date

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    KeepTogether,
    ListFlowable,
    ListItem,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

OUT = os.path.join("results", "word_ocr", "session_reports", "session_2026-12-06_wordbyword_eval.pdf")

# Palette: ink / paper / accent teal (avoid purple / cream defaults)
INK = colors.HexColor("#1A2332")
MUTED = colors.HexColor("#5A6570")
RULE = colors.HexColor("#D0D5DB")
ACCENT = colors.HexColor("#0B6E6B")
ACCENT_SOFT = colors.HexColor("#E6F3F2")
HEADER_BG = colors.HexColor("#1A2332")
ROW_ALT = colors.HexColor("#F4F6F8")
WARN = colors.HexColor("#8A4B08")
OK = colors.HexColor("#1B6B3A")


def styles():
    base = getSampleStyleSheet()
    s = {
        "cover_brand": ParagraphStyle(
            "cover_brand", parent=base["Normal"], fontName="Helvetica-Bold",
            fontSize=11, textColor=ACCENT, alignment=TA_CENTER, spaceAfter=6,
            letterSpacing=1.2,
        ),
        "cover_title": ParagraphStyle(
            "cover_title", parent=base["Normal"], fontName="Helvetica-Bold",
            fontSize=22, textColor=INK, alignment=TA_CENTER, leading=28, spaceAfter=10,
        ),
        "cover_sub": ParagraphStyle(
            "cover_sub", parent=base["Normal"], fontName="Helvetica",
            fontSize=11, textColor=MUTED, alignment=TA_CENTER, leading=16, spaceAfter=4,
        ),
        "h1": ParagraphStyle(
            "h1", parent=base["Heading1"], fontName="Helvetica-Bold",
            fontSize=14, textColor=INK, spaceBefore=14, spaceAfter=8, leading=18,
        ),
        "h2": ParagraphStyle(
            "h2", parent=base["Heading2"], fontName="Helvetica-Bold",
            fontSize=11.5, textColor=ACCENT, spaceBefore=12, spaceAfter=6, leading=15,
        ),
        "body": ParagraphStyle(
            "body", parent=base["Normal"], fontName="Helvetica",
            fontSize=9.5, textColor=INK, leading=13.5, alignment=TA_JUSTIFY, spaceAfter=6,
        ),
        "bullet": ParagraphStyle(
            "bullet", parent=base["Normal"], fontName="Helvetica",
            fontSize=9.5, textColor=INK, leading=13, leftIndent=4, spaceAfter=2,
        ),
        "meta": ParagraphStyle(
            "meta", parent=base["Normal"], fontName="Helvetica",
            fontSize=8.5, textColor=MUTED, leading=11, spaceAfter=2,
        ),
        "cell": ParagraphStyle(
            "cell", parent=base["Normal"], fontName="Helvetica",
            fontSize=8, textColor=INK, leading=10.5,
        ),
        "cell_c": ParagraphStyle(
            "cell_c", parent=base["Normal"], fontName="Helvetica",
            fontSize=8, textColor=INK, leading=10.5, alignment=TA_CENTER,
        ),
        "cell_b": ParagraphStyle(
            "cell_b", parent=base["Normal"], fontName="Helvetica-Bold",
            fontSize=8, textColor=INK, leading=10.5, alignment=TA_CENTER,
        ),
        "footer": ParagraphStyle(
            "footer", parent=base["Normal"], fontName="Helvetica",
            fontSize=8, textColor=MUTED, alignment=TA_CENTER,
        ),
        "callout": ParagraphStyle(
            "callout", parent=base["Normal"], fontName="Helvetica",
            fontSize=9, textColor=INK, leading=12.5, alignment=TA_LEFT,
        ),
        "code": ParagraphStyle(
            "code", parent=base["Normal"], fontName="Courier",
            fontSize=7.5, textColor=INK, leading=10, spaceAfter=2,
        ),
    }
    return s


def P(text, style):
    return Paragraph(text.replace("\n", "<br/>"), style)


def table(data, col_widths, header=True):
    t = Table(data, colWidths=col_widths, repeatRows=1 if header else 0)
    cmds = [
        ("FONTNAME", (0, 0), (-1, -1), "Helvetica"),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("TEXTCOLOR", (0, 0), (-1, -1), INK),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ("GRID", (0, 0), (-1, -1), 0.4, RULE),
    ]
    if header:
        cmds += [
            ("BACKGROUND", (0, 0), (-1, 0), HEADER_BG),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("ALIGN", (0, 1), (0, -1), "LEFT"),
        ]
        for i in range(1, len(data)):
            if i % 2 == 0:
                cmds.append(("BACKGROUND", (0, i), (-1, i), ROW_ALT))
    t.setStyle(TableStyle(cmds))
    return t


def callout_box(text, s, width):
    inner = Table([[P(text, s["callout"])]], colWidths=[width - 8])
    inner.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), ACCENT_SOFT),
        ("BOX", (0, 0), (-1, -1), 1.2, ACCENT),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
    ]))
    return inner


def bullets(items, s):
    return ListFlowable(
        [ListItem(P(i, s["bullet"]), leftIndent=8, bulletColor=ACCENT) for i in items],
        bulletType="bullet",
        start="•",
        leftIndent=12,
        bulletFontSize=8,
        spaceBefore=2,
        spaceAfter=6,
    )


def add_footer(canvas, doc):
    canvas.saveState()
    canvas.setStrokeColor(RULE)
    canvas.setLineWidth(0.5)
    y = 14 * mm
    canvas.line(18 * mm, y + 6, A4[0] - 18 * mm, y + 6)
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(MUTED)
    canvas.drawString(18 * mm, y, "Nastaliq Document Intelligence — WordByWord session")
    canvas.drawRightString(A4[0] - 18 * mm, y, "Page %d" % doc.page)
    canvas.restoreState()


def build():
    s = styles()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    doc = SimpleDocTemplate(
        OUT,
        pagesize=A4,
        leftMargin=18 * mm,
        rightMargin=18 * mm,
        topMargin=16 * mm,
        bottomMargin=20 * mm,
        title="WordByWord Session Report — 6 Dec 2026",
        author="Nastaliq Document Intelligence",
        subject="Priorities 1–5 evaluation session summary",
    )
    W = A4[0] - 36 * mm
    story = []

    # ── Cover ──
    story.append(Spacer(1, 28 * mm))
    story.append(P("NASTALIQ DOCUMENT INTELLIGENCE", s["cover_brand"]))
    story.append(Spacer(1, 4 * mm))
    story.append(P("Session Report: Word-by-Word Pipeline<br/>Evaluation Priorities 1–5", s["cover_title"]))
    story.append(Spacer(1, 4 * mm))
    story.append(P("Branch: <b>WordByWord</b> &nbsp;·&nbsp; Date: <b>6 December 2026</b>", s["cover_sub"]))
    story.append(P("Benchmark: 8 verified validation pages · 125 verified lines", s["cover_sub"]))
    story.append(Spacer(1, 10 * mm))
    story.append(callout_box(
        "<b>Headline decision.</b> Production default remains <b>line_align</b> "
        "(line-level hybrid OCR + word-level alignment and evidence). "
        "True <b>word</b> mode stays experimental. LLM correction is optional "
        "(<font face='Courier' size='8'>--llm</font>). English→Urdu translation is "
        "<b>not implemented</b> and stays out of OCR scope.",
        s, W,
    ))
    story.append(Spacer(1, 12 * mm))
    story.append(P(
        "This document summarises what was implemented, measured, and decided in today’s "
        "session: the end-to-end word-evidence pipeline, fair mode comparison, optional LLM "
        "correction, Field F1 / layout mAP, and capture-type stress breakdown.",
        s["body"],
    ))
    story.append(PageBreak())

    # ── 1. Goals ──
    story.append(P("1. Session goals and scope", s["h1"]))
    story.append(P(
        "The session continued work on the architecture diagram’s word-by-word OCR pipeline "
        "on branch <b>WordByWord</b>. The aim was not only to run recognition, but to "
        "<b>evaluate honestly</b> against human-verified text, separate experimental modes "
        "from production claims, and finish the agreed evaluation priority ladder (1→5).",
        s["body"],
    ))
    story.append(P("In scope", s["h2"]))
    story.append(bullets([
        "Full pipeline: preprocess → line/word detect → hybrid OCR → validate → fields → JSON / evidence crops.",
        "Two modes: <b>line_align</b> (recommended) vs <b>word</b> (experimental).",
        "Metrics: CER, CER_nosp, raw WER, WER_tolerant; Field F1; layout mAP@0.5.",
        "Optional Gemini LLM line correction with no gold leakage.",
        "Capture-type / low_res breakdown on the same verified slice.",
    ], s))
    story.append(P("Out of scope / do not claim", s["h2"]))
    story.append(bullets([
        "English→Urdu translation (not implemented).",
        "Trained layout detector (mAP uses OpenCV projection lines only).",
        "Changing production default away from <b>line_align</b> before comparisons finished.",
        "Presenting <b>line_align</b> as “word-level OCR recognition” (it is line OCR + word evidence).",
    ], s))

    # ── 2. Benchmark ──
    story.append(P("2. Shared evaluation benchmark", s["h1"]))
    story.append(P(
        "All five priorities used the <b>same eight verified validation pages</b> so numbers "
        "are comparable. Predictions were scored against <font face='Courier' size='8'>verified_lines.tsv</font> "
        "(statuses <font face='Courier' size='8'>gold_ok / utrnet_ok / corrected</font>), joined to "
        "region IDs via <font face='Courier' size='8'>lines.tsv</font> crop paths. Total usable "
        "verified lines on this slice: <b>125</b>.",
        s["body"],
    ))
    story.append(table(
        [
            [P("<b>Page</b>", s["cell"]), P("<b>Type</b>", s["cell_c"]),
             P("<b>low_res</b>", s["cell_c"]), P("<b>Role in session</b>", s["cell"])],
            [P("AJK_0479_p01", s["cell"]), P("scan", s["cell_c"]), P("yes", s["cell_c"]),
             P("Thin verified set (1 line)", s["cell"])],
            [P("AJK_0150_p01", s["cell"]), P("photo", s["cell_c"]), P("yes", s["cell_c"]),
             P("Primary demo / field examples", s["cell"])],
            [P("AJK_0137_p01", s["cell"]), P("photo", s["cell_c"]), P("no", s["cell_c"]),
             P("Verified OCR + fields", s["cell"])],
            [P("AJK_0351_p01", s["cell"]), P("scan", s["cell_c"]), P("no", s["cell_c"]),
             P("Longer notice", s["cell"])],
            [P("AJK_0148_p01", s["cell"]), P("photo", s["cell_c"]), P("yes", s["cell_c"]),
             P("Best field soft F1 page", s["cell"])],
            [P("AJK_0352_p01", s["cell"]), P("scan", s["cell_c"]), P("no", s["cell_c"]),
             P("1 verified line outlier", s["cell"])],
            [P("AJK_0079_p01", s["cell"]), P("photo", s["cell_c"]), P("no", s["cell_c"]),
             P("Verified OCR batch", s["cell"])],
            [P("AJK_0521_p01", s["cell"]), P("scan", s["cell_c"]), P("yes", s["cell_c"]),
             P("Harder scan (27 lines)", s["cell"])],
        ],
        [38 * mm, 22 * mm, 22 * mm, W - 82 * mm],
    ))
    story.append(Spacer(1, 3 * mm))
    story.append(P(
        "<b>Engines (frozen hybrid).</b> UTRNet-Large with imgW=800 + Tesseract <font face='Courier' size='8'>eng</font>, "
        "combine rules with min confidence 70. OpenCV preprocessing / projection splits for word boxes. "
        "UTRNet weights were downloaded when missing (~190 MB).",
        s["body"],
    ))

    # ── 3. Pipeline built ──
    story.append(P("3. What was built (pipeline)", s["h1"]))
    story.append(P(
        "An architecture-aligned pipeline under <font face='Courier' size='8'>scripts/word_pipeline/</font> "
        "with CLIs <font face='Courier' size='8'>run_word_by_word.py</font> / "
        "<font face='Courier' size='8'>run_full_pipeline.py</font> and config "
        "<font face='Courier' size='8'>configs/word_pipeline.json</font>.",
        s["body"],
    ))
    story.append(table(
        [
            [P("<b>Stage</b>", s["cell"]), P("<b>Module</b>", s["cell"]), P("<b>Notes</b>", s["cell"])],
            [P("Preprocess", s["cell"]), P("preprocess.py", s["code"]),
             P("Gray, deskew, denoise, CLAHE, Otsu binary", s["cell"])],
            [P("Detect / crop", s["cell"]), P("detect_words.py", s["code"]),
             P("Annotated lines preferred; projection fallback; valley/guided N-way splits", s["cell"])],
            [P("line_align OCR", s["cell"]), P("line_ocr.py, align.py", s["code"]),
             P("Line hybrid OCR; tokens aligned onto word boxes as evidence", s["cell"])],
            [P("word OCR", s["cell"]), P("word_ocr.py, recognize.py", s["code"]),
             P("Independent per-crop recognition (experimental)", s["cell"])],
            [P("Validate / order", s["cell"]), P("validate.py, reading_order.py", s["code"]),
             P("Confidence / script checks; RTL-aware grouping", s["cell"])],
            [P("Fields", s["cell"]), P("field_extract.py", s["code"]),
             P("OCR-only text into dept / date / subject / ref boxes", s["cell"])],
            [P("LLM (optional)", s["cell"]), P("llm_correct.py", s["code"]),
             P("Gemini line correction; gold never sent", s["cell"])],
            [P("Eval scripts", s["cell"]),
             P("eval_word_ocr / compare_modes / eval_llm / eval_fields_layout / eval_capture_type", s["code"]),
             P("Priorities 1–5 reporting", s["cell"])],
        ],
        [28 * mm, 52 * mm, W - 80 * mm],
    ))
    story.append(Spacer(1, 3 * mm))
    story.append(P("Mode definitions (critical for viva / reports)", s["h2"]))
    story.append(bullets([
        "<b>line_align</b> — recognition unit is the <i>full line</i>; word boxes/crops are evidence. "
        "Present as <i>line-level OCR with word-level alignment and evidence</i>.",
        "<b>word</b> — true per-word crops. Weaker because UTRNet is line-trained; keep as baseline only.",
    ], s))

    # ── Priority 1 ──
    story.append(P("4. Priority #1 — Verified validation batch", s["h1"]))
    story.append(P(
        "Moved from single-page smoke tests to a multi-page verified-val benchmark "
        "(outputs under <font face='Courier' size='8'>results/word_ocr/verified_val_batch/</font>). "
        "Established the shared page list and scoring path used by later priorities. "
        "Page-JSON gold text alone is insufficient for strict claims; "
        "<font face='Courier' size='8'>verified_lines.tsv</font> is the reference.",
        s["body"],
    ))
    story.append(bullets([
        "Installed / fixed tooling blockers: OpenCV headless, Tesseract + local tessdata, UTRNet weights via gdown.",
        "Fixed PowerShell quoting, double <font face='Courier' size='8'>pages_dir</font> kwargs, word-split oversplit via valley/guided cuts.",
        "Documented that raw WER is inflated by Urdu spacing; always report CER + raw WER + WER_tolerant.",
    ], s))

    # ── Priority 2 ──
    story.append(P("5. Priority #2 — word vs line_align (same pages)", s["h1"]))
    story.append(P(
        "Fair head-to-head on the same 125 verified lines, same UTRNet-Large weights, imgW=800. "
        "Script: <font face='Courier' size='8'>scripts/compare_modes_verified.py</font> → "
        "<font face='Courier' size='8'>results/word_ocr/compare_priority2/</font>.",
        s["body"],
    ))
    story.append(table(
        [
            [P("<b>Mode</b>", s["cell"]), P("<b>Lines</b>", s["cell_c"]),
             P("<b>CER</b>", s["cell_c"]), P("<b>CER_nosp</b>", s["cell_c"]),
             P("<b>Raw WER</b>", s["cell_c"]), P("<b>WER_tol</b>", s["cell_c"]),
             P("<b>Char acc</b>", s["cell_c"]), P("<b>Seconds</b>", s["cell_c"])],
            [P("<b>line_align</b>", s["cell"]), P("125", s["cell_c"]),
             P("<b>16.1</b>", s["cell_b"]), P("13.1", s["cell_c"]),
             P("52.4", s["cell_c"]), P("<b>18.0</b>", s["cell_b"]),
             P("83.9", s["cell_c"]), P("395", s["cell_c"])],
            [P("word", s["cell"]), P("125", s["cell_c"]),
             P("45.4", s["cell_c"]), P("40.8", s["cell_c"]),
             P("93.0", s["cell_c"]), P("41.2", s["cell_c"]),
             P("54.6", s["cell_c"]), P("2095", s["cell_c"])],
        ],
        [28 * mm, 18 * mm, 18 * mm, 22 * mm, 22 * mm, 22 * mm, 22 * mm, 22 * mm],
    ))
    story.append(Spacer(1, 2 * mm))
    story.append(callout_box(
        "<b>Decision.</b> line_align wins on <b>7 / 8</b> pages (only AJK_0352, a 1-line page, "
        "favours word). ~5× faster. Reason: pretrained UTRNet expects full line context. "
        "Keep line_align as production default; do not claim word-level recognition quality.",
        s, W,
    ))

    # ── Priority 3 ──
    story.append(P("6. Priority #3 — LLM before / after", s["h1"]))
    story.append(P(
        "Optional Gemini correction (<font face='Courier' size='8'>gemini-flash-lite-latest</font>) "
        "on the same 125 lines. LLM received OCR text / fragments only — "
        "<b>gold_sent_to_llm = false</b>. Prompt brace bug for JSON "
        "<font face='Courier' size='8'>{{\"text\":\"...\"}}</font> was fixed. "
        "line_align LLM path corrects <b>full line text</b>, not rebuilt word fragments. "
        "Report: <font face='Courier' size='8'>results/word_ocr/llm_priority3/</font>.",
        s["body"],
    ))
    story.append(table(
        [
            [P("<b>Metric</b>", s["cell"]), P("<b>Before</b>", s["cell_c"]),
             P("<b>After</b>", s["cell_c"]), P("<b>Δ</b>", s["cell_c"])],
            [P("CER", s["cell"]), P("16.1", s["cell_c"]), P("<b>13.0</b>", s["cell_b"]), P("−3.1", s["cell_c"])],
            [P("CER_nosp", s["cell"]), P("13.1", s["cell_c"]), P("12.7", s["cell_c"]), P("−0.4", s["cell_c"])],
            [P("Raw WER", s["cell"]), P("52.4", s["cell_c"]), P("27.1", s["cell_c"]), P("−25.3", s["cell_c"])],
            [P("WER_tolerant", s["cell"]), P("18.0", s["cell_c"]), P("<b>15.1</b>", s["cell_b"]), P("−2.9", s["cell_c"])],
            [P("Char accuracy", s["cell"]), P("83.9", s["cell_c"]), P("87.0", s["cell_c"]), P("+3.1", s["cell_c"])],
        ],
        [45 * mm, 35 * mm, 35 * mm, 35 * mm],
    ))
    story.append(Spacer(1, 2 * mm))
    story.append(P(
        "Error accounting (space-stripped): <b>35</b> lines improved, <b>19</b> worsened, "
        "<b>71</b> unchanged quality; est. <b>77</b> errors fixed vs <b>56</b> new (net −21). "
        "<b>Recommendation:</b> keep LLM as optional <font face='Courier' size='8'>--llm</font>, "
        "not a silent default — some lines regress.",
        s["body"],
    ))
    story.append(PageBreak())

    # ── Priority 4 ──
    story.append(P("7. Priority #4 — Field F1 + layout mAP@0.5", s["h1"]))
    story.append(P(
        "Implemented <font face='Courier' size='8'>scripts/eval_fields_layout.py</font> and hardened "
        "<font face='Courier' size='8'>field_extract.py</font>: prefer overlapping <b>line OCR</b> "
        "inside annotated field boxes; never copy gold text into predictions; regex cleanup for "
        "date / reference_no (return empty if no pattern — avoid dumping full-line garbage). "
        "Shared date+ref bboxes are handled by separate cleaners on the same OCR string.",
        s["body"],
    ))
    story.append(table(
        [
            [P("<b>Metric</b>", s["cell"]), P("<b>Value</b>", s["cell_c"]), P("<b>Notes</b>", s["cell"])],
            [P("Field F1 (exact)", s["cell"]), P("<b>7.5</b>", s["cell_b"]),
             P("Normalised string equality", s["cell"])],
            [P("Field F1 (soft)", s["cell"]), P("<b>34.0</b>", s["cell_b"]),
             P("Digit signature / CER≤25% / containment", s["cell"])],
            [P("Layout mAP@0.5", s["cell"]), P("<b>57.2</b>", s["cell_b"]),
             P("Projection lines vs gold text_line (non-circular)", s["cell"])],
        ],
        [40 * mm, 25 * mm, W - 65 * mm],
    ))
    story.append(Spacer(1, 2 * mm))
    story.append(P("Per-field soft F1", s["h2"]))
    story.append(table(
        [
            [P("<b>Field</b>", s["cell"]), P("<b>Soft F1</b>", s["cell_c"]),
             P("<b>Exact F1</b>", s["cell_c"]), P("<b>Gold n</b>", s["cell_c"])],
            [P("department", s["cell"]), P("62.5", s["cell_c"]), P("0.0", s["cell_c"]), P("8", s["cell_c"])],
            [P("subject", s["cell"]), P("57.1", s["cell_c"]), P("28.6", s["cell_c"]), P("8", s["cell_c"])],
            [P("reference_no", s["cell"]), P("0.0", s["cell_c"]), P("0.0", s["cell_c"]), P("6", s["cell_c"])],
            [P("date", s["cell"]), P("0.0", s["cell_c"]), P("0.0", s["cell_c"]), P("7", s["cell_c"])],
        ],
        [45 * mm, 35 * mm, 35 * mm, 35 * mm],
    ))
    story.append(Spacer(1, 2 * mm))
    story.append(P(
        "<b>Interpretation.</b> Department/subject often soft-match because line OCR is strong on "
        "printed headers. Date/ref remain near-zero: handwritten digits, shared boxes, and OCR "
        "digit errors. Field F1 here measures <b>OCR field reading given gold boxes</b>, not "
        "end-to-end field localisation. Layout mAP deliberately does <b>not</b> reuse annotated "
        "boxes as predictions (that would trivially ≈1).",
        s["body"],
    ))

    # ── Priority 5 ──
    story.append(P("8. Priority #5 — Capture-type / quality stress", s["h1"]))
    story.append(P(
        "Script <font face='Courier' size='8'>scripts/eval_capture_type.py</font> reuses existing "
        "line_align / word outputs — no re-OCR. Breaks CER/WER by photo vs scan and by "
        "<font face='Courier' size='8'>low_res</font> page flag. "
        "Report: <font face='Courier' size='8'>results/word_ocr/capture_type_priority5/</font>.",
        s["body"],
    ))
    story.append(P("line_align by capture type", s["h2"]))
    story.append(table(
        [
            [P("<b>Bucket</b>", s["cell"]), P("<b>Pages</b>", s["cell_c"]),
             P("<b>Lines</b>", s["cell_c"]), P("<b>CER</b>", s["cell_c"]),
             P("<b>WER_tol</b>", s["cell_c"]), P("<b>Char acc</b>", s["cell_c"])],
            [P("photo", s["cell"]), P("4", s["cell_c"]), P("74", s["cell_c"]),
             P("<b>12.5</b>", s["cell_b"]), P("14.3", s["cell_c"]), P("87.5", s["cell_c"])],
            [P("scan", s["cell"]), P("4", s["cell_c"]), P("51", s["cell_c"]),
             P("22.3", s["cell_c"]), P("24.3", s["cell_c"]), P("77.7", s["cell_c"])],
            [P("low_res", s["cell"]), P("4", s["cell_c"]), P("65", s["cell_c"]),
             P("16.6", s["cell_c"]), P("19.1", s["cell_c"]), P("83.4", s["cell_c"])],
            [P("normal_res", s["cell"]), P("4", s["cell_c"]), P("60", s["cell_c"]),
             P("15.3", s["cell_c"]), P("16.2", s["cell_c"]), P("84.7", s["cell_c"])],
        ],
        [35 * mm, 25 * mm, 25 * mm, 28 * mm, 28 * mm, 28 * mm],
    ))
    story.append(Spacer(1, 2 * mm))
    story.append(P(
        "On this slice photo beats scan; low_res ≈ normal_res. Scan gap is partly "
        "AJK_0521 (27 lines @ 25% CER) plus thin 1-line pages — <b>directional, not a full-val claim</b>. "
        "line_align still dominates word in every bucket.",
        s["body"],
    ))

    # ── Decisions ──
    story.append(P("9. Locked decisions and speaking notes", s["h1"]))
    story.append(bullets([
        "<b>Production default:</b> line_align (line OCR + word evidence).",
        "<b>Experimental:</b> word mode; needs word-trained recognizer before quality claims.",
        "<b>LLM:</b> optional <font face='Courier' size='8'>--llm</font>; helps overall but can worsen lines.",
        "<b>Translation:</b> not in this OCR pipeline; evaluate separately later.",
        "<b>Metrics language:</b> always CER + raw WER + WER_tolerant; raw WER alone misleads on Urdu spacing.",
        "<b>Field F1 caveat:</b> gold boxes for localisation; OCR-only text.",
        "<b>Layout mAP caveat:</b> projection detector, not a trained layout model.",
    ], s))
    story.append(Spacer(1, 2 * mm))
    story.append(callout_box(
        "<b>Supervisor speaking note.</b> Our system follows a complete document-intelligence "
        "pipeline from preprocessing and layout cues through hybrid OCR, word-level alignment, "
        "field extraction, evidence crops, and quantitative evaluation. We use line-level OCR "
        "with word-level alignment because our pretrained recognition model performs better on "
        "complete line crops than on individual word crops. On 125 verified lines, line_align "
        "CER is 16.1% versus 45.4% for independent word OCR.",
        s, W,
    ))

    # ── Artefacts ──
    story.append(P("10. Artefacts produced", s["h1"]))
    story.append(table(
        [
            [P("<b>Path</b>", s["cell"]), P("<b>Contents</b>", s["cell"])],
            [P("results/word_ocr/verified_val_batch/", s["code"]),
             P("Priority #1 line_align batch + per-page result.json / words / overlays", s["cell"])],
            [P("results/word_ocr/compare_priority2/", s["code"]),
             P("Priority #2 REPORT.md + comparison.json (word vs line_align)", s["cell"])],
            [P("results/word_ocr/llm_priority3/", s["code"]),
             P("Priority #3 LLM before/after metrics + REPORT.md", s["cell"])],
            [P("results/word_ocr/fields_layout_priority4/", s["code"]),
             P("Priority #4 Field F1 + mAP metrics + REPORT.md", s["cell"])],
            [P("results/word_ocr/capture_type_priority5/", s["code"]),
             P("Priority #5 capture-type / low_res breakdown", s["cell"])],
            [P("docs/05_word_by_word_pipeline.md", s["code"]),
             P("Updated pipeline docs, modes, eval script index", s["cell"])],
            [P("docs/03_concepts_and_decisions.md", s["code"]),
             P("Field F1 / mAP status updated (no longer “not built”)", s["cell"])],
        ],
        [78 * mm, W - 78 * mm],
    ))

    # ── Open ──
    story.append(P("11. Still open (honest backlog)", s["h1"]))
    story.append(bullets([
        "Improve handwritten date / reference_no reading (largest Field F1 gap).",
        "Trained layout detector for stronger mAP (replace projection heuristic).",
        "Collect verified <b>word</b> annotations before fine-tuning a word recognizer.",
        "Larger capture-type sweep beyond the 8-page verified slice.",
        "English→Urdu translation as a separate post-OCR stage with its own eval.",
        "Do not freeze/change test claims until val experiments are complete and documented.",
    ], s))

    story.append(Spacer(1, 6 * mm))
    story.append(P(
        f"Report generated {date.today().isoformat()}. Numbers are taken from the Priority #2–#5 "
        "REPORT.md files under results/word_ocr/. This PDF is a session narrative for supervisors "
        "and viva prep — cite the individual REPORT.md / metrics.json files for exact provenance.",
        s["meta"],
    ))

    doc.build(story, onFirstPage=add_footer, onLaterPages=add_footer)
    return os.path.abspath(OUT)


if __name__ == "__main__":
    path = build()
    print(path)
