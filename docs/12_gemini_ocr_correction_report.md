# Gemini API-Based Urdu Nastaliq OCR Error Correction — Complete Implementation & Evaluation Report

**Project:** Nastaliq Document Intelligence (AJKBISE / Pakistani Government Notices)  
**Branch:** `llm-error-correction`  
**Date:** 2026-12-13  
**Evaluated Reference:** Human-verified ground truth (`data/annotations/verified_lines.tsv`, read-only, never exposed to the LLM)  
**Frozen Best Configuration:** `gemini-3.5-flash-lite` · v2 conservative prompt · `temperature=0.0` · `window=±2` · `edit_cap=0.35` · 9 safety guardrails (`v2_guarded`)

---

## 1. Executive Summary

This report documents the end-to-end research, architecture, implementation, verification, development benchmarking, and unseen test-set generalization of **Stage 5: Gemini API post-OCR error correction** for Urdu Nastaliq documents.

Across both the **257-line held-out validation monitor set** and a **265-line stratified whole-page sample of the locked `test` split**, the frozen guarded Gemini pipeline (`v2_guarded`) delivers **highly statistically significant improvements** over plain hybrid OCR (`c1s`: Fine-tuned UTRNet-Large + Tesseract 5 routing + serial-dash postprocessing), with **0 API failures** and **0 digit/identifier corruptions** escaping the guardrails.

### Headline Replication: Monitor vs. Unseen Test Set (`plain c1s` → `v2_guarded`)

| Evaluation Split | Scope | CER % | CER_nosp % | WER % | NED | Exact Match % | Char F/I (Net) | Word F/I (Net) | Word Sign Test ($p$) |
|---|---|---:|---:|---:|---:|---:|---|---|---|
| **Monitor (all lines)** | 257 lines (6 `val` pages) | 11.0 → **10.3** (−0.7) | 10.2 → **9.6** (−0.6) | 31.0 → **26.4** (−4.6) | 0.205 → **0.199** | 24.5 → **29.2** (+4.7) | 3.68× (+99) | 8.71× (+108) | $9.26 \times 10^{-6}$ |
| **Monitor (eligible Urdu)** | 200 lines touched by LLM | 10.37 → **9.62** (−0.75) | 9.41 → **8.80** (−0.61) | 29.67 → **24.97** (−4.70) | 0.097 → **0.090** | 27.0 → **33.0** (+6.0) | 3.68× (+99) | 8.71× (+108) | $9.26 \times 10^{-6}$ |
| **Test sample (all lines)** | 265 lines (5 `test` pages) | 7.9 → **7.1** (−0.8) | 6.5 → **5.9** (−0.6) | 30.7 → **26.0** (−4.7) | 0.167 → **0.162** | 19.6 → **24.2** (+4.6) | 3.58× (+129) | **9.28×** (+149) | $9.33 \times 10^{-12}$ |
| **Test sample (eligible Urdu)** | 204 lines touched by LLM | 7.42 → **6.69** (−0.73) | 5.96 → **5.41** (−0.55) | 29.72 → **24.92** (−4.80) | 0.068 → **0.061** | 18.1 → **24.0** (+5.9) | 3.58× (+129) | **9.28×** (+149) | $9.33 \times 10^{-12}$ |

**Key Conclusions:**
1. **Consistent, generalizable gain:** On unseen test pages, `v2_guarded` reduced CER by **10.1% relative** (`7.9% → 7.1%`), WER by **−4.7 pts** (`30.7% → 26.0%`), and lifted Exact Match by **+4.6 pts**, fixing **9.28 word errors for every 1 introduced**. Every one of the 5 test pages improved WER and none regressed CER.
2. **Real character/spelling fixes, not just whitespace:** `CER_nosp %` (CER ignoring spaces) dropped by `−0.6 pts` on both monitor (`10.2% → 9.6%`) and test (`6.5% → 5.9%`), outperforming even unguarded raw Gemini (`6.0%` on test).
3. **Guardrails are non-negotiable:** Unguarded Gemini (`v2_raw`) achieves slightly lower WER (`24.1%` monitor / `25.2%` test), but repeatedly fabricates official dates, fees (e.g., rewriting a correct `-/4850` total to `-/9850` and `2775/-` to `27,757`), phone numbers, and signatures. Guardrails block 100% of digit/identifier mutations and cut newly introduced character errors by 34–63%.
4. **Biggest remaining bottlenecks identified:** (a) garbled Latin acronyms inside Urdu lines being replaced with invented Urdu agency names, (b) a minor `نوٹ:` false positive in the commentary filter, and (c) isolated `digits_only` lines (`~48%` CER, untouched by text-only LLM).

---

## 2. Background, Motivation & Model Selection

### 2.1 Baseline OCR Pipeline (`c1s`)
Before Phase 13, the best production OCR pipeline (`c1s`) consisted of:
1. Image preprocessing and line detection (`scripts/ocr_image.py`).
2. **Fine-tuned UTRNet-Large** (`models/utrnet_ft_run1/best.pt`, `imgW=800`, `--per-line-seed`) for Urdu Nastaliq line recognition.
3. **Hybrid routing with Tesseract 5 (`eng`)** (`scripts/combine_ocr.py`, Rules A + B: fallback when primary output has no Urdu letter or Tesseract has high confidence on Latin/digits).
4. **Serial-dash postprocessing** (`scripts/serial_dash_rule.py`: normalizes leading list markers `N-` → `N۔`).

On the 257 held-out monitor lines, `c1s` achieved **11.0% CER / 31.0% WER** (and **8.2% CER / 28.7% WER** across the full 2,495-line `test` split). Residual Urdu errors were dominated by Nastaliq dot/diacritic confusions (`پرنسل → پرنسپل`, `ورڈ → بورڈ`), split or merged words (`پا لیسی → پالیسی`, `نمبرسلپس → نمبر سلپس`), and degraded mobile-photo character drops.

### 2.2 Local LLM Research & Pivot to Google Gemini API
Phase 13 Step 1 (`docs/11_llm_model_research.md`) initially evaluated three open-weight local candidates on the project hardware (15.7 GB RAM, CPU-only laptop, plus Kaggle T4):
* **`Qalb-1.0-8B-Instruct`** (Llama-3.1-8B continued pre-training on 1.84B Urdu tokens; ~5.0 GB Q4 GGUF; text-only, high Urdu token fertility, no OCR-correction benchmark).
* **`Gemma 4 12B`** (`gemma4:12b-it-qat`, 7.2 GB; strong multilingual Perso-Arabic lineage, native multimodal, Apache 2.0, tight on 15.7 GB RAM CPU).
* **`Gemma 4 E4B`** (`gemma4:e4b-it-qat`, 6.1 GB, ~4.5B active parameters; faster on CPU, weaker zero-shot Urdu morphology risk).

To eliminate local RAM/CPU latency bottlenecks (no Ollama server, no multi-GB local weights, no GPU required for inference), the implementation pivoted to the **official Google Gemini API** via the supported `google-genai` Python SDK.

### 2.3 Gemini Model Probing & API Quota Findings
During development, four Gemini models were probed on the monitor split:
* **`gemini-2.5-flash`:** Returned HTTP `404` (deprecated for new API keys).
* **`gemini-3.5-flash`:** Hit a strict **20 requests/day** free-tier cap after 19 lines and was cleanly aborted by `max_consecutive_failures=10`.
* **`gemini-flash-lite-latest` (v1):** Completed 193/200 lines (`7` HTTP-429 rate-limit failures at `--min-delay-s 0.4`), average latency **1.69 s/line**.
* **`gemini-3.5-flash-lite` (v2 — Selected):** Completed **200/200 monitor lines** (after resuming 7 initial 429s via JSONL cache) and **204/204 test sample lines** with **0 API failures** and **0.65–0.68 s/line** average latency (**2.6× faster** than v1).

---

## 3. Architecture & Implementation

### 3.1 Pipeline Placement
Gemini runs strictly as an **optional Stage 5** post-OCR module. When `--llm` is omitted, all existing OCR scripts behave **identically** with zero API calls. When `--llm` is enabled, original OCR outputs remain preserved side-by-side (`raw_ocr`, `*_ocr_raw.txt`, raw & guarded TSVs).

```mermaid
flowchart LR
    S1["Stage 1-2: Preprocess & Line Detection"] --> S3["Stage 3: FT UTRNet-Large + Tesseract 5 Hybrid"]
    S3 --> S4["Stage 4: Serial-Dash Rule (c1s)"]
    S4 -->|"--llm off"| S6["Stage 6: Output / Field Extraction"]
    S4 -->|"--llm on"| ELIG{"Urdu Letter Present?"}
    ELIG -->|"No (digits / Latin / empty)"| PASS["Skip API (Pass Through Unchanged)"]
    ELIG -->|"Yes"| CTX["Build ±2 Read-Only Neighbor Context"]
    CTX --> API["Gemini API (google-genai, temp=0.0) + JSONL Cache"]
    API --> VAL["Safety Validator (9 Guardrails)"]
    VAL -->|"Accepted / Unchanged"| OUT["Guarded Prediction"]
    VAL -->|"Rejected / API Error"| FB["Fallback to Raw OCR + needs_human_review=1"]
    PASS --> S6
    OUT --> S6
    FB --> S6
```

### 3.2 Package & Script Inventory

| File | Responsibility |
|---|---|
| `llm_correction/__init__.py` | Public exports (`GeminiClient`, `GeminiOCRCorrector`, `validate_correction`, `run_batch`) |
| `llm_correction/prompts.py` | Conservative Urdu Nastaliq system prompt, `±2` read-only page-context builder (`build_page_contexts`), SHA-256 prompt fingerprint (`prompt_hash`) |
| `llm_correction/gemini_client.py` | Official `google-genai` SDK wrapper (`v1beta`), secure key loading (`GEMINI_API_KEY` → `.gemini_keys` → `.env`), automatic secret redaction (`<REDACTED>`), timeouts, exponential backoff on HTTP 429/5xx, multi-key rotation |
| `llm_correction/validator.py` | Urdu eligibility filter (`is_urdu_eligible`) and all safety guardrails (`validate_correction`) with per-reason diagnostics |
| `llm_correction/corrector.py` | Reusable `GeminiOCRCorrector` (`correct_line`, `correct_page_lines`) returning structured `LineCorrectionResult` |
| `llm_correction/batch.py` | Resumable per-line JSONL cache (`build/llm_cache/`), strict locked-split guard (`LOCKED_SPLITS` + `>257` row check unless `--allow-test-splits`), consecutive-failure circuit breaker (`max_consecutive_failures=10`), raw/guarded TSV + JSON config writers |
| `scripts/run_llm_correction.py` | CLI runner (`--check-key`, `--test-api`, `--dry-run`, `--limit`, `--crops`, `--llm-model`, `--edit-cap`, `--min-delay-s`, `--allow-test-splits`) |
| `scripts/eval_llm_correction.py` | Paired evaluator against baseline `c1s` using unmodified `eval_ocr.normalise(full=True)` (overall + content/capture slices, fixed vs. introduced errors, guardrail violation rates, latency, worst regressions & rejections) |
| `scripts/ocr_image.py` | Updated single-page OCR demo adding `--llm`, `--llm-model`, `--llm-edit-cap` while preserving `*_ocr_raw.txt` and audit columns in `*_lines.tsv` |
| `scripts/test_llm_correction.py` | 9 automated unit and integration tests |

### 3.3 Experimental Hygiene & Security Controls
* **Zero ground-truth leakage:** `data/annotations/verified_lines.tsv` is never read by `llm_correction/`; Gemini only sees raw OCR text and its `±2` neighbor OCR lines from the same page.
* **Strict locked-split protection:** `llm_correction/batch.py` refuses any TSV containing `test`, `test_unseen`, or `test_unseen_web` (or `>257` rows) unless `--allow-test-splits` is explicitly passed for a frozen evaluation.
* **Secret hygiene:** API keys are loaded from environment variables, git-ignored `.gemini_keys`, or `.env`, never printed or written to configs/caches, and scrubbed from exception messages via `_redact_secrets()`.
* **Resumable cache keyed on exact config:** Cache hits require matching `(crop, model, prompt_hash, temperature, status=="ok")`, ensuring prompt edits automatically invalidate stale responses while allowing interrupted runs to resume with zero duplicate API calls.

---

## 4. Prompt Engineering & Iteration (v1 → v2)

### 4.1 Context Window Structure
Each eligible Urdu line is sent independently (1 line in → 1 line out) with up to 2 preceding and 2 following **read-only** OCR lines from the same `page_id` in original reading order:

```text
[PREVIOUS CONTEXT — READ ONLY, DO NOT OUTPUT]
{prev_line_2}
{prev_line_1}

[TARGET LINE — CORRECT THIS LINE ONLY]
{target_line}

[NEXT CONTEXT — READ ONLY, DO NOT OUTPUT]
{next_line_1}
{next_line_2}

Corrected TARGET line:
```

Decoding is deterministic: `temperature=0.0`, `top_p=1.0`, `max_output_tokens = clamp(len(raw_ocr)*3 + 32, 96, 512)`.

### 4.2 v1 → v2 Prompt Refinements
Inspecting v1 regressions on the monitor set revealed four recurring failure patterns:
1. Inserting spaces around Urdu full stops and slashes inside abbreviations (`اے۔ پی۔ پی۔` → `اے ۔ پی ۔ پی ۔`, causing a `+6` word error regression on `AJK_0144_p01_L31`).
2. Replacing unclear English tokens/acronyms with Urdu transliterations (`Upload → اپ لوڈ`) or guessing famous entities (`JK نیوز → اے آر وائی نیوز`, `FM ریڈیو → ریڈیو پاکستان`).
3. Rare foreign-script leakage (Bengali/Devanagari/CJK characters).
4. Over-editing lines that were already correct.

The **v2 prompt** (`prompt_sha256: 91b25690...`) added explicit constraints forbidding:
* Translating Urdu ↔ English or replacing Latin OCR tokens with Urdu transliterations.
* Guessing or substituting unclear proper nouns, TV channels, radio stations, cities, or acronyms.
* Inserting spaces before Urdu full stops (`۔`) or around slashes (`/`).
* Emitting any non-Urdu, non-Latin script characters.

**Measured v1 → v2 impact (monitor set):** Cut newly introduced character errors by **30%** (`53 → 37`), cut newly introduced word errors by **36%** (`22 → 14`), eliminated the `اے۔ پی۔ پی۔` spacing regression, and raised word fix-to-break ratio from **`5.09×` → `8.71×`**.

---

## 5. Safety Guardrails & Validation (`llm_correction/validator.py`)

Every Gemini response passes through `validate_correction()` before entering guarded output. If **any** rule fails, the system falls back to `raw_ocr`, logs all violated reasons, and sets `needs_human_review=1`.

| # | Guardrail | Enforcement Mechanism | Reason Code |
|---|---|---|---|
| 0 | **Urdu eligibility filter** | Skip API entirely if line is empty or contains no Urdu letter (`eval_ocr.URDU_LETTER`) | `skipped_empty` / `skipped_no_urdu` |
| 1 | **Empty / malformed check** | Reject `None`, non-string, or blank output for non-blank input | `malformed_response` / `empty_output` |
| 2 | **Single-line enforcement** | Reject any response containing `\n` or `\r` | `multiline_output` |
| 3 | **Commentary / markdown filter** | Reject code fences, markdown headings/bold/bullets, added wrapping quotes, and meta-prefixes (`Corrected line:`, `Note:`, `تصحیح:`, `نوٹ:`) | `commentary_or_markdown` |
| 4 | **Multi-script digit preservation** | Exact ordered sequence equality of all `[0-9۰-۹٠-٩]+` tokens (no digit added, dropped, changed, or script-converted) | `digit_mismatch` |
| 5 | **Protected numeric identifiers** | Exact match of `PROTECTED_ID_RE` tokens: Urdu fees (`-/2000`, `2000/-`), dates/phones/ranges (`12-11-2026`, `8389-8400`, `05827-960006`), alphanumeric IDs (`F/1`, `21A`, `S.R.O-12`) | `identifier_mismatch` |
| 6 | **Foreign-script blocker** *(added in v2)* | Reject any newly introduced Unicode letter outside Arabic/Urdu (`0600–08FF`, presentation forms) and Latin (`0041–024F`) | `foreign_script` |
| 7 | **Normalised edit-distance cap** | Reject if `edit(norm(orig), norm(cand)) / max(1, len(norm(orig))) > edit_cap` (default `0.35`) | `edit_cap_exceeded` |
| 8 | **Fallback & audit trail** | Revert rejected/API-failed lines to `raw_ocr`; emit `raw_ocr`, `changed`, `guard_status`, `rejected_reason`, `needs_human_review` | `api_failed` / `rejected` |

---

## 6. Verification & Pre-Experiment Testing

Before running any large API batch, the implementation passed all automated and live sanity checks:
* **`scripts/test_eval_ocr.py`:** **15 / 15 passed** (confirmed unmodified official evaluator).
* **`scripts/test_llm_correction.py`:** **9 / 9 passed** (secret detection & redaction, Urdu eligibility, `±2` page-context ordering, multi-script digit/identifier preservation, malformed/multiline/commentary/edit-cap rejection, API-failure fallback, mocked end-to-end batch + cache resume + `eval_ocr.py` + `eval_llm_correction.py`, `--llm` vs. no-`--llm` integration, locked-split refusal).
* **Dry-run & Connectivity:** `--dry-run` verified `257` monitor lines → `200` eligible + `57` skipped; `--check-key` confirmed key detection without leaking secrets; `--test-api` confirmed `OK` reply.
* **5-Line Monitor Smoke Test** (`AJK_0102_p01_L02`, `AJK_0116_p02_L51`, `AJK_0121_p01_L05`, `AJK_0116_p02_L06`, `AJK_0144_p01_L33`):
  * **5 / 5 accepted**, 0 rejected, 0 API failures, 0.79 s/line latency.
  * **+8 char errors fixed / 0 introduced**; **+9 word errors fixed / 0 introduced**; 3 of 5 lines became exact matches (`اکیشن → ایجوکیشن`, `پرنسل → پرنسپل`, `پا لیسی → پالیسی`, `Oniine رول نمبرسلپس → Online رول نمبر سلپس`, `جیوٹی وی → جیو ٹی وی`).

---

## 7. Development Evaluation: Held-Out Monitor Set (257 Lines)

### 7.1 Metric Definitions
All metrics use unmodified `scripts/eval_ocr.py` with `normalise(full=True)`:
* **CER %:** Micro character edit distance `(S+D+I) / total_ref_chars × 100`.
* **CER_nosp %:** Micro character edit distance after stripping all spaces (`ref.replace(" ", "")`), isolating real letter errors from Urdu spacing conventions.
* **WER %:** Micro word edit distance over whitespace-split tokens.
* **NED:** Macro mean per-line normalized edit distance `edit(ref, pred) / max(len(ref), len(pred))`.
* **Exact %:** Percentage of lines with exact normalized match.
* **F/I (Fix-to-Introduce Ratio):** `total_errors_fixed / total_errors_introduced` across paired lines vs. baseline `c1s`.

### 7.2 Overall Monitor Results (All 257 Lines & Eligible 200 Urdu Lines)

#### All 257 Monitor Lines (`6 val pages`)
| System | CER % | CER_nosp % | WER % | NED | Exact % | Char Fixed/Intro (Net, F/I) | Word Fixed/Intro (Net, F/I) | Lines Word (I/=/W) |
|---|---:|---:|---:|---:|---:|---|---|---|
| `ft_run1_monitor` (`c0`, UTRNet only) | 11.37 | 10.56 | 31.88 | 0.150 | 26.85 (69) | — | — | — |
| `mon_route_c1s` (**plain OCR baseline**) | 11.04 | 10.21 | 30.99 | 0.205 | 24.51 (63) | baseline | baseline | — |
| `v1_raw` (`gemini-flash-lite-latest`, v1) | 10.87 | 10.38 | 26.13 | 0.205 | 29.18 (75) | 209 / 186 (+23, 1.12×) | 159 / 44 (+115, 3.61×) | 55 / 183 / 19 |
| `v1_guarded` (`gemini-flash-lite-latest`, v1) | 10.44 | 9.74 | 27.19 | 0.201 | 28.40 (73) | 135 / 53 (+82, 2.55×) | 112 / 22 (+90, 5.09×) | 40 / 203 / 14 |
| `v2_raw` (`gemini-3.5-flash-lite`, v2) | 10.26 | 9.72 | **24.14** | 0.203 | 29.18 (75) | 206 / 100 (+106, 2.06×) | 186 / 24 (+162, 7.75×) | 54 / 190 / 13 |
| **`v2_guarded` (`gemini-3.5-flash-lite`, v2)** | **10.31** | **9.61** | 26.43 | **0.199** | **29.18 (75)** | **136 / 37 (+99, 3.68×)** | **122 / 14 (+108, 8.71×)** | **40 / 208 / 9** |
| *`original_gold` (Eval A)* | *23.2* | *20.7* | *64.3* | *0.311* | *10.1* | — | — | — |

#### Eligible Urdu Lines Only (`n = 200`, excluding 57 skipped non-Urdu/empty lines)
| System | CER % | CER_nosp % | WER % | NED | Exact % |
|---|---:|---:|---:|---:|---:|
| `mon_route_c1s` (plain OCR) | 10.37 | 9.41 | 29.67 | 0.0973 | 27.00 (54/200) |
| `v1_guarded` | 9.75 | 8.93 | 25.75 | 0.0923 | 32.00 (64/200) |
| `v2_raw` | 9.57 | 8.91 | 22.62 | 0.0953 | 33.00 (66/200) |
| **`v2_guarded`** | **9.62** | **8.80** | **24.97** | **0.0899** | **33.00 (66/200)** |

* **Statistical Significance (`v2_guarded` vs. `c1s`, 200 eligible lines):**
  * Char sign test: **46 improved vs. 11 worsened** ($p = 3.31 \times 10^{-6}$); 95% paired bootstrap CI for CER delta: **`[-1.31%, -0.29%]`**.
  * Word sign test: **40 improved vs. 9 worsened** ($p = 9.26 \times 10^{-6}$); 95% paired bootstrap CI for WER delta: **`[-6.85%, -2.80%]`**.

### 7.3 Monitor Breakdown by Content Type, Capture Type & Page

| Slice | Lines | Plain `c1s` CER / WER / Exact | `v2_guarded` CER / WER / Exact | Word Fixed/Intro (F/I) |
|---|---:|---|---|---|
| `urdu_only` | 91 | 11.6% / 34.2% / 37.4% | **9.9% / 26.7% / 44.0%** | 62 / 5 (**12.40×**) |
| `urdu+digits` | 83 | 8.6% / 26.8% / 24.1% | **8.3% / 24.2% / 30.1%** | 32 / 4 (8.00×) |
| `urdu+latin` | 24 | 12.0% / 28.6% / 0.0% | **11.8% / 23.6% / 4.2%** | 28 / 5 (5.60×) |
| `digits_only` *(skipped)* | 56 | 48.2% / 91.1% / 14.3% | 48.2% / 91.1% / 14.3% | 0 / 0 *(untouched)* |
| `latin_only` *(skipped)* | 3 | 21.0% / 16.7% / 33.3% | 21.0% / 16.7% / 33.3% | 0 / 0 *(untouched)* |
| Capture: `photo` | 188 | 12.4% / 33.6% / 22.9% | **11.4% / 28.3% / 29.3%** | 111 / 8 (**13.88×**) |
| Capture: `scan` | 69 | **5.2%** / 19.4% / 29.0% | 5.4% / **18.2%** / 29.0% | 11 / 6 (1.83×) |

**Per-Page Pattern (Eligible Urdu Lines):**
* **Degraded/moderate photos saw the largest wins:** `AJK_0102_p01` (29.49% → **26.14%** CER, 72.19% → **58.28%** WER), `AJK_0116_p02` (9.77% → **9.13%** CER, 24.2% → **33.9%** Exact), `AJK_0144_p01` (4.10% → **3.56%** CER, 37.0% → **48.2%** Exact).
* **Ultra-clean pages (<5% CER) showed diminishing CER returns:** `AJK_0121_p01` (photo, 4.01% → 4.44% CER despite Exact jumping 32% → 40%) and `AJK_0416_p01` (scan, 4.80% → 5.18% CER despite WER dropping 18.1% → 16.4%) suffered from 1–2 Latin-acronym hallucinations each. `AJK_0478_p01` (scan, 3.61% CER) stayed flat on CER with slight WER improvement (14.89% → 14.36%).

### 7.4 Offline `edit_cap` Sensitivity Sweep (v2 Cache, 0 API Calls)

| `edit_cap` | Accepted | Rejected | CER % | CER_nosp % | WER % | NED | Exact % | Char F/I (Net) | Word F/I (Net) |
|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| 0.20 | 56 | 33 | 10.5 | 9.8 | 27.4 | 0.201 | 29.2 | 3.30× (+69) | 7.54× (+85) |
| 0.25 | 57 | 32 | 10.5 | 9.8 | 27.1 | 0.200 | 29.2 | 3.57× (+77) | 8.00× (+91) |
| 0.30 | 59 | 30 | 10.5 | 9.7 | 27.1 | 0.200 | 29.2 | 3.32× (+79) | 7.64× (+93) |
| **0.35** *(frozen default)* | 61 | 28 | 10.3 | 9.6 | 26.4 | 0.199 | 29.2 | 3.68× (+99) | 8.71× (+108) |
| **0.40** *(cleanest safety peak)* | **62** | **27** | **10.2** | **9.5** | **26.3** | **0.198** | **29.2** | **4.03× (+112)** | **9.00× (+112)** |
| 0.45 | 64 | 25 | 10.1 | 9.4 | 25.7 | 0.198 | 29.2 | 3.93× (+129) | 9.93× (+125) |
| 0.50 | 65 | 24 | 10.1 | 9.4 | 25.7 | 0.198 | 29.2 | 3.84× (+128) | 9.93× (+125) |
| 0.60 | 69 | 20 | 10.1 | 9.5 | 25.4 | 0.201 | 28.8 | 2.95× (+121) | 8.82× (+133) |
| 1.00 *(no cap)* | 71 | 18 | 10.2 | 9.6 | 25.4 | 0.202 | 28.8 | 2.61× (+113) | 8.82× (+133) |

**Boundary finding:** `0.35–0.40` is the clean safety boundary. Above `0.40`, domain hallucinations enter (`میرپور خاص` replacing `میرپور بغرض اشاعت بطور خبر` at ratio `0.415`); above `0.50`, fabrications escalate sharply (`بازاراں حویلی لکھاڑاں` for a deadline header, replacing a signature with `(مندرجہ بالا قواعد کے مطابق)`).

### 7.5 Monitor Guardrail Audit (`v2_raw` vs. `v2_guarded`)
Across 200 attempted Urdu lines: **61 accepted**, **111 unchanged**, **28 rejected** (`15` digit mismatches, `12` identifier mismatches, `13` edit-cap `>0.35`, `1` foreign script, `0` format violations), **0 API failures**.
* Auditing all 28 rejected lines against gold revealed **12 true character-level saves** (blocking 10× fee hallucination `2/7757 → 27,757` where gold was `2775/-`, fabricated dates `S7---25 → 07-01-2025` where gold was `01-8-25`, fabricated session `20-2227 → 2022-24` where gold was `27-2025`, and signature erasure).
* Guardrails cut newly introduced char errors by **63%** (`100 → 37`) and word errors by **42%** (`24 → 14`).

---

## 8. Locked Test-Set Generalization Evaluation (265 Lines / 204 Urdu)

To verify that monitor improvements generalize without overfitting, the **frozen `v2_guarded` config** (`gemini-3.5-flash-lite`, `edit_cap=0.35`, zero code/prompt edits) was evaluated on a stratified sample of the locked `test` split (`results/ocr/final_ft_c1s_test.tsv`, which totals 2,495 lines / 1,880 Urdu lines across 49 pages: `46.3%` photo / `53.7%` scan).

### 8.1 Stratified Whole-Page Sampling Protocol
Using `seed=42` blind to ground truth and OCR error rates, 5 complete test pages were sampled (`results/ocr/test_sample200_c1s.tsv`) to preserve full `±2` page-neighbor context and match the full `test` split's photo/scan balance:
* **Pages sampled (5):** `AJK_0049_p02` (photo, 82 total / 54 Urdu), `AJK_0059_p01` (photo, 38 / 37), `AJK_0134_p01` (scan, 38 / 26), `AJK_0187_p02` (scan, 66 / 63), `AJK_0330_p01` (scan, 41 / 24).
* **Totals:** **265 lines** (`120` photo / `145` scan), **204 eligible Urdu lines** (`91` photo [`44.6%`] / `113` scan [`55.4%`]), **61 skipped** non-Urdu/empty lines.
* **Execution:** **204 / 204 API calls succeeded (`0` failures)**, `0.68 s/line` avg latency (`138.6 s` total API time).

### 8.2 Overall Test-Sample Metrics

#### All 265 Test Sample Lines
| System | Lines | CER % | CER_nosp % | WER % | NED | Exact % | Char Fixed/Intro (Net, F/I) | Word Fixed/Intro (Net, F/I) | Lines Word (I/=/W) |
|---|---:|---:|---:|---:|---:|---:|---|---|---|
| `test_sample200_c1s` (**plain OCR**) | 265 | 7.9 | 6.5 | 30.7 | 0.167 | 19.6 | baseline | baseline | — |
| `v2_raw` (unguarded) | 265 | 7.1 | 6.0 | **25.2** | 0.162 | **25.3** | 208 / 76 (+132, 2.74×) | 198 / 23 (+175, 8.61×) | 90 / 159 / 16 |
| **`v2_guarded` (frozen)** | **265** | **7.1** | **5.9** | 26.0 | **0.162** | 24.2 | **179 / 50 (+129, 3.58×)** | **167 / 18 (+149, 9.28×)** | **75 / 177 / 13** |
| *`original_gold` (Eval A)* | *265* | *17.4* | *15.3* | *58.1* | *0.178* | *21.5* | — | — | — |

#### Eligible Urdu Lines Only (`n = 204`)
| System | CER % | CER_nosp % | WER % | NED | Exact % |
|---|---:|---:|---:|---:|---:|
| Plain OCR (`c1s`) | 7.42 | 5.96 | 29.72 | 0.0682 | 18.14 (37/204) |
| `v2_raw` | 6.68 | 5.44 | 24.08 | 0.0609 | 25.49 (52/204) |
| **`v2_guarded`** | **6.69** | **5.41** | **24.92** | **0.0612** | **24.02 (49/204)** |

* **Statistical Significance (`v2_guarded` vs. `c1s`, 204 eligible lines):**
  * **Char sign test:** **78 improved vs. 22 worsened** ($p = 1.59 \times 10^{-8}$); 95% paired bootstrap CI for CER delta: **`[-1.04%, -0.41%]`**.
  * **Word sign test:** **75 improved vs. 13 worsened** ($p = 9.33 \times 10^{-12}$); 95% paired bootstrap CI for WER delta: **`[-6.10%, -3.53%]`**.

### 8.3 Test Breakdown by Page, Capture Type & Content Type

#### Per-Page Results (Eligible Urdu Lines — 5/5 Pages Improved WER, 0/5 Regressed CER)
| Page | Type | Eligible | Plain `c1s` CER / WER | `v2_guarded` CER / WER | Exact (`c1s → v2_g`) |
|---|---|---:|---|---|---:|
| `AJK_0049_p02` | photo | 54 | 5.85% / 27.80% | **4.58% / 21.14%** | 11.1% → **18.5%** |
| `AJK_0059_p01` | photo | 37 | 6.99% / 27.82% | **6.04% / 20.82%** | 5.4% → **16.2%** |
| `AJK_0187_p02` | scan | 63 | 10.23% / 34.89% | **9.84% / 32.00%** | 17.5% → **22.2%** |
| `AJK_0134_p01` | scan | 26 | 6.98% / 31.71% | 6.98% / **30.31%** | 26.9% → **30.8%** |
| `AJK_0330_p01` | scan | 24 | 4.33% / 20.20% | 4.33% / **18.72%** | 45.8% → 45.8% |

#### Capture Type & Content Type (`c1s → v2_guarded`)
| Slice | Lines | Plain `c1s` CER / WER / Exact | `v2_guarded` CER / WER / Exact | Word Fixed/Intro (F/I) |
|---|---:|---|---|---|
| Capture: `photo` | 120 | 6.6% / 28.6% / 15.8% | **5.5% / 21.9% / 22.5%** | 126 / 10 (**12.60×**) |
| Capture: `scan` | 145 | 9.2% / 33.4% / 22.8% | **9.0% / 31.0% / 25.5%** | 41 / 8 (**5.12×**) |
| `urdu_only` | 89 | 4.0% / 25.8% / 34.8% | **2.9% / 19.8% / 40.4%** | 78 / 9 (8.67×) |
| `urdu+digits` | 72 | 9.0% / 33.4% / 5.6% | **8.6% / 28.8% / 15.3%** | 59 / 6 (**9.83×**) |
| `urdu+latin` | 42 | 9.9% / 30.1% / 4.8% | **9.1% / 26.7% / 4.8%** | 30 / 3 (**10.00×**) |
| `digits_only` *(skipped)* | 50 | 47.8% / 92.3% / 12.0% | 47.8% / 92.3% / 12.0% | 0 / 0 *(untouched)* |
| `latin_only` *(skipped)* | 12 | 14.6% / 29.4% / 75.0% | 14.6% / 29.4% / 75.0% | 0 / 0 *(untouched)* |

### 8.4 Qualitative Highlights & Guardrail Catches on Test

**Representative Accepted Wins:**
* `AJK_0049_p02_L17` (**exact match**, +6w / +5c):
  * Plain OCR: `دوسرے بورڈز کی علاقانی ددود سے آنے والے طلبہ/ طالبات کی آن لاذن رجسٹرپشن۔`
  * Gemini v2: `دوسرے بورڈز کی علاقائی حدود سے آنے والے طلبہ/طالبات کی آن لائن رجسٹریشن۔`
* `AJK_0049_p02_L62` (+5w / +11c):
  * Plain OCR: `یرائیویٹ سیکرٹری ہمراہ جناب سیکر ٹری (ہائیر ایموکیشن /یمنلر ی وسیکینڈری ایجوکیشن)آ زادحکومت ریاست جموں وکشمیر مطفرآہاد۔`
  * Gemini v2: `پرائیویٹ سیکرٹری ہمراہ جناب سیکرٹری (ہائیر ایجوکیشن /ایلیمینٹری وسیکینڈری ایجوکیشن) آزادحکومت ریاست جموں وکشمیر مظفرآباد۔`
* `AJK_0059_p01_L16` (+6w / +5c):
  * Plain OCR: `ال اقل کے امتحان کے اختتام کے فورابعدامتحانی مراکز میں اسی امتحانی عملہ کی زیر نگرانی لیے جائیں کے...`
  * Gemini v2: `سال اول کے امتحان کے اختتام کے فورا بعد امتحانی مراکز میں اسی امتحانی عملہ کی زیر نگرانی لیے جائیں گے...`

**High-Risk Hallucinations Blocked by Guardrails (24 rejected: 20 digit, 15 identifier, 4 format/commentary, 0 edit-cap):**
* **Arithmetic fee corruption** (`AJK_0049_p02_L21`): OCR misread `2775` as `7755`, so Gemini recomputed `7755 + 2075` and corrupted the **correct** total `-/4850` into a **wrong `-/9850`** — blocked by `digit_mismatch`.
* **Doubled urgent fee** (`AJK_0049_p02_L38`): Gemini changed urgent fee `/ 2000` into `4000/-` — blocked.
* **Wrong academic session & fabricated phone** (`AJK_0049_p02_L10`, `AJK_0134_p01_L10`): Gemini changed `20-2025` → `2020-2025` (gold `2025-27`) and turned `055557-9-9-0011` into `055-9290011` — both blocked.

---

## 9. Error Analysis, Known Limitations & Improvement Roadmap

### 9.1 Concrete Failure Modes Observed Across Monitor & Test
1. **Garbled Latin acronyms inside Urdu lines (top unguarded semantic regression):**
   * On monitor: `R ریڈیو → ریڈیو پاکستان` (gold `FM ریڈیو`), `FO O → پی آئی او` (gold `90 FM`), `Uaal → ارسال` (gold `Upload`), `ال نیوز → اے آر وائی` (gold `JK نیوز`).
   * On test: `Wwu.sses.t پر aaal ... aaeie))` (gold `www.ajkbise.net پر Upload ... (Revised)`) → `Www.bisess.pk پر اپ لوڈ ... آن لائن` (`AJK_0134_p01_L08`).
2. **Validator false positive on Urdu `نوٹ:` lines:**
   * `COMMENTARY_PREFIX_RE` in `llm_correction/validator.py` matches `^\s*نوٹ\s*:` to reject LLM meta-notes, which accidentally rejected 2 real official notice lines starting with `نوٹ:` on test (`AJK_0059_p01_L19` and `AJK_0134_p01_L11`). Fix: only flag `نوٹ:` when the raw OCR did *not* already begin with `نوٹ` / `آنوٹ`.
3. **All-or-nothing rejection on digit lines:**
   * Several lines with valid multi-word Urdu fixes were completely discarded because Gemini also touched a single digit token (`15` monitor lines, `20` test lines).
4. **Untouched non-Urdu error pool (`digits_only` ~48% CER):**
   * Isolated short numeric cells (serial numbers, dates, fees) remain bypassed by design in Stage 5 and represent a major share of total pipeline CER and NED.

### 9.2 Prioritized Improvement Roadmap

| Priority | Improvement | Effort | Expected / Verified Impact |
|---|---|---|---|
| **P0** | **Fix `نوٹ:` prefix rule + Latin-token preservation guardrail** in `validator.py` | Low (0 API calls) | Eliminates `نوٹ:` false rejections and blocks Latin-to-Urdu entity hallucinations (`R → ریڈیو پاکستان`, `FO O → پی آئی او`, `Uaal → ارسال`); verified `-0.19` CER on monitor offline when paired with `edit_cap=0.40`. |
| **P1** | **Mask digits & protected IDs (`<NUM_0>`, `<ID_0>`) before prompting, restore after** | Low–Medium | Structurally prevents digit tampering while rescuing valid Urdu fixes currently discarded by whole-line `digit_mismatch` rejections. |
| **P2** | **Selective Multimodal (Image + OCR) Fallback on Flagged / Latin / Digit Lines** | Medium | Highest ceiling: send cropped line images + OCR draft to Gemini Vision *only* on the ~12% rejected lines (`needs_human_review=1`), `urdu+latin` lines, and `digits_only` lines so Gemini can read `FM`, `JK`, `Upload`, `2775/-`, and `2025-27` directly from pixels. |
| **P3** | **CTC Confidence Gating** | Medium | Skip text-only LLM calls on already high-confidence clean-scan lines to cut API cost/latency and eliminate ultra-clean-scan over-editing. |
| **P4** | **Upstream UTRNet Fine-Tuning (Photo Degradation + Tight Digit Crops)** | High | Directly targets the remaining 5–6% character deletion floor on blurry/glare mobile photos and short numeric cells. |

*(Note on OCR routing: On the 257-line monitor set, switching `c1s → c5s` (`route_ft_tesseract.py` + `serial_dash_rule.py`) improved monitor `v2_guarded` CER `10.31% → 9.96%` and Exact `29.2% → 38.5%`, because monitor `digits_only` favored UTRNet. However, on the full 2,495-line `test` split, `c1s` beats `c5` (`8.2%` vs. `8.5%` CER, `33.3%` vs. `27.9%` Exact) due to cleaner printed numeric tables in `test` — so `c1s` remains the right default base for `test`.)*

---

## 10. Reproducibility & Artifact Reference

### 10.1 Exact CLI Commands

```powershell
# 1. Automated verification suite
.\.venv\Scripts\python.exe scripts/test_eval_ocr.py
.\.venv\Scripts\python.exe scripts/test_llm_correction.py

# 2. API key & connectivity check
.\.venv\Scripts\python.exe scripts/run_llm_correction.py --check-key
.\.venv\Scripts\python.exe scripts/run_llm_correction.py --test-api --llm-model gemini-3.5-flash-lite

# 3. Monitor benchmark (257 lines / 200 Urdu)
.\.venv\Scripts\python.exe scripts/run_llm_correction.py `
  --llm-model gemini-3.5-flash-lite --edit-cap 0.35 --min-delay-s 0.4 `
  --out-raw results/ocr/mon_c1s_llm_gemini_v2_raw.tsv `
  --out-guarded results/ocr/mon_c1s_llm_gemini_v2_guarded.tsv `
  --config-out results/ocr/mon_c1s_llm_gemini_v2.config.json

# 4. Test-set stratified sample benchmark (265 lines / 204 Urdu, frozen v2_guarded)
.\.venv\Scripts\python.exe scripts/run_llm_correction.py `
  --input results/ocr/test_sample200_c1s.tsv `
  --llm-model gemini-3.5-flash-lite --edit-cap 0.35 --min-delay-s 0.6 --retries 4 `
  --allow-test-splits `
  --cache build/llm_cache/test_sample200_c1s_gemini-3.5-flash-lite.jsonl `
  --out-raw results/ocr/test_sample200_c1s_llm_gemini_v2_raw.tsv `
  --out-guarded results/ocr/test_sample200_c1s_llm_gemini_v2_guarded.tsv `
  --config-out results/ocr/test_sample200_c1s_llm_gemini_v2.config.json

# 5. Official scoring & paired audit
.\.venv\Scripts\python.exe scripts/eval_ocr.py `
  results/ocr/test_sample200_c1s.tsv `
  results/ocr/test_sample200_c1s_llm_gemini_v2_raw.tsv `
  results/ocr/test_sample200_c1s_llm_gemini_v2_guarded.tsv `
  --verified data/annotations/verified_lines.tsv `
  --out results/ocr/test_sample200_c1s_llm_gemini_v2_eval.report.md

.\.venv\Scripts\python.exe scripts/eval_llm_correction.py `
  --baseline results/ocr/test_sample200_c1s.tsv `
  --raw results/ocr/test_sample200_c1s_llm_gemini_v2_raw.tsv `
  --guarded results/ocr/test_sample200_c1s_llm_gemini_v2_guarded.tsv `
  --cache build/llm_cache/test_sample200_c1s_gemini-3.5-flash-lite.jsonl `
  --out results/ocr/test_sample200_c1s_llm_gemini_v2_audit.report.md

# 6. Single-page end-to-end OCR demo with optional Gemini correction
.\.venv-utrnet\Scripts\python.exe scripts/ocr_image.py data/interim/images/AJK_0075_p01.png `
  --out-dir results/single/demo_with_llm --llm --llm-model gemini-3.5-flash-lite
```

### 10.2 Generated Result Artifacts
* **Monitor v1:** `results/ocr/mon_c1s_llm_gemini_{raw,guarded}.tsv`, `mon_c1s_llm_gemini.config.json`, `mon_c1s_llm_gemini_{eval,audit}.report.md`, `mon_c1s_llm_gemini_audit.summary.json`
* **Monitor v2:** `results/ocr/mon_c1s_llm_gemini_v2_{raw,guarded}.tsv`, `mon_c1s_llm_gemini_v2.config.json`, `mon_c1s_llm_gemini_v2_{eval,audit}.report.md`, `mon_c1s_llm_gemini_v2_audit.summary.json`
* **Test Sample v2:** `results/ocr/test_sample200_c1s.tsv`, `results/ocr/test_sample200_c1s_llm_gemini_v2_{raw,guarded}.tsv`, `test_sample200_c1s_llm_gemini_v2.config.json`, `test_sample200_c1s_llm_gemini_v2_{eval,audit}.report.md`, `test_sample200_c1s_llm_gemini_v2_audit.summary.json`
* **Resumable Caches (git-ignored):** `build/llm_cache/mon_c1s_gemini_gemini-flash-lite-latest.jsonl`, `build/llm_cache/mon_c1s_gemini_gemini-3.5-flash-lite.jsonl`, `build/llm_cache/test_sample200_c1s_gemini-3.5-flash-lite.jsonl`
