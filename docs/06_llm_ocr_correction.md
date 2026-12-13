# Gemini API-Based OCR Error Correction (`llm_correction/`)

**Branch:** `llm-error-correction`  
**Status:** Full 257-line held-out monitor experiments completed for v1 (`gemini-flash-lite-latest`) and v2 (`gemini-3.5-flash-lite` + tightened prompt + `foreign_script` guardrail). **Best guarded configuration (`v2_guarded`) reduced monitor CER `11.0% → 10.3%`, `CER_nosp` `10.2% → 9.6%`, WER `31.0% → 26.5%` (−4.5 pts), and exact match `24.5% → 29.2%` (+4.7 pts), fixing 121 word errors while introducing only 14 (8.64× fix-to-break ratio; 12.40× on `urdu_only`).** Locked splits (`test`, `test_unseen`) remain untouched.

---

## 1. Overview & Architecture

To avoid local LLM RAM/CPU overhead (no Ollama, no local Transformers weights, no GPU needed), Phase 13 uses the **official Google Gemini API** via the supported `google-genai` Python SDK.

Gemini runs strictly as an optional **Stage 5** post-OCR corrector after the existing pipeline:

1. Image preprocessing
2. Document and line detection
3. Fine-tuned UTRNet-Large + Tesseract 5 hybrid OCR (`combine_ocr.py`, rules A + B)
4. Serial-dash postprocessing (`serial_dash_rule.py`)
5. **Optional Gemini OCR error correction (`--llm`)**
6. Downstream structured field extraction

Without `--llm`, existing OCR scripts behave **identically** to before. With `--llm`, validated corrected text is passed forward while original OCR predictions remain preserved side-by-side (`raw_ocr` + `*_ocr_raw.txt` + raw/guarded TSVs).

### Package Layout
| File | Role |
|---|---|
| `llm_correction/prompts.py` | Strict Urdu Nastaliq OCR-correction system prompt, ±2 read-only neighbor context builder, prompt SHA-256 hash |
| `llm_correction/gemini_client.py` | Official `google-genai` SDK client, secure key loading (`GEMINI_API_KEY` / `.gemini_keys`), secret redaction, timeout, retry, 429 rate-limit backoff & key rotation |
| `llm_correction/validator.py` | All 8 safeguards: Urdu eligibility filter, digit-sequence preservation (ASCII/Urdu/Arabic-Indic), protected date/ref/SRO/amount check, single-line, non-empty/malformed, commentary/markdown rejection, configurable edit-distance cap (`0.35`), fallback + human-review flag |
| `llm_correction/corrector.py` | Reusable `GeminiOCRCorrector` for single lines and page-level line sequences |
| `llm_correction/batch.py` | Resumable per-line JSONL batch runner (`build/llm_cache/`), strict locked-split protection, raw & guarded TSV output + config JSON |
| `scripts/run_llm_correction.py` | CLI entry point (`--check-key`, `--test-api`, `--dry-run`, `--limit`, `--crops`, `--llm-model`) |
| `scripts/eval_llm_correction.py` | Paired evaluator vs. baseline `c1s` using `eval_ocr.py` unmodified (CER, `CER_nosp`, WER, NED, exact %, char/word fixed vs. introduced, violation rates, API failures, latency, content/capture breakdowns) |
| `scripts/ocr_image.py` | Single-page OCR demo updated with optional `--llm`, `--llm-model`, `--llm-edit-cap` flags |
| `scripts/test_llm_correction.py` | 9 automated unit & integration checks |

---

## 2. Gemini Model & Dependencies

- **Default model:** `gemini-flash-lite-latest` (override anytime with `--llm-model <model_name>`)
- **Decoding:** `temperature=0.0`, `top_p=1.0`
- **Python SDK dependency:** `google-genai` (added to `requirements.txt`):
  ```powershell
  .\.venv\Scripts\python.exe -m pip install google-genai
  ```

---

## 3. API Key Setup (Never Committed, Never Logged)

`.gemini_keys` is listed in `.gitignore` (line 465). Provide your Gemini API key using **either** method:

- **Option A — Environment variable (current PowerShell session):**
  ```powershell
  $env:GEMINI_API_KEY = Read-Host "Enter GEMINI_API_KEY"
  ```
- **Option B — Git-ignored `.gemini_keys` file in the repo root (one key per line; optional 2nd line acts as rate-limit fallback key):**
  Create `.gemini_keys` locally in the repository root (never commit it, never paste it into chat).

Verify detection without exposing the secret:
```powershell
.\.venv\Scripts\python.exe scripts/run_llm_correction.py --check-key
.\.venv\Scripts\python.exe scripts/run_llm_correction.py --test-api
```

---

## 4. Safety Guardrails

Every Gemini response is validated before entering the guarded output:
1. **Digit-sequence preservation:** Exact ordered match of all digit tokens across ASCII (`0-9`), Urdu (`۰-۹`), and Arabic-Indic (`٠-٩`) scripts — no digit added, dropped, altered, or script-converted.
2. **Protected numeric identifiers:** Dates (`12-11-2026`), fee notations (`-/2000`), reference/SRO ranges (`8389-8400`, `21A`, `F/1`), and phone numbers must remain intact with their separators.
3. **Empty / malformed response rejection** (`empty_output`, `malformed_response`).
4. **Single-line validation** (`multiline_output` rejected when 1 line was requested).
5. **Commentary / markdown / added quote-wrap rejection** (`commentary_or_markdown`).
6. **Configurable edit-distance safety cap** (`--edit-cap`, default `0.35` on `eval_ocr.normalise` text).
7. **Automatic fallback** to the original OCR line on any validation failure or API error.
8. **Explicit audit logging:** `raw_ocr`, `changed`, `guard_status` (`accepted`, `unchanged`, `rejected`, `skipped_empty`, `skipped_no_urdu`, `api_failed`), `rejected_reason`, and `needs_human_review`.

Empty lines and lines without Urdu letters (`eval_ocr.URDU_LETTER`) are skipped without calling the API.

---

## 5. Phase 13 Experimental Restrictions

- **Development dataset:** **ONLY** the 257 held-out monitoring lines (`results/ocr/mon_route_c1s.tsv`: 200 eligible Urdu lines + 57 skipped non-Urdu lines across 6 `val` pages).
- **Locked splits (strictly forbidden during development):** The other 817 `val` training lines, all 2,495 `test` lines, and all 818/823 `test_unseen` FBR lines (`llm_correction/batch.py` refuses locked splits and >257 rows by default).
- **Zero ground-truth leakage:** `verified_lines.tsv` is never read by the correction module; only OCR predictions (and read-only ±2 neighbor OCR lines) are sent to Gemini.

---

## 6. Commands

### Single-Page OCR (`scripts/ocr_image.py`)
```powershell
# Without Gemini (exact existing behavior, zero API calls):
.\.venv-utrnet\Scripts\python.exe scripts/ocr_image.py data/interim/images/AJK_0075_p01.png --out-dir results/single/demo_no_llm

# With optional Gemini OCR error correction:
.\.venv-utrnet\Scripts\python.exe scripts/ocr_image.py data/interim/images/AJK_0075_p01.png --out-dir results/single/demo_with_llm --llm --llm-model gemini-flash-lite-latest
```

### Batch Monitoring Experiment & Evaluation
```powershell
# 1. Verify API key & connectivity
.\.venv\Scripts\python.exe scripts/run_llm_correction.py --check-key
.\.venv\Scripts\python.exe scripts/run_llm_correction.py --test-api

# 2. Small permitted smoke test (5 monitor lines, saved to build/llm_cache/)
.\.venv\Scripts\python.exe scripts/run_llm_correction.py `
  --limit 5 `
  --out-raw build/llm_cache/smoke_gemini_raw.tsv `
  --out-guarded build/llm_cache/smoke_gemini_guarded.tsv `
  --config-out build/llm_cache/smoke_gemini.config.json

# 3. Full 257-line monitoring run (ONLY after approval)
.\.venv\Scripts\python.exe scripts/run_llm_correction.py --llm-model gemini-flash-lite-latest

# 4. Official scoring with unmodified eval_ocr.py
.\.venv\Scripts\python.exe scripts/eval_ocr.py `
  results/ocr/mon_route_c1s.tsv `
  results/ocr/mon_c1s_llm_gemini_raw.tsv `
  results/ocr/mon_c1s_llm_gemini_guarded.tsv `
  --verified data/annotations/verified_lines.tsv `
  --out results/ocr/mon_c1s_llm_gemini_eval.report.md

# 5. Paired fixed-vs-introduced, guardrail & latency audit
.\.venv\Scripts\python.exe scripts/eval_llm_correction.py `
  --baseline results/ocr/mon_route_c1s.tsv `
  --raw results/ocr/mon_c1s_llm_gemini_raw.tsv `
  --guarded results/ocr/mon_c1s_llm_gemini_guarded.tsv `
  --cache build/llm_cache/mon_c1s_gemini_gemini-flash-lite-latest.jsonl `
  --out results/ocr/mon_c1s_llm_gemini_audit.report.md
```

---

## 7. Verification Status

- `scripts/test_eval_ocr.py`: **15 / 15 passed**
- `scripts/test_llm_correction.py`: **9 / 9 passed** (key detection & secret redaction, Urdu eligibility, ±2 page context, multi-script digit & identifier preservation, malformed/multiline/commentary/edit-cap rejection, API failure fallback, mock end-to-end batch + cache resume + `eval_ocr.py` + `eval_llm_correction.py`, `--llm` vs. no-`--llm` integration, locked-split guard)
- `scripts/run_llm_correction.py --dry-run`: **Passed** (`257` lines across `6` pages → `200` eligible Urdu lines, `57` skipped)
- `scripts/run_llm_correction.py --check-key`: **Passed** (`found=True`, `source=file:.env`, `count=1`; no secret printed)
- `scripts/run_llm_correction.py --test-api`: **Passed** (`model=gemini-flash-lite-latest`, `api_version=v1beta`, `latency=1.16s`, reply `'OK'`)
- **5-line permitted monitor smoke test** (`AJK_0102_p01_L02`, `AJK_0116_p02_L51`, `AJK_0121_p01_L05`, `AJK_0116_p02_L06`, `AJK_0144_p01_L33` from `results/ocr/mon_route_c1s.tsv`):
  - **5 / 5 accepted**, **0 rejected**, **0 API failures**, **0 digit/format violations**, avg latency **0.79 s/line** (3.96 s total)
  - Guarded vs. verified gold: **8 char errors fixed, 0 introduced (net +8)**; **9 word errors fixed, 0 introduced (net +9)**; **3 of 5 lines became exact matches**
  - Fixed: `اکیشن → ایجوکیشن`, `پرنسل → پرنسپل` (`20۔` preserved), `پا لیسی → پالیسی` (`2026ء` preserved), `Oniine رول نمبرسلپس → Online رول نمبر سلپس`, `جیوٹی وی → جیو ٹی وی`
- **Full 257-line monitor experiment (`results/ocr/mon_route_c1s.tsv`, 200 eligible Urdu lines + 57 skipped non-Urdu lines; `gemini-flash-lite-latest`, `temperature=0.0`, `edit_cap=0.35`, `--min-delay-s 0.4`):**
  - Reports: `results/ocr/mon_c1s_llm_gemini_eval.report.md` (unmodified `eval_ocr.py`) and `results/ocr/mon_c1s_llm_gemini_audit.report.md` (`eval_llm_correction.py`).
  - Config: `results/ocr/mon_c1s_llm_gemini.config.json`; Cache: `build/llm_cache/mon_c1s_gemini_gemini-flash-lite-latest.jsonl` (git-ignored).

### 7.1 Overall Verified Monitor Results (257 Held-Out Lines: v1 vs. v2)

| System | Lines | CER % | CER_nosp % | WER % | NED | Exact % | Char Fixed / Intro (Net, F/I) | Word Fixed / Intro (Net, F/I) | Lines Word (I/=/W) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `mon_route_c1s` (baseline) | 257 | 11.0 | 10.2 | 31.0 | 0.205 | 24.5 | — | — | — |
| `v1_raw` (`gemini-flash-lite-latest`, v1 prompt) | 257 | 10.9 | 10.4 | 26.1 | 0.205 | 29.2 | 209 / 186 (+23, 1.12×) | 159 / 44 (+115, 3.61×) | 55 / 183 / 19 |
| `v1_guarded` (`gemini-flash-lite-latest`, v1 prompt) | 257 | 10.4 | 9.7 | 27.2 | 0.201 | 28.4 | 135 / 53 (+82, 2.55×) | 112 / 22 (+90, 5.09×) | 40 / 203 / 14 |
| `v2_raw` (`gemini-3.5-flash-lite`, v2 prompt, 200/200 ok) | 257 | 10.3 | 9.7 | 24.1 | 0.203 | 29.2 | 206 / 100 (+106, 2.06×) | 186 / 24 (+162, 7.75×) | 54 / 190 / 13 |
| **`v2_guarded` (`gemini-3.5-flash-lite`, v2 + `foreign_script`, `edit_cap=0.35`, 200/200 ok)** | **257** | **10.3** | **9.6** | **26.4** | **0.199** | **29.2** | **136 / 37 (+99, 3.68×)** | **122 / 14 (+108, 8.71×)** | **40 / 208 / 9** |
| *`original_gold` (Eval A)* | *257* | *23.2* | *20.7* | *64.3* | *0.311* | *10.1* | — | — | — |

*(Note: `gemini-2.5-flash` returned `404` deprecated for new keys; `gemini-3.5-flash` hit a strict 20 requests/day free-tier cap after 19 lines and was aborted via `max_consecutive_failures=10`.)*

### 7.2 Content-Type & Capture-Type Breakdown (`baseline_c1s` → `v2_guarded`, 200/200 ok)

| Group | Lines | CER % | CER_nosp % | WER % | Exact % | Word Fixed / Intro (F/I) |
|---|---:|---:|---:|---:|---:|---:|
| `urdu_only` | 91 | 11.6 → **9.9** | 10.6 → **9.0** | 34.2 → **26.7** | 37.4 → **44.0** | 62 / 5 (**12.40×**) |
| `urdu+digits` | 83 | 8.6 → **8.3** | 7.2 → **7.1** | 26.8 → **24.2** | 24.1 → **30.1** | 32 / 4 (8.00×) |
| `urdu+latin` | 24 | 12.0 → **11.8** | 11.9 → 11.9 | 28.6 → **23.6** | 0.0 → **4.2** | 28 / 5 (5.60×) |
| `digits_only` | 56 | 48.2 → 48.2 | 46.5 → 46.5 | 91.1 → 91.1 | 14.3 → 14.3 | 0 / 0 *(untouched)* |
| `latin_only` | 3 | 21.0 → 21.0 | 23.1 → 23.1 | 16.7 → 16.7 | 33.3 → 33.3 | 0 / 0 *(untouched)* |
| Capture: `photo` | 188 | 12.4 → **11.4** | 11.4 → **10.6** | 33.6 → **28.3** | 22.9 → **29.3** | 111 / 8 (**13.88×**) |
| Capture: `scan` | 69 | 5.2 → 5.4 | 5.1 → 5.2 | 19.4 → **18.2** | 29.0 → 29.0 | 11 / 6 (1.83×) |

### 7.3 Safeguards, API Failures & Latency (200 Attempted Urdu Lines, `v2_guarded`)
- **Outcomes (after resuming the 7 initial HTTP-429 lines with `--min-delay-s 2.5`):** `61` accepted edits, `111` unchanged, `28` rejected by guardrails, **`0` API failures (`200/200` ok)**, `57` skipped (3 empty + 54 non-Urdu), `28` flagged for `needs_human_review`.
- **Violations caught before guarded output:** `15` digit violations (`7.5%`), `12` protected-identifier violations, `13` edit-cap (`> 0.35`) rejections, `0` format violations (`0.0%`), `0` foreign-script leaks.
- **v1 → v2 improvement:** Tightening the prompt + adding `foreign_script` cut newly introduced character errors from `53 → 37` (−30%) and introduced word errors from `22 → 14` (−36%), lifting the word fix-to-break ratio from `5.09×` → **`8.71×`** (`12.40×` on `urdu_only`, `13.88×` on `photo`), and eliminated the worst v1 spacing regression (`اے۔ پی۔ پی۔` → `اے ۔ پی ۔ پی ۔`).
- **Average API latency:** **0.65 s/line** (129.3 s total successful API time across 200 lines; resuming the 7 rate-limited lines via cache took 18 s).
- **Reports:** `results/ocr/mon_c1s_llm_gemini_v2_eval.report.md` (unmodified `eval_ocr.py --verified`) and `results/ocr/mon_c1s_llm_gemini_v2_audit.report.md` (`eval_llm_correction.py`).

### 7.4 Offline `edit_cap` Sensitivity Sweep (v2 Cache, 0 API Calls)

Evaluated offline across the 200/200 cached `gemini-3.5-flash-lite` responses using `llm_correction.validator.validate_correction`:

| `edit_cap` | Accepted | Rejected | CER % | CER_nosp % | WER % | NED | Exact % | Char F/I (Net, Ratio) | Word F/I (Net, Ratio) | Lines Word (I/=/W) |
|---:|---:|---:|---:|---:|---:|---:|---:|---|---|---|
| 0.20 | 56 | 33 | 10.5 | 9.8 | 27.4 | 0.201 | 29.2 | +99/−30 (+69, 3.30×) | +98/−13 (+85, 7.54×) | 36 / 213 / 8 |
| 0.25 | 57 | 32 | 10.5 | 9.8 | 27.1 | 0.200 | 29.2 | +107/−30 (+77, 3.57×) | +104/−13 (+91, 8.00×) | 37 / 212 / 8 |
| 0.30 | 59 | 30 | 10.5 | 9.7 | 27.1 | 0.200 | 29.2 | +113/−34 (+79, 3.32×) | +107/−14 (+93, 7.64×) | 38 / 210 / 9 |
| 0.35 *(current default)* | 61 | 28 | 10.3 | 9.6 | 26.4 | 0.199 | 29.2 | +136/−37 (+99, 3.68×) | +122/−14 (+108, 8.71×) | 40 / 208 / 9 |
| **0.40** *(cleanest safety peak)* | **62** | **27** | **10.2** | **9.5** | **26.3** | **0.198** | **29.2** | **+149/−37 (+112, 4.03×)** | **+126/−14 (+112, 9.00×)** | **41 / 207 / 9** |
| 0.45 | 64 | 25 | 10.1 | 9.4 | 25.7 | 0.198 | 29.2 | +173/−44 (+129, 3.93×) | +139/−14 (+125, 9.93×) | 43 / 205 / 9 |
| 0.50 | 65 | 24 | 10.1 | 9.4 | 25.7 | 0.198 | 29.2 | +173/−45 (+128, 3.84×) | +139/−14 (+125, 9.93×) | 43 / 205 / 9 |
| 0.60 | 69 | 20 | 10.1 | 9.5 | 25.4 | 0.201 | 28.8 | +183/−62 (+121, 2.95×) | +150/−17 (+133, 8.82×) | 45 / 201 / 11 |
| 1.00 *(no cap)* | 71 | 18 | 10.2 | 9.6 | 25.4 | 0.202 | 28.8 | +183/−70 (+113, 2.61×) | +150/−17 (+133, 8.82×) | 45 / 201 / 11 |

- **Why `0.35–0.40` is the clean boundary:**
  - `0.35 → 0.40` unlocks 1 line (`AJK_0102_p01_L37`, ratio `0.379`, `−13` chars / `−4` words) with **zero added errors**, peaking character F/I at **`4.03×`** (`+149/−37`) and word F/I at **`9.00×`** (`+126/−14`).
  - Above `0.40`, domain hallucinations begin: `(0.40, 0.45]` rescues `AJK_0102_p01_L33` (`−24` chars / `−11` words) but also admits `AJK_0102_p01_L44` (`ratio=0.415`), which hallucinates `میرپور خاص` (Mirpur Khas) in place of `میرپور بغرض اشاعت بطور خبر` (`+7` chars).
  - Above `0.50`, hallucinations escalate sharply (`بازاراں حویلی لکھاڑاں` for a deadline header, dropping `نقل بالا` from `نقل بالابخدمت:`, replacing a signature with `(مندرجہ بالا قواعد کے مطابق)`), dragging character F/I down to `2.61×` and hurting exact match (`29.2% → 28.8%`).
