# Phase 13 — Step 1: LLM Model Research & Zero-Shot OCR Error Correction Plan

**Date:** 2026-12-12  
**Branch:** `LLM-Correction`  
**Status:** Research & experimental design (no model weights downloaded, no OCR scripts or datasets modified, no experiments run on `test` or `test_unseen`).  
**Related docs:** `README.md`, `PROJECT_DOCUMENTATION.md`, `docs/05_progress_log.md`, `docs/07_data_audit_and_verification_list.md`, `docs/10_architecture_and_history.md`.

> **Epistemic convention used throughout this document:** Every claim is tagged or separated into **Verified Fact** (confirmed directly from local repository files, authoritative model cards/papers/registries, or local hardware inspection) vs. **Assumption / Unverified** (inferred, extrapolated from sibling model sizes, or pending empirical measurement on our 257 monitor lines). No benchmark numbers are fabricated.

---

## 0. Current Baseline & Monitor Split Context (Verified from Repository)

Before comparing candidate LLMs, the exact inputs and constraints from the existing pipeline are fixed as follows:

- **Recommended OCR pipeline (`c1s`):** Fine-tuned UTRNet-Large (`models/utrnet_ft_run1/best.pt`, `imgW=800`, `--per-line-seed`) → frozen Tesseract `eng` routing via `scripts/combine_ocr.py` (Rule A: primary has no Urdu letter; Rule B: fallback mean word confidence ≥ 70 and contains `[A-Za-z0-9]`) → `scripts/serial_dash_rule.py` (maps leading `N-` → `N۔`).
- **Strict development split (Rules 6–9 in `docs/05_progress_log.md`):** **Only the 257 held-out monitor lines** (20% of `val` pages, never seen during UTRNet fine-tuning).
  - **Monitor pages (6):** `AJK_0102_p01` (56 lines), `AJK_0116_p02` (64), `AJK_0121_p01` (28), `AJK_0144_p01` (40), `AJK_0416_p01` (30), `AJK_0478_p01` (39).
  - **Existing prediction files:** `results/ocr/ft_run1_monitor.tsv` (`c0`, 257 rows, columns `crop, page_id, split, type, pred`) and `results/ocr/mon_route_c1.tsv` (`c1`, 257 rows, adds `source, why`: 200 `primary`, 57 `fallback` all via Rule A). Note: both files have an empty `type` column; `scripts/eval_ocr.py` resolves capture type from `data/processed/lines.tsv`.
  - **Input for Phase 13 (`mon_route_c1s.tsv`, to be generated in Step 2 without editing existing files):** Applying `scripts/serial_dash_rule.py` to `results/ocr/mon_route_c1.tsv` changes 40 of 257 lines (`python scripts/serial_dash_rule.py results/ocr/mon_route_c1.tsv results/ocr/mon_route_c1s.tsv`; note the script takes positional `src dst`, not `--out`).
  - **Forbidden for development:** The other 817 `val` lines (used to train FT UTRNet; probe CER is an artificially low 2.9%), all `test` lines (2,495), and all `test_unseen` FBR lines (818/823).
- **Ground truth:** `data/annotations/verified_lines.tsv` (never edited; read with `csv.QUOTE_NONE` via `eval_ocr.read_tsv`).

### Monitor Baseline Metrics (257 Held-Out Lines, Verified Reference, Read-Only Check)

| Breakdown | Lines | `c0` (FT alone) CER / WER / Exact | `c1` (FT + A+B) CER / WER / Exact | **`c1s` (FT + A+B + serial-dash)** CER (`nosp`) / WER / Exact |
|---|---:|---:|---:|---:|
| **ALL** | 257 | 11.4% / 31.9% / 26.8% | 11.2% / 32.1% / 22.6% | **11.0%** (`10.2%`) / **31.0%** / **24.5%** |
| Capture: `photo` | 188 | 12.9% / 35.0% / 24.5% | 12.7% / 35.4% / 18.1% | **12.4%** (`11.4%`) / **33.6%** / **22.9%** |
| Capture: `scan` | 69 | 4.7% / 18.0% / 33.3% | 4.9% / 17.8% / 34.8% | **5.2%** (`5.1%`) / **19.4%** / **29.0%** |
| Capture: `digital` | 0 | *(not present in monitor)* | *(not present in monitor)* | *(not present in monitor)* |
| Content: `urdu_only` | 91 | 11.6% / 34.2% / 37.4% | 11.6% / 34.2% / 37.4% | **11.6%** (`10.6%`) / **34.2%** / **37.4%** |
| Content: `urdu+digits` | 83 | 9.0% / 29.0% / 18.1% | 9.0% / 29.0% / 18.1% | **8.6%** (`7.2%`) / **26.8%** / **24.1%** |
| Content: `urdu+latin` | 24 | 12.1% / 29.2% / 0.0% | 12.1% / 29.2% / 0.0% | **12.0%** (`11.9%`) / **28.6%** / **0.0%** |
| Content: `digits_only` | 56 | 29.8% / 64.3% / 35.7% | 48.2% / 91.1% / 14.3% | **48.2%** (`46.5%`) / **91.1%** / **14.3%** |
| Content: `latin_only` | 3 | 84.0% / 100.0% / 0.0% | 21.0% / 16.7% / 33.3% | **21.0%** (`23.1%`) / **16.7%** / **33.3%** |

*Note on `c1s` scan lines:* `scan` CER rises slightly from `4.9%` (`c1`) to `5.2%` (`c1s`) on the monitor set due to the documented `N-` vs. `N۔` labeling inconsistency in `val` (`docs/07_data_audit_and_verification_list.md` V6). Because `c1s` is the project's recommended pipeline, all LLM candidates must be evaluated against the exact same `c1s` monitor baseline (with `c0`/`c1` reported alongside if informative).

---

## 1. Candidate Model Comparison

| Dimension | **Qalb-1.0-8B** (`Qalb-1.0-8B-Instruct`) | **Gemma 4 12B** (`gemma-4-12B-it`) | **Gemma 4 E4B** (`gemma-4-E4B-it`) |
|---|---|---|---|
| **Origin / Developers** | Academic Urdu specialist (Muhammad Taimoor Hassan et al., Jan 2026; arXiv:2601.08141) | Google DeepMind (open-weights Gemma 4 family, 2026) | Google DeepMind (open-weights Gemma 4 edge family, 2026) |
| **Base / Architecture** | Continued pre-training + SFT on **Meta Llama-3.1-8B** (dense 8B, text-only) | Unified, **encoder-free multimodal** dense 12B transformer with Multi-Token Prediction (MTP) drafters | Edge-optimized multimodal transformer using **Per-Layer Embeddings (PLE)** (~4.5B effective active params, ~7.5B–8B total stored params) |
| **Modalities** | **Text only** (no vision input) | **Native multimodal** (Text, Image w/ variable aspect ratios, Video, Audio) | **Native multimodal** (Text, Image w/ variable aspect ratios, Video, Audio) |
| **Context Window** | 128K architectural (Llama-3.1-8B), **but continued pre-training used 2,048-token chunks** | Up to **256K tokens** | Up to **128K tokens** |
| **Reasoning / Thinking Mode** | Standard instruction-tuned (no separate thinking-token mode) | Configurable step-by-step thinking mode + native `system` prompt & JSON/tool support | Configurable step-by-step thinking mode + native `system` prompt & JSON/tool support |
| **Urdu Training Basis** | **Verified:** Continued pre-training on **1.97B tokens** (1.84B Urdu + 140M English replay) + Urdu SFT (*Alif Urdu-instruct*) | **Verified:** Multilingual pre-training across **140+ languages** (Perso-Arabic/Urdu included), not Urdu-exclusive | **Verified:** Multilingual pre-training across **140+ languages**, compressed for edge execution |
| **License** | Paper: **CC BY-NC-SA 4.0**; weights inherit **Llama 3.1 Community License** (verify per HF repo card) | **Apache 2.0** (permissive) | **Apache 2.0** (permissive) |
| **Quantized Download Size (4-bit)** | **5.0 GB** (`Q4_K_M` GGUF via `mradermacher`); Ollama `enstazao/qalb:8b-instruct-fp16` is FP16 (~16 GB) | **7.2 GB** (`gemma4:12b-it-qat`) / **7.6–8.0 GB** (`gemma4:12b` `Q4_K_M`) | **6.1 GB** (`gemma4:e4b-it-qat`) / **6.6 GB** (`gemma4:e4b-it-q4_K_M`; older builds listed 9.6 GB) |
| **Fits Current Laptop (15.7 GB RAM, CPU-only)?** | **Yes** at Q4 GGUF (~5.0 GB); **No** at FP16 (~16 GB) | **Tight but feasible** at 4-bit QAT/Q4_K_M (~7.2–8.0 GB weights → ~9.5–11 GB RAM at 4K ctx); slow on CPU | **Yes** at 4-bit QAT/Q4_K_M (~6.1–6.6 GB weights → ~8 GB RAM at 4K ctx); faster decode due to 4.5B active params |
| **Fits Kaggle T4 GPU (15–16 GB VRAM)?** | **Yes** (4-bit NF4/GGUF ~5–6 GB VRAM; FP16 tight/OOM with KV cache) | **Yes** at 4-bit (~8–10 GB VRAM); **No** at BF16/FP16 (~24 GB) | **Yes** comfortably at 4-bit (~6–8 GB VRAM) and feasible at BF16 (~15 GB tight) |

---

## 2. Verified Model Availability & Deployment Options

### 2.1 Qalb-1.0-8B
- **Authoritative Paper:** *Qalb: Largest State-of-the-Art Urdu Large Language Model for 230M Speakers with Systematic Continued Pre-training* — [arXiv:2601.08141](https://arxiv.org/abs/2601.08141)
- **Primary Model Repository (Hugging Face):** [enstazao/Qalb-1.0-8B-Instruct](https://huggingface.co/enstazao/Qalb-1.0-8B-Instruct)
- **Community Quantized GGUF Repository:** [mradermacher/Qalb-1.0-8B-Instruct-i1-GGUF](https://huggingface.co/mradermacher/Qalb-1.0-8B-Instruct-i1-GGUF) (`Q4_K_M` = 5.0 GB; also `mahwizzzz` quantizations and DPO variant [mahwizzzz/Qalb-1.0-8B-DPO](https://huggingface.co/mahwizzzz/Qalb-1.0-8B-DPO))
- **Ollama Registry (Community Upload):** [ollama.com/enstazao/qalb](https://ollama.com/enstazao/qalb) — official community tag is `enstazao/qalb:8b-instruct-fp16` (**FP16 only**, not in official `ollama.com/library/`). To run 4-bit quantized Qalb locally via Ollama or `llama.cpp`, pull a GGUF from Hugging Face (e.g. `ollama run hf.co/mradermacher/Qalb-1.0-8B-Instruct-i1-GGUF:Q4_K_M` — *unverified exact Ollama HF tag syntax until tested*) or load in 4-bit via `bitsandbytes` / `transformers` on Kaggle T4.
- **Deployment options:**
  1. **Kaggle T4 (recommended for Qalb):** Load `enstazao/Qalb-1.0-8B-Instruct` via `transformers` + 4-bit `bitsandbytes` (`NF4`) or `llama-cpp-python` with `Q4_K_M` GGUF.
  2. **Local CPU (via Ollama / `llama.cpp`):** Must use a 4-bit GGUF (~5.0 GB); do **not** pull `8b-instruct-fp16` on this 15.7 GB RAM laptop.

### 2.2 Gemma 4 12B
- **Authoritative Documentation:** [Google AI Gemma Documentation](https://ai.google.dev/gemma/docs), [Gemma Docs Portal](https://gemma.ai)
- **Official Model Repository (Hugging Face):** [google/gemma-4-12B-it](https://huggingface.co/google/gemma-4-12B-it)
- **Official Ollama Library:** [ollama.com/library/gemma4](https://ollama.com/library/gemma4)
  - Tags verified: `gemma4:12b` (~7.6–8.0 GB `Q4_K_M`), `gemma4:12b-it-qat` (~7.2 GB 4-bit Quantization-Aware Trained), `gemma4:12b-it-q8_0` (~12.9 GB).
- **Deployment options:**
  1. **Local CPU (Ollama):** `gemma4:12b-it-qat` (7.2 GB) or `gemma4:12b` (8.0 GB) via Ollama's local HTTP API (`http://localhost:11434/api/chat`) — runs on 15.7 GB RAM if other heavy apps are closed and `num_ctx` is bounded (e.g., 4096–8192).
  2. **Kaggle T4 (recommended for full-speed runs & future test inference):** Ollama or `llama.cpp` / `transformers` (4-bit) on Kaggle T4 (15 GB VRAM) — fits cleanly in VRAM for fast batch execution and supports image inputs for future vision experiments.

### 2.3 Gemma 4 E4B
- **Authoritative Documentation:** [Google AI Gemma Documentation](https://ai.google.dev/gemma/docs), [Gemma Docs Portal](https://gemma.ai)
- **Official Model Repository (Hugging Face):** [google/gemma-4-E4B-it](https://huggingface.co/google/gemma-4-E4B-it)
- **Official Ollama Library:** [ollama.com/library/gemma4](https://ollama.com/library/gemma4)
  - Tags verified: `gemma4:e4b` (default `gemma4:latest`; ~6.6 GB GGUF `Q4_K_M` after Ollama blob update; older docs cite 9.6 GB), `gemma4:e4b-it-qat` (~6.1 GB), `gemma4:e4b-it-q8_0` (~9.0 GB).
- **Deployment options:**
  1. **Local CPU (Ollama):** Most comfortable local fit on this laptop (6.1–6.6 GB disk, ~8 GB RAM, 4.5B active params → roughly 2–3× faster token generation on CPU than 12B dense).
  2. **Kaggle T4 / Colab T4:** Fits easily in 15 GB VRAM even at higher quantization (`Q8_0` or 4-bit with large context / high-res images).

---

## 3. Urdu Language Capability Assessment

> **Key rule:** Multilingual support does **not** guarantee reliable Urdu Nastaliq OCR error correction. Below we strictly separate verified Urdu evidence from unverified assumptions.

### 3.1 Qalb-1.0-8B
- **Verified Facts:**
  - Specifically adapted for Urdu via continued pre-training on **1.84B Urdu tokens** (news archives, literature, **government documents**, social media) + 140M English tokens (replay to prevent catastrophic forgetting) + Urdu instruction tuning (*Alif Urdu-instruct*).
  - Reported scores in [arXiv:2601.08141](https://arxiv.org/abs/2601.08141) (7 Urdu NLP tasks, GPT-4o-as-judge 0–100 scale): **90.34 overall** vs. Alif-1.0-Instruct (87.10) and base Llama-3.1-8B-Instruct (45.70) — including Translation 94.41, Classification 96.38, Reasoning 88.59, Generation 85.97, QA 80.40.
  - Retains the **Llama-3.1 128K tiktoken tokenizer** without an expanded Urdu vocabulary, resulting in high Urdu token fertility (~2–4+ tokens per Urdu word).
- **Assumptions / Unknowns for Our Task (Must Test Empirically):**
  - **No published OCR-correction or Urdu GEC benchmark** exists for Qalb-1.0-8B.
  - Because Qalb was fine-tuned on general Urdu instruction-following (`Alif Urdu-instruct`) rather than strict copy-editing, it may **over-edit / paraphrase** or struggle with strict structured JSON / line-by-line formatting constraints compared to Gemma 4.
  - Because continued pre-training used **2,048-token chunks**, quality on long multi-line page prompts (>2,048 tokens) is **unverified** and must be capped with small sliding context windows.
  - Mixed Urdu + English acronyms/URLs (`Online Account`, `NOC`, `PTV/APP`, `IBCC`) inside official notices may be weaker than Gemma 4 if Urdu SFT shifted English fidelity, despite the 140M English replay buffer.

### 3.2 Gemma 4 12B
- **Verified Facts:**
  - Pre-trained across **140+ languages** with native Perso-Arabic script coverage, native `system` prompt support, structured JSON output, and configurable thinking mode.
  - Sibling models in the exact same Gemma 4 family achieve top open-weight scores on **UrduMMLU** (26,000+ native Urdu academic questions): `Gemma-4-31B-IT` scores **76.39%** (<0.1% invalid output) and `Gemma-4-26B-A4B-IT` scores **70.23%**. Earlier `Gemma 3 12B` also outperformed comparable Qwen3 models on Urdu zero-shot tasks.
- **Assumptions / Unknowns for Our Task (Must Test Empirically):**
  - **No verified UrduMMLU or Urdu OCR-correction score exists specifically for `Gemma-4-12B-it`** — strong Urdu ability is an **informed hypothesis** from its family lineage (`31B`/`26B` + `Gemma 3 12B`), not a proven benchmark result.
  - General multilingual LLMs can leak **Arabic/Persian character forms** (`ي`/`ك`/`ه` instead of `ی`/`ک`/`ہ`), silently convert Western digits to Urdu digits (`2026` → `۲۰۲۶`), or rewrite formal bureaucratic Urdu phrasing ("کالج ہذا", "تحت ضابطہ") into smoother conversational Urdu. (Note: `eval_ocr.py` normalizes `ي/ك/ه` and digits, so script leaks won't inflate CER, *but* Rule 2 requires preserving printed text and preventing paraphrasing.)
  - Thinking mode **must be disabled**; otherwise reasoning tokens explode latency and may leak into output.

### 3.3 Gemma 4 E4B
- **Verified Facts:**
  - Same Gemma 4 multilingual family (140+ languages), native multimodal, Apache 2.0, 128K context, ~4.5B active compute parameters with Per-Layer Embeddings (PLE).
- **Assumptions / Unknowns for Our Task (Must Test Empirically):**
  - **No published Urdu benchmark scores exist specifically for `Gemma-4-E4B-it`.**
  - Literature on Urdu GEC / OCR post-correction (ACL 2026) shows **zero-shot 3B–4B models often underperform 12B+ models** on subtle Urdu morphology and spacing (though fine-tuned 4B models can beat zero-shot 12B models). Zero-shot `E4B` may miss domain-specific official Urdu words (`مورخہ`, `توثیق`, `مواخذہ`, `سیکنڈ اینول`) or introduce word substitutions.
  - Its primary value in this zero-shot benchmark is establishing whether a fast edge-class model achieves acceptable fixed-vs-introduced precision, and serving as the fastest testbed for future **vision-assisted** correction.

---

## 4. Hardware & Memory Requirements

### Verified Local Machine Specifications (Checked Directly on This PC)
- **CPU:** 13th Gen Intel Core i7-1355U (10 cores / 12 threads)
- **System RAM:** **15.7 GB** total (~10–12 GB usable after OS + IDE)
- **GPU:** Intel Iris Xe integrated graphics (**no NVIDIA CUDA GPU**)
- **Local LLM runtime:** Ollama is **not yet installed**
- **Available Free Cloud GPU (already used in Notebooks 04–05):** **Kaggle T4 GPU** (15–16 GB VRAM, 12-hour session limit, 30 GPU hrs/week)

### Memory, Storage & Throughput Estimates

| Model & Quantization | Disk Size (Verified) | Est. RAM / VRAM at 4K ctx *(Est.)* | Local CPU (i7-1355U, 15.7 GB RAM) | Kaggle T4 (15 GB VRAM) |
|---|---|---|---|---|
| **Gemma 4 E4B** (`e4b-it-qat` / `Q4_K_M`) | 6.1–6.6 GB | ~7.5–8.5 GB | **Fits comfortably**; ~8–15 tok/s *(est.)* → 257 lines in ~5–12 min | **Fits easily** (~7–8 GB VRAM); 257 lines in < 1–2 min |
| **Gemma 4 12B** (`12b-it-qat` / `Q4_K_M`) | 7.2–8.0 GB | ~9.5–11.5 GB | **Tight fit** (close browser/IDE, cap `num_ctx=4096`); ~3–6 tok/s *(est.)* → 257 lines in ~15–35 min | **Fits cleanly** (~9.5–11 GB VRAM); 257 lines in ~1–3 min |
| **Qalb-1.0-8B** (`Q4_K_M` GGUF) | 5.0 GB | ~6.5–7.5 GB | **Fits comfortably**; ~5–10 tok/s *(est.)* → 257 lines in ~10–20 min | **Fits easily** (~6.5 GB VRAM); 257 lines in ~1–2 min |
| **Qalb-1.0-8B** (`enstazao/qalb:8b-instruct-fp16`) | ~16.1 GB | ~17–19 GB | **Does NOT fit** (exceeds 15.7 GB RAM → severe swap/OOM) | **Tight / OOM risk** on 15 GB T4 (needs 4-bit quant instead) |

*Note on quantization consistency:* To keep the 3-way zero-shot comparison fair and runnable on identical free hardware, all three models should be evaluated at **4-bit quantization (`Q4_K_M` / `Q4` QAT)** — either locally via Ollama/`llama.cpp` or all three in a single reproducible Kaggle T4 notebook (`notebooks/06_llm_zeroshot_monitor_kaggle.ipynb` in Step 2).

---

## 5. Text-Only vs. Vision-Assisted Capabilities

Why vision matters for Nastaliq OCR correction: Text-only LLMs cannot tell whether `پرنسل` was a typo or an acronym, cannot verify whether `1470` vs. `1440` is printed in a fee table, and cannot recover deleted English words like `ncah entiee → Online Account` or `oleaiiii → Verification` without risking hallucination.

| Candidate | Text-Only Correction | Vision-Assisted Correction (Image + OCR Text) | Practical Notes for Future Condition B |
|---|---|---|---|
| **Qalb-1.0-8B** | **Supported** (native) | **Not supported** (text-only Llama-3.1-8B architecture) | Can participate **only** in Condition A (Text-Only). Cannot be used for Condition B without adding an external vision adapter (out of scope). |
| **Gemma 4 12B** | **Supported** (native) | **Supported natively** (unified encoder-free multimodal; variable aspect ratios/resolutions) | Ideal for Condition B: Nastaliq line crops have extreme aspect ratios (`w/h` often 15:1 to 35:1); variable aspect-ratio vision support avoids squashing long line strips into square tiles, unlike fixed-square ViT encoders. |
| **Gemma 4 E4B** | **Supported** (native) | **Supported natively** (text + variable aspect-ratio image/video/audio) | Also eligible for Condition B; lower VRAM allows passing higher-resolution line crops or full page context on a single T4. |

### Separation of Experimental Conditions
Per the experimental rules, we strictly separate:
- **Condition A — Text-Only Zero-Shot Correction (Step 2, immediate):** Identical text inputs (line + neighboring lines from `mon_route_c1s.tsv`) across all 3 candidates (`Qalb-1.0-8B`, `Gemma 4 12B`, `Gemma 4 E4B`).
- **Condition B — Vision-Assisted Zero-Shot Correction (Future Step, NOT implemented now):** Eligible candidates (`Gemma 4 12B`, `Gemma 4 E4B`) receive both the `c1s` OCR prediction AND the original line crop (`data/processed/lines/<crop>`) — and optionally a local page-region crop — to test whether visual grounding reduces hallucinated edits and recovers deleted English/digit tokens.

---

## 6. Recommended Zero-Shot Experimental Design (Condition A: Text-Only)

### 6.1 Exact Input & Identical Conditions Across All 3 Models
1. **Input dataset:** `results/ocr/mon_route_c1s.tsv` — the **exact 257 held-out monitor lines** derived from `results/ocr/mon_route_c1.tsv` + `scripts/serial_dash_rule.py`.
2. **Line ordering & context grouping:** Group lines by `page_id` (6 pages, 28–64 lines per page) in top-to-bottom reading order as recorded in `data/processed/lines.tsv` (`L01, L02, ...`).
3. **Windowing strategy (controls for Qalb's 2,048-token CPT chunk length and prevents line merging/dropping):**
   - **Recommended unit of inference:** Process **1 target line at a time** (or small fixed batches of **5 lines** per call — test 1-line-with-neighbors first for guaranteed 1-to-1 alignment!), supplying:
     - `prev_lines`: up to 2 preceding lines on the same page (read-only context)
     - `target_line`: the single OCR line to correct
     - `next_lines`: up to 2 following lines on the same page (read-only context)
   - **Why 1 target line + ±2 neighbor lines (read-only context):**
     - **Zero line-merging, line-splitting, or line-reordering failures** (a common failure mode when asking 4B–12B LLMs to return 40–60 aligned Urdu lines at once).
     - Fits easily inside **< 800 tokens** per call, staying well within Qalb-1.0-8B's 2,048-token continued pre-training window and Gemma 4's local KV-cache budget.
     - Directly tests **contextual correction using neighboring lines** (e.g., knowing the notice is from AJK BISE Mirpur, about exam forms/roll number slips, or a distribution list).
4. **Line eligibility / routing filter (pre-declared before running):**
   - **Test two sub-modes transparently (same raw LLM cache, zero extra inference cost):**
     - **Raw LLM output (`llm_raw`):** Send all 257 lines (or skip pure `digits_only` / `latin_only` lines — actually, sending all non-empty lines that contain at least 1 Urdu letter, i.e., `URDU_LETTER.search(pred)`, skips the 57 Tesseract-routed `fallback` lines automatically! Wait: what about the 3 `latin_only` lines or `digits_only` lines? Since `c1s` already routed non-Urdu lines to Tesseract and digits must remain unchanged, **skipping lines with no Urdu letter (`not URDU_LETTER.search(pred)`)** guarantees zero harm to `digits_only` lines while focusing LLM compute on the 200 Urdu-containing lines. For completeness, we log `skipped_no_urdu` explicitly in an audit column.)
     - **Guarded LLM output (`llm_guarded`):** Apply deterministic post-LLM verification checks on top of `llm_raw` (no extra LLM calls):
       1. **Strict Digit-Sequence Preservation Invariant:** Extract all digit sequences (mapping Urdu/Arabic-Indic digits `۰-۹`/`٠-٩` to ASCII `0-9` for comparison, while also checking exact original digit strings are preserved unchanged). If the ordered sequence of digit tokens in `corrected` ≠ `original`, **reject edit and keep `c1s`**.
       2. **Single-Line Invariant:** Reject if output is empty (when input was non-empty) or contains multiple lines / commentary markers.
       3. **Edit-Distance Safety Cap:** Reject if normalized character edit distance / `max(len(orig), 1)` exceeds a pre-declared ceiling (e.g., `> 0.35`, with sensitivity check at `0.20 / 0.30 / 0.40` on monitor only) to prevent hallucinated rewrites.
5. **Decoding hyperparameters (identical across all 3 models):**
   - `temperature = 0.0` (greedy deterministic decoding)
   - `top_p = 1.0`, `seed = 42`
   - `think = False` / thinking disabled on Gemma 4 (`12B` and `E4B`)
   - `max_new_tokens = max(64, 2 * input_token_len)` (prevents runaway generation)
   - `num_ctx = 4096` (explicitly set in Ollama; avoids silent truncation)
   - Zero-shot (no few-shot examples from `val`/`test` to avoid domain leakage; one uniform prompt for all three models).

### 6.2 Output Artifact Schema (Consistent with Project Conventions)
Each model run saves:
- Prediction TSV (standard `eval_ocr.py` format + audit columns, written/read with `csv.QUOTE_NONE`):
  `results/ocr/mon_c1s_llm_<model>_raw.tsv` and `results/ocr/mon_c1s_llm_<model>_guarded.tsv`  
  Columns: `crop`, `page_id`, `split`, `type`, `pred`, `raw_ocr`, `changed`, `guard_status`
- Per-line resumable JSON cache (git-ignored or in scratch): raw prompt, raw model response, latency (s), token counts, guardrail decision.
- Experiment config JSON: exact model repo/tag, quantization, digest/SHA, prompt text hash, decoding params.

---

## 7. Proposed Zero-Shot Correction Prompt

Designed to be **identical across Qalb-1.0-8B, Gemma 4 12B, and Gemma 4 E4B**, using standard `system` + `user` chat messages, explicit negative constraints, and minimal English structural tags (so Urdu text is never confused with instructions).

### System Prompt
```text
You are a strict Urdu Nastaliq OCR post-correction assistant for official Pakistani government and education board notices.

Your ONLY task is to fix clear OCR recognition mistakes in the TARGET line using the surrounding lines as read-only context.

What you SHOULD fix:
1. Obvious Urdu spelling errors caused by Nastaliq OCR (missing/extra/swapped dots or letters, e.g., پرنسل -> پرنسپل, ابل -> اہل, نوٹیفلیشن -> نوٹیفیکیشن).
2. Missing or extra spaces between or inside Urdu words (e.g., پا لیسی -> پالیسی, نمبرسلپس -> نمبر سلپس).
3. Clear OCR corruption of common English words embedded inside an Urdu line ONLY when unambiguous from context (e.g., Oniine -> Online, NOM -> NOC).

Strict rules you MUST obey:
- Preserve the original wording, formal style, and meaning exactly.
- Do NOT rewrite, paraphrase, translate, or improve grammar/style.
- Do NOT add missing words or information by guessing.
- Do NOT change, add, delete, reformat, or convert ANY digits, numbers, dates, fees, or reference numbers. Every digit must remain identical to the input.
- Do NOT merge lines, split lines, or reorder lines.
- Do NOT include text from the previous or next context lines in your output.
- If the TARGET line has no clear OCR error, or if you are unsure, return the TARGET line unchanged.
- Output ONLY the single corrected TARGET line as plain text. No explanations, no quotes, no markdown, no labels.
```

### User Prompt Template (Per Target Line)
```text
[PREVIOUS CONTEXT — DO NOT OUTPUT]
{prev_line_2}
{prev_line_1}

[TARGET LINE — CORRECT THIS LINE ONLY]
{target_line}

[NEXT CONTEXT — DO NOT OUTPUT]
{next_line_1}
{next_line_2}

Corrected TARGET line:
```

*(Implementation note for Step 2: Strip any accidental leading/trailing whitespace, quotes, or `Corrected TARGET line:` prefix only via a transparent, logged parser; if a model outputs multiple lines, take refusal/fallback under `llm_guarded` rather than silently truncating, and record the format-compliance rate as a model comparison metric!)*

---

## 8. Evaluation Methodology

### 8.1 Standard OCR Metrics (`scripts/eval_ocr.py`, Unmodified)
Run `scripts/eval_ocr.py` against `data/annotations/verified_lines.tsv` comparing `mon_route_c1s.tsv` and every candidate's `raw` and `guarded` TSVs on the **exact same 257 lines**:
- **CER %** (micro-averaged)
- **CER_nosp %** (isolates glyph fixes from spacing fixes — crucial because Urdu spacing is a major WER driver)
- **WER %** (micro-averaged — project's top priority metric per `docs/10_architecture_and_history.md` §1)
- **NED** (per-line normalized edit distance)
- **Exact match %**

### 8.2 Errors Fixed vs. Errors Introduced (Dedicated Paired Audit)
Because overall CER/WER can stay flat while an LLM fixes 20 errors and silently introduces 18 hallucinations, a companion evaluator (planned for Step 2, using `eval_ocr.normalise` and `eval_ocr.align`) will measure **per-line paired deltas** between `baseline = c1s` and `candidate = llm` against `ref = verified_text`:

For every line $i \in \{1, \dots, 257\}$:
- Let $e^{\text{char}}_{\text{base}}(i) = \text{edit}(\text{ref}_i, \text{base}_i)$ and $e^{\text{char}}_{\text{llm}}(i) = \text{edit}(\text{ref}_i, \text{llm}_i)$.
  - **Character errors fixed:** $\sum_i \max(0, e^{\text{char}}_{\text{base}}(i) - e^{\text{char}}_{\text{llm}}(i))$
  - **Character errors introduced:** $\sum_i \max(0, e^{\text{char}}_{\text{llm}}(i) - e^{\text{char}}_{\text{base}}(i))$
  - **Net character errors reduced:** $\text{Fixed} - \text{Introduced}$, plus **Precision / Fix-to-Break Ratio** $= \text{Fixed} / \max(1, \text{Introduced})$.
- Same exact definitions at the **word level** using `edit(ref.split(), hyp.split())`:
  - **Word errors fixed** vs. **Word errors introduced**
- **Line-level outcome counts:**
  - `lines_changed` (how active/aggressive the model is)
  - `lines_improved` ($e_{\text{llm}} < e_{\text{base}}$), `lines_unchanged_score`, `lines_worsened` ($e_{\text{llm}} > e_{\text{base}}$)
  - `digit_violation_rate` (% of raw LLM outputs that altered any digit — measures instruction adherence before guardrails)
  - `format_violation_rate` (% of raw LLM outputs with multi-line output, commentary, or refusal)
  - **Latency:** mean seconds/line and total runtime for 257 lines.

### 8.3 Required Breakdowns (Monitor-Supported)
- **By content type (all 5 present in monitor):**
  - `urdu_only` (91 lines) — primary signal for Urdu spelling + spacing
  - `urdu+digits` (83 lines) — primary test of Urdu correction **with digit preservation**
  - `urdu+latin` (24 lines) — tests embedded English recovery (`Oniine`, `NOM`, etc.)
  - `digits_only` (56 lines) — verifies zero regressions when skipped/guarded
  - `latin_only` (3 lines) — reported for completeness, explicitly flagged as too small ($n=3$) for conclusions
- **By capture type (monitor-supported):**
  - `photo` (188 lines)
  - `scan` (69 lines)
  - *(`digital` = 0 lines on monitor; explicitly noted as untested until frozen evaluation on FBR `test_unseen`.)*
- **Qualitative error audit (Rule 15 — visual/manual inspection):** Print all lines where the LLM **worsened** WER/CER (or top 15 worst regressions) alongside `raw_ocr`, `llm_pred`, and `verified_gold` to classify failure modes (paraphrasing, spacing-convention clash, hallucinated English, Arabic/Persian script drift, digit drift).

---

## 9. Risks & Limitations

| # | Risk / Limitation | Impact | Mitigation |
|---|---|---|---|
| 1 | **Small monitor sample size (257 lines across 6 AJK pages; 0 FBR digital pages; only 24 `urdu+latin` and 3 `latin_only` lines)** | Subgroup differences of 1–3% may be noise; issuer-specific AJK vocabulary can make models look better than they will on unseen FBR legal notices. | Require clear, consistent net gains (`Fixed >> Introduced`) across both `urdu_only` and `urdu+digits`, inspect regressions manually, and never over-tune prompts to individual monitor lines. Consider completing open item `V3` (343 unreviewed `val` b4 lines) if more dev signal is needed. |
| 2 | **Unsigned-off spacing convention (`V5` in `docs/07`) & serial-dash conflict (`V6`)** | Even human reviewers had 2.27% inter-reviewer CER (mostly spacing/punctuation). An LLM may apply standard Urdu spacing (`آزاد جموں`) where a gold label has `آزادجموں`, inflating apparent "errors introduced". | Report **`CER_nosp`** alongside `CER` and `WER`, and inspect spacing-only regressions separately during error analysis. |
| 3 | **Digit/date/reference-number hallucination** | Silently changing a fee (`1470 → 1440`), date, or SRO number is catastrophic for downstream Field Extraction (Phase 12). | Enforce the deterministic **digit-sequence preservation guardrail** and measure raw `digit_violation_rate` as a primary disqualifier. |
| 4 | **Over-editing / paraphrasing / commentary leakage** | Instruction-tuned models (especially Urdu chat models like Qalb) may "polish" bureaucratic Urdu or add Urdu/English explanations. | Strict negative constraints in the prompt, `temperature=0`, `think=False`, single-line format check, and edit-distance cap. |
| 5 | **Qalb-1.0-8B 2,048-token CPT chunk length & high Llama-3.1 Urdu token fertility** | Long full-page prompts could degrade Qalb's coherence or truncate output. | Use 1 target line + ±2 neighbor lines (< 800 tokens per call) for all models so context stays well inside 2,048 tokens. |
| 6 | **Quantization & hardware constraints on local laptop** | Laptop has 15.7 GB RAM and no NVIDIA GPU; FP16 Qalb (~16 GB) cannot run locally, and 12B on CPU is slow (~15–35 min per 257 lines). | Standardize all 3 models at 4-bit quantization (`Q4_K_M` / `Q4` QAT); run on Kaggle T4 (fast, identical hardware for all 3) or locally via Ollama for prototyping. |
| 7 | **Unverified Urdu capability of Gemma 4 12B & E4B** | Published UrduMMLU scores exist only for Gemma 4 31B and 26B-A4B, not 12B or E4B; no published Urdu OCR-correction benchmark exists for any of the 3 candidates. | Treat all three as **unproven hypotheses** until scored on the 257 monitor lines. |
| 8 | **Vision-assisted correction deferred** | Text-only LLMs cannot recover truly obliterated tokens (`ncah entiee`, `oleaiiii`, missing table numbers) safely. | Keep Condition B (vision-assisted) as a clean follow-up experiment using Gemma 4 12B / E4B once Condition A establishes the text-only ceiling. |

---

## 10. Recommended Model to Test First (With Justification)

### First Choice: **Gemma 4 12B** (`google/gemma-4-12B-it` / Ollama `gemma4:12b-it-qat`, 4-bit)

**Why test Gemma 4 12B first:**
1. **Best balance of strict instruction-following + Urdu script competence (hypothesis grounded in Gemma 4 family evidence):** OCR error correction is a *precision copy-editing* task, not free-form Urdu generation. Gemma 4 natively supports `system` prompts, deterministic non-thinking mode, structured output compliance, and mixed Urdu+English technical terms (`Online Account`, `NOC`, `IBCC`) while coming from the strongest open-weight multilingual family on UrduMMLU (`31B` at 76.39%).
2. **Future-proof for Condition B (Vision-Assisted Correction):** Unlike Qalb-1.0-8B (text-only), Gemma 4 12B natively accepts **variable aspect-ratio images** directly into its unified transformer backbone. Testing it first establishes one unified model family that can cleanly be compared across Condition A (text-only) and Condition B (vision-assisted) later without switching architectures.
3. **Permissive Apache 2.0 license & clean official availability:** Available directly from official `google/gemma-4-12B-it` and official `ollama.com/library/gemma4` (`gemma4:12b-it-qat`, 7.2 GB), fitting both Kaggle T4 (15 GB VRAM) and this 15.7 GB RAM laptop.

### Recommended Execution Order for the Full 3-Model Comparison (Step 2)
1. **Model 1 — Gemma 4 12B (`gemma4:12b-it-qat`):** Establish the strongest generalist baseline and validate the prompt, parser, guardrails, and `fixed vs. introduced` evaluator on the 257 monitor lines.
2. **Model 2 — Qalb-1.0-8B (`Q4_K_M` GGUF, 5.0 GB):** Direct head-to-head test of an **Urdu-specialist continued-pretraining model** vs. a larger multilingual generalist — specifically testing whether Qalb's 1.84B Urdu token training (including government documents) achieves higher Urdu spelling accuracy without over-editing or breaking formatting.
3. **Model 3 — Gemma 4 E4B (`gemma4:e4b-it-qat`, 6.1 GB):** Speed/efficiency and edge-viability benchmark — measuring how much correction quality (if any) is lost at 4.5B active parameters for fast local CPU inference and lightweight vision-assisted experiments.

---

## Authoritative References

- **Qalb-1.0-8B Paper:** [arXiv:2601.08141 — *Qalb: Largest State-of-the-Art Urdu Large Language Model for 230M Speakers with Systematic Continued Pre-training*](https://arxiv.org/abs/2601.08141)
- **Qalb-1.0-8B Hugging Face Repo:** [huggingface.co/enstazao/Qalb-1.0-8B-Instruct](https://huggingface.co/enstazao/Qalb-1.0-8B-Instruct)
- **Qalb-1.0-8B Quantized GGUF:** [huggingface.co/mradermacher/Qalb-1.0-8B-Instruct-i1-GGUF](https://huggingface.co/mradermacher/Qalb-1.0-8B-Instruct-i1-GGUF)
- **Qalb Ollama Community Page:** [ollama.com/enstazao/qalb](https://ollama.com/enstazao/qalb)
- **Gemma 4 Official Docs:** [ai.google.dev/gemma/docs](https://ai.google.dev/gemma/docs) and [gemma.ai](https://gemma.ai)
- **Gemma 4 12B Hugging Face Repo:** [huggingface.co/google/gemma-4-12B-it](https://huggingface.co/google/gemma-4-12B-it)
- **Gemma 4 E4B Hugging Face Repo:** [huggingface.co/google/gemma-4-E4B-it](https://huggingface.co/google/gemma-4-E4B-it)
- **Gemma 4 Official Ollama Library:** [ollama.com/library/gemma4](https://ollama.com/library/gemma4)
