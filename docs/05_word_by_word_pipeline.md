# Full pipeline: line OCR + word-level evidence (`WordByWord`)

**Accurate presentation wording:** the recommended path is
**line-level OCR with word-level alignment and evidence** — not “word-level OCR recognition”.

## One command

```powershell
.venv-utrnet\Scripts\python scripts/run_full_pipeline.py --page AJK_0150_p01
```

Runs stages 1–14 (preprocess → detect/crop → line_align OCR → validate → fields → JSON → overlay → CER/WER report).

Outputs under `results/word_ocr/full_pipeline/`: `index.json`, `metrics.json`, `REPORT.md`, and per-page `result.json` + `words/` + `overlay.png`.

Config: `configs/word_pipeline.json`.

Architecture stages:
**preprocess → detect/crop words → recognize → validate → (LLM) → reading order → fields → JSON → eval**.

---

## Two modes

| | **`line_align` (recommended)** | **`word` (experimental)** |
|---|---|---|
| Recognition unit | Full **line** crop | Individual **word** crop |
| Engines | Frozen hybrid: UTRNet-Large w800 + Tesseract `eng` | UTRNet / Tesseract **per word** |
| Word boxes / crops | Yes (evidence) | Yes |
| How text is produced | Line OCR, then tokens **aligned** onto word boxes | Independent per-word predictions, then line rebuild |
| Why | Pretrained UTRNet is **line-trained**; full lines keep quality | True word-by-word baseline; accuracy drops on small crops |

Do **not** present `line_align` as word-level OCR recognition. Say:
*line-level OCR with word-level alignment and evidence*.

---

## Quick start

```powershell
pip install opencv-python-headless

# Recommended
.venv-utrnet\Scripts\python scripts/run_word_by_word.py --page AJK_0150_p01 --mode line_align --imgW 800

# Experimental true word-by-word
.venv-utrnet\Scripts\python scripts/run_word_by_word.py --page AJK_0150_p01 --mode word --imgW 400

# Metrics: CER, raw WER, spacing-tolerant WER
python scripts/eval_word_ocr.py results/word_ocr/<page_id>/result.json
```

Outputs: `results/word_ocr/<page_id>/result.json`, `words/*.png`, `overlay.png`.

---

## Metrics (read carefully)

| Metric | Meaning |
|---|---|
| **CER** | Character error rate (primary quality metric) |
| **CER_nosp** | CER after removing spaces (isolates glyph errors from spacing) |
| **WER (raw)** | Standard word edit distance — **inflated** on Urdu when gold/OCR spacing differs (`و ثانوی` vs `وثانوی`) |
| **WER_tolerant** | Spacing-tolerant WER (gold word boundaries projected after space-stripping) |

Frozen line hybrid on **verified val** (project baseline): **CER 14.5%, raw WER 53.8%**.
Raw WER ≈ 50%+ is expected on this corpus even for strong line OCR — always report raw **and** tolerant WER.

Compare modes only on the **same pages / same gold**. Do not mix a verified-val frozen number with a single-page `line_align` number as one table without a caveat.

---

## Recommendation (current)

1. Use **`line_align`** for word boxes, crops, evidence, and better text quality.
2. Keep **`word`** as an experimental baseline.
3. Collect verified **word** annotations before claiming true word-level recognition quality.
4. English→Urdu translation stays **out of scope** for this OCR comparison.

### Optional features — do not over-claim

| Feature | Status | Detail |
|---|---|---|
| **LLM error correction** | Implemented, **optional** | `--llm` / `eval_llm_correction.py`. On 125 verified lines: CER 16.1→13.0, but 19 lines worsened. **Off by default**; see `results/word_ocr/llm_priority3/REPORT.md`. |
| **English→Urdu translation** | **Not implemented** | Separate future stage; evaluate after OCR is solid. |

### Supervisor speaking note

> Our system follows a complete document intelligence pipeline, from scanned document preprocessing and layout detection to hybrid OCR, word-level alignment, field extraction, evidence generation and quantitative evaluation. We use line-level OCR with word-level alignment because our pretrained recognition model performs better on complete line crops than on individual word crops.

---

## Pipeline modules

| Step | Module |
|---|---|
| Preprocess | `word_pipeline/preprocess.py` |
| Word/line detect + guided splits | `word_pipeline/detect_words.py` |
| Line hybrid OCR + align | `word_pipeline/line_ocr.py`, `align.py` |
| True word OCR | `word_pipeline/word_ocr.py`, `recognize.py` |
| Validate / order / fields | `validate.py`, `reading_order.py`, `field_extract.py` |
| LLM (optional `--llm`) | `llm_correct.py` |
| Full CLI + OCR eval | `run_full_pipeline.py`, `eval_word_ocr.py` |
| Field F1 + layout mAP@0.5 | `eval_fields_layout.py` → `results/word_ocr/fields_layout_priority4/` |
| Capture-type / low_res stress | `eval_capture_type.py` → `results/word_ocr/capture_type_priority5/` |
