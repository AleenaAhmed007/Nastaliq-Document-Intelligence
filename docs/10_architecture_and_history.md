# Architecture and History: what we are building, what we tried, where we stand

Status as of 2026-12-12 (fine-tune run 1 scored; recommended FT + Tesseract + serial-dash pipeline). This file is the overview. Details and the dated record are in `05_progress_log.md`;
each topic below names the document that holds the numbers.

Diagrams are written in Mermaid (rendered by GitHub and by the VS Code Markdown preview with a Mermaid extension).
Each main diagram also has a plain-text copy.

---

## 1. The goal in one paragraph

Course project (Group 2). Take a scanned or photographed **Urdu notice in Nastaliq** and output a structured record
(**department, reference number, date, subject**), with every value linked to the **region of the image** it came from.
The pipeline combines a Nastaliq OCR model, layout analysis, and an LLM that corrects OCR mistakes. We measure it with
**layout mAP@0.5, field F1, CER, WER** and with the number of OCR errors the LLM **fixes versus introduces**.
Stretch goal: compare clean scans, low-resolution images and phone photos.

Our own priority, decided on 2026-12-05: **lower the word error rate**. WER is about 3.6 times CER here, so the work
that matters most is reading ordinary Urdu words exactly right.

---

## 2. The whole system (target architecture, with status)

```mermaid
flowchart TD
    A["Scanned or photographed notice<br/>(page image)"] --> B["Layout analysis<br/>find regions: header, subject, date,<br/>reference no., table, body, stamp"]
    B --> C["Line detection<br/>one crop per text line"]
    C --> D["Line OCR (Nastaliq)<br/>fine-tuned UTRNet-Large, CTC"]
    D --> E["Post-processing<br/>digit-group order fix, script routing,<br/>word-list decoding (planned)"]
    E --> F["LLM correction<br/>fix OCR errors in context"]
    F --> G["Field extraction<br/>department, reference no., date, subject"]
    T -.-> E

    classDef done fill:#d9f2d9,stroke:#2a7a2a,color:#000
    classDef part fill:#fff2cc,stroke:#b38600,color:#000
    classDef todo fill:#f2d9d9,stroke:#a33,color:#000
    class A,C,D,T done
    class E part
    class B,F,G,H todo
```

Green = done. Yellow = in progress. Red = not started.
```
 page image
     |
     v
 [Layout analysis]  ---- boxes for header / subject / date / ref / table / body / stamp ---+   NOT STARTED (phase 11)
     |                                                                                      |
     v                                                                                      |
 [Line detection]  ---- one crop per text_line (5,407 lines in our data)   DONE (phase 3)   |
     v                                                                                      |
 [Line OCR]  fine-tuned UTRNet-Large (HRNet + BiLSTM + CTC)        DONE (phase 10a)         |
     |   \__ digits / English --> Tesseract `eng` (rules A+B) + serial-dash rule            |
     v                                                                                      |
 [Post-processing]  fix reversed digit groups; planned: word-list decoding                  |
     |                                                                                      |
     v                                                                                      |
 [LLM correction]  count errors fixed vs introduced                  NOT STARTED (phase 13) |
     |                                                                                      |
     v                                                                                      |
 [Field extraction] <-------------------------------------------------------------------- --+   NOT STARTED (phase 12)
     |
     v
 structured record + region link  ->  field F1
```

Phases and their status are tracked in `05_progress_log.md` §2.

---

## 3. Data architecture

```mermaid
flowchart LR
    subgraph SRC["Sources"]
        S1["AJK BISE: 672 files<br/>photos, scans, a few digital PDFs<br/>2010 to 2026"]
        S2["FBR: 12 SRO notifications<br/>clean digital PDFs, different issuer"]
        S3["126 further public documents<br/>(candidates csv, robots.txt respected)"]
    end
    SRC --> TR["Triage and rendering<br/>789 pages, split by document"]
    TR --> ANN["Page annotation<br/>239 pages by people, rest by Gemini Vision"]
    ANN --> LN["Line crops + text<br/>5,407 lines"]
    LN --> VER["Human verification of line text<br/>val 1,081 / test 2,495 / test_unseen 818 usable"]
    VER --> SPL{"Split"}
    SPL --> TRN["train / val pages<br/>(val: 80% trained on, 20% = monitor)"]
    SPL --> TST["test (AJK) and test_unseen (FBR)<br/>never used for training or tuning"]
    SYN["Synthetic lines<br/>Chromium rendering of real Nastaliq<br/>30,000 lines, degraded"] --> TRN
    PUB["Public Urdu datasets<br/>UTRSet-Real, UPTI"] --> TRN
```

| Set | Content | Used for |
|---|---|---|
| train (601 lines in 10 pages) | too few and unverified | not used |
| val (1,081 verified lines) | AJK pages | 80% of pages: training; 20% (257 lines): **monitor** that picks the checkpoint and stops training |
| test (2,495 lines) | AJK, held-out documents | scored once, after the settings are frozen |
| test_unseen (818 lines) | FBR, different issuer and layout | scored once; the real "does it generalise" check |
| test_unseen_web (28 pages, 6 issuers) | new public documents | not annotated yet |
| Synthetic (30,000 lines) | Wikipedia sentences and notice templates | training only; lines equal to any monitor/test text removed |
| Public (UTRSet-Real 10,984 lines, UPTI 10,061) | printed Urdu | training only |

Rules that govern this (full list in `05_progress_log.md` §1): originals are never edited; ground truth is what is
printed (digits and English stay as printed, in reading order); no model output counts as ground truth until a person
has checked it against the image; test sets are never used for training or tuning; settings are frozen before testing.

---

## 4. How text is handled: Urdu, digits and English in one line

Urdu is read right to left, but digits, dates and English words inside it run left to right. The label is the text in
**reading order, exactly as printed**: no conversion of digits, no translation.

| Problem | What happens | What we do |
|---|---|---|
| CTC reads in one direction (UTRNet reads a flipped crop) | digit groups come out reversed: `10-12-2021` becomes `2021-12-10` | `postprocess_ocr.fix_ltr_line` repairs lines with only digits; fine-tuning on reading-order labels also helps |
| Standard bidi algorithm does not match the printed date convention | converting labels to visual order round-trips only 86 to 90% of mixed lines | `scripts/bidi_visual.py` follows the printed convention (929 of 929 synthetic lines match the browser) |
| English and digits are weak in UTRNet | English turned into Urdu-like shapes; digit-only lines 60% CER | hybrid: route such lines to Tesseract `eng` (rules A and B, frozen) |
| Digits come in several forms | `5`, `۵`, `٥` mean the same | `eval_ocr.py` maps them to ASCII before scoring, so no form is penalised |

---

## 5. The OCR model and how we fine-tune it

### 5.1 Model

UTRNet-Large (ICDAR 2023): **HRNet** feature extractor, **deep BiLSTM (DBiLSTM)**, **CTC** output. Input: grayscale line
image, height 32, width 800 (one output step per pixel column), flipped horizontally so it reads right to left. 181
characters (`UrduGlyphs.txt`). Weights from the authors; code is CC BY-NC-SA (non-commercial research use).

It is **not** a TrOCR model. Its strength comes from its training data, not its architecture.

### 5.1b The network layer by layer (47.3 million parameters)

| Stage | What it does | Shape (batch of 1 line) | Parameters |
|---|---|---|---|
| Input | grayscale line crop, resized to height 32, width up to 800 (aspect kept), padded on the right, **flipped horizontally** so the first character read is the first in reading order | 1 x 32 x 800 | |
| HRNet feature extractor | high-resolution network: 4 stages, 64 mid channels; parallel streams at full, 1/2, 1/4 and 1/8 resolution that exchange information after every block, so fine strokes (dots, diacritics) are never discarded; ends fused at full resolution | 32 x 32 x 800 | 45.3 M |
| Height pooling | average over the 32 height rows: one 32-number feature per pixel column | 800 x 32 | 0 |
| Temporal dropout | randomly zeroes 20% of the 800 columns (one mask in training; at test time 5 masks are averaged, which is why we reseed per line) | 800 x 32 | 0 |
| DBiLSTM | two stacked bidirectional LSTMs (hidden size 256), each followed by a linear layer: every column sees the whole line in both directions | 800 x 256 | 1.9 M |
| Linear + CTC | one score per column for each of 181 Urdu glyphs plus a blank (182 classes) | 800 x 182 | 0.05 M |
| Decoding | take the best class per column, merge repeats, drop blanks: the text in reading order. Then `fix_ltr_line` for digit groups and the serial-dash rule | text | |

CTC lets the model learn which columns belong to which character without character boxes: it only needs the line image and its text. The loss sums over all alignments of the text onto the 800 columns.
Fine-tuning changes **all** 47.3 M weights (no layer frozen), with a low learning rate (1e-4 AdamW) so the pretrained Urdu knowledge is adapted, not erased. The one code change to the model is `patch_hrnet()`, which removes an in-place operation so training can run on current PyTorch (the outputs are identical).

### 5.2 Fine-tuning pipeline (`scripts/utrnet_ft.py`)

```mermaid
flowchart TD
    W["Pretrained UTRNet-Large weights"] --> M["Model (HRNet patched: no in-place op)"]
    O["Own verified lines<br/>817 (25%)"] --> MIX{"Mixture per step"}
    SY["Synthetic lines<br/>29,982 (30%)"] --> MIX
    PU["Public lines<br/>21,045 (45%)"] --> MIX
    MIX --> AUG["Augmentation<br/>blur, noise, rotation, JPEG, low-res"]
    AUG --> TRAIN["AdamW lr 1e-4, warm-up + cosine, CTC loss<br/>micro-batch 12 x 2 accumulation"]
    M --> TRAIN
    TRAIN --> EP["After every epoch"]
    MON["Monitor: 257 held-out val lines"] --> EP
    PRB["Probe: 250 own train lines, no augmentation"] --> EP
    EP --> CK["Keep best checkpoint by monitor WER<br/>stop after 3 epochs without gain"]
    CK --> FROZEN["Frozen run on test + test_unseen (once)"]
```

```
 own 25% + synthetic 30% + public 45%  -->  augment  -->  train (AdamW 1e-4, CTC)
                                                              |
                  every epoch: monitor WER (held-out pages) + probe CER (train lines)
                                                              |
                         best monitor WER = best.pt; early stop after 3 flat epochs
                                                              |
                         frozen test + test_unseen run (once), scored on verified text
```

### 5.3 Guards against overfitting and leakage

| Guard | What it does | What it does not cover |
|---|---|---|
| Held-out pages (20% of val) | checkpoint chosen on pages never trained on | same issuer as the training pages |
| Probe (own training lines) | probe CER far below monitor CER means memorising; a warning prints | |
| Text-equality filter | synthetic and public lines equal to monitor or test text are removed | near-duplicates, same templates |
| Mixed sources, low LR, early stopping | stops memorising 800 lines | |
| Test sets never loaded in training | scored once at the end | |

The FBR run (`test_unseen`) is the check for a different issuer, and it only counts if nothing is tuned after seeing it.

### 5.4 Where it runs

| Place | Used for | Notes |
|---|---|---|
| Colab (T4) | first attempts | ran out of GPU memory, then the GPU quota was full |
| **Kaggle (T4)** | run 1 training (9.3 GPU hours), final test notebook | datasets from `/kaggle/input`; 12 hour session limit, so a time budget stops training cleanly |
| Own PC (CPU) | scoring, tests, sanity checks | UTRNet 2.4 s per line at width 800 (fine-tuned 5.3 s); a full test run would take about 5 hours |

---

## 6. Everything we tried, in order

| # | Attempt | What happened | Outcome and lesson |
|---|---|---|---|
| 1 | **Surya** (layout and OCR model) to label pages automatically | corrupted Urdu letters (`ی/ک` became `ي/ك`), merged lines, wrong regions | rejected as ground truth: scoring against a model's own output measures agreement, not accuracy. Its boxes only seeded a YOLO layout dataset |
| 2 | **Ink-density heuristics** for page regions | rigid bands (top 12% = department) | too crude for skewed pages; removed |
| 3 | **Gemini Vision** for page annotation (539 pages) with 239 pages by people | worked, with caching and key rotation | page-level labels exist for all 789 pages; 550 pages are machine-made, so layout results need that caveat |
| 4 | **UTRNet-Large, pretrained**, width 400 then 800 | 800 helps long lines (> 25:1) by 4.6 points CER and leaves short lines unchanged | width 800 adopted. UTRNet was **non-deterministic** (random dropout per batch): fixed with a per-line seed |
| 5 | **Tesseract** (`urd+eng`, `eng`) | 70% CER on Urdu, but best on digit-only and English-only lines | used only as the digit and English reader |
| 6 | **Hybrid** UTRNet + Tesseract (rules A, B) | best system: 13.8% CER / 49.6% WER on test | frozen on val, run once on test and test_unseen; it is the baseline to beat |
| 7 | **Human verification** of line text | reviewers changed 80% of the original lines; original gold had 16.2% CER against verified text | verified text became the reference (val 1,081, test 2,495, test_unseen 818). Batch b4: 316 of 358 "corrections" were UTRNet's own output, so it was rejected (343 val lines still unverified) |
| 8 | **Error analysis** | 83% of test word errors are ordinary Urdu words; digits, English and mixed together about 15% | priority became exact Urdu words, not the English/digit path |
| 9 | **Bidi check** | standard algorithm reverses dates | own `bidi_visual.py` for the printed convention |
| 10 | **More documents** (275 candidates, 126 downloaded, 122 triaged) | 22 skipped (robots.txt); 131 pages kept, 28 held out as `test_unseen_web` | not yet annotated |
| 11 | **Synthetic generator** (Playwright + Chromium) | real Nastaliq shaping, exact word boxes | 30,000 lines used in training; 76 lines matching val/test text removed. Weakness: the corpus has no `N۔` serial lines |
| 12 | **From-scratch CTC aligner** (Colab) to get word boxes | 98.3% of verified lines aligned; boxes plausible but loose; lowest-confidence lines are bad crops | boxes are proposals only, not ground truth; word-level truth is not blocking OCR work |
| 13 | **TrOCR-small fine-tune** (code and notebook only) | CPU-tested, never run on GPU | kept as a later comparison after the team chose UTRNet first |
| 14 | **UTRNet fine-tune, run 1** (Kaggle T4) | monitor WER 61.2% to 32.1%, CER 18.4% to 12.0% | works; see §7 |

### Problems met on the way (and fixes)

| Problem | Cause | Fix |
|---|---|---|
| About 700 test lines silently dropped | CSV quote handling | read prediction TSVs with `csv.QUOTE_NONE` |
| Review answers shifted columns | multi-line Urdu cells saved as TSV | use Excel sheets for review, never TSV |
| Colab: file not found | relative `file:///` URL; kernel not on the PC | absolute URLs; pack on Drive |
| Colab hung 10 minutes | recursive Drive search | search 3 folders deep, default path |
| Rendering looped silently | no failure limit | stop after 4 failures |
| TrOCR could not reload | modified-size encoder not saveable by Hugging Face | save the state dict, rebuild the model |
| UTRNet `backward()` failed | in-place op in `HRBlock.forward` on modern PyTorch | `patch_hrnet()`: same values (max difference 0.0) |
| Pack crops differed from project crops | rounded coordinates and gray instead of truncated and RGB | same crop rule as the project; 16 of 16 predictions identical |
| Colab: GPU out of memory | batch 16 at width 800 on a 15 GB T4 | micro-batches with gradient accumulation, found automatically |
| Colab GPU quota full | free tier limit | moved to Kaggle (notebook 04, time budget) |
| Kaggle quick test: weights not found | notebook did not pass `weights=WEIGHTS` | passed in notebooks 03 and 04 |
| Kaggle final test: weights not found | pretrained weights were in another dataset | weights now optional in notebook 05 |

---

## 7. Where we stand: numbers

All numbers say which reference and which lines they use (rule 5).

### 7.1 Baselines on verified test and test_unseen (frozen run)

| System | test CER / WER | test_unseen (FBR) CER / WER |
|---|---|---|
| UTRNet-Large w800, pretrained | 15.7% / 51.3% | 14.7% / 35.5% |
| Tesseract `urd+eng` | 69.6% / 96.2% | 66.1% / 91.1% |
| **Hybrid (UTRNet + Tesseract), frozen** | **13.8% / 49.6%** | **13.8% / 35.2%** |

### 7.2 Fine-tuned UTRNet, run 1 (monitor set: 257 held-out val lines)

| | pretrained CER / WER | epoch 5 (best) CER / WER |
|---|---|---|
| ALL (257) | 18.4% / 61.2% | **12.0% / 32.1%** |
| urdu_only (91) | 16.0% / 58.3% | 11.6% / 34.2% |
| urdu+digits (83) | 16.0% / 59.8% | 9.0% / 29.0% |
| urdu+latin (24) | 20.6% / 65.2% | 12.1% / 29.2% |
| digits_only (56) | 65.3% / 83.9% | 62.9% / 75.0% |

Monitor WER by epoch: 39.5, 35.2, 34.6, 37.2, **32.1**, 32.6, 32.3, 32.8. Stopped after epoch 8 (3 flat epochs).

Read these with care:
- The monitor set also chose the checkpoint, so it is slightly optimistic, and it comes from the same issuer as the
  training pages.
- The monitor set is harder than test (pretrained WER 61.2% here, 51.3% on test). **Do not compare 32.1% with 49.6%.**
  The frozen test and test_unseen run (§7.3) gives the comparable number.
- Probe CER (own training lines) is 2.9% against 12.0% on held-out lines: the model fits its training lines much better
  than new pages. A generalisation gap, not a failure, because monitor WER still improved until epoch 5.
- The run used an effective batch of 24, not 16 (12 x 2), which does not affect the conclusion.

### 7.3 Frozen test run (official score on verified text, 2026-12-10)

| | test (2,495) CER / WER | test_unseen FBR (818) CER / WER |
|---|---|---|
| pretrained UTRNet w800 | 15.7% / 51.3% | 14.8% / 35.8% |
| **fine-tuned, epoch 5** | **9.5% / 30.3%** | **12.9% / 30.1%** |
| fine-tuned + serial-dash rule | 9.3% / 29.5% | 12.9% / 30.1% |
| frozen hybrid with Tesseract (earlier score, 823 FBR lines) | 13.8% / 49.6% | 13.8% / 35.2% |

By content (test, fine-tuned vs pretrained, WER): Urdu only 23.3% vs 39.2%; Urdu + digits 31.9% vs 52.9%; Urdu + English 30.8% vs 59.0%; digits only 69.1% vs 87.0%; English only 87.8% vs 111.3%.
On FBR plain Urdu the gain is small (WER 24.2% to 20.1%).

Routing variants (2026-12-11, one run, informational; details in `05_progress_log.md`):

| System | test CER / WER | test_unseen CER / WER |
|---|---|---|
| fine-tuned alone (declared headline) | 9.5% / 30.3% | 12.9% / 30.1% |
| + frozen Tesseract routing A + B | 8.4% / 29.3% | 12.3% / 30.1% |
| + frozen routing + serial-dash rule (recommended pipeline) | **8.2% / 28.7%** | **12.3% / 30.1%** |

Routing mostly repairs digit-only lines (test CER 29.0% to 19.1%, FBR 40.8% to 14.4%) and English-only lines (78.4% to 15.9%). A monitor-set check (56 digit-only lines) had suggested the opposite, and was wrong on test: small subgroups cannot overrule a rule frozen on 1,067 val lines.
The recommended pipeline was chosen after seeing test numbers, so confirm it on new held-out pages.

- The fine-tuned model alone beats the frozen hybrid on both sets. On AJK test the gain is large, but part of it is familiarity with the issuer's wording; the FBR result is the fair generalisation estimate (WER 35.8% to 30.1%).
- Digit/English lines still need Tesseract: the recommended pipeline applies the frozen A+B routing plus the serial-dash rule (chosen after seeing test numbers — confirm on fresh held-out pages).
- One run, one checkpoint, no confidence intervals yet.

### 7.4 Known weaknesses

- **Serial-number label conflict.** The same printed mark (number plus short dash, the Urdu full stop `۔`) is labelled
  `N-` in 85 val lines (hand-typed corrections) and `N۔` in 42; in test it is `N۔` 49 times against `N-` twice. The model
  learned the hyphen, which explains most of the digits_only result and will cost points on test. Listed as V6 in
  `07_data_audit_and_verification_list.md`; needs a person to confirm on a sample of crops before labels change.
- Dates inside long lines (`01-8-25` read as `S7---25`), very long lines with many words, Latin words inside Urdu
  (`www.ajkbise.net` read as `www.seiep`).
- Only 817 own training lines and two Nastaliq fonts in the synthetic data.

---

## 8. What happens next

```mermaid
flowchart LR
    A["Frozen test run<br/>notebook 05 on Kaggle"] --> B["Score with eval_ocr.py<br/>--verified, raw and with N-to-N۔ rule"]
    B --> C{"Better than hybrid<br/>on test and test_unseen?"}
    C -->|yes| D["Word-list decoding,<br/>fix labels (V6), run 2"]
    C -->|no| E["More confirmed real lines,<br/>then TrOCR comparison"]
    D --> F["Layout detector (mAP)"]
    E --> F
    F --> G["Field extraction + F1<br/>region links"]
    G --> H["LLM correction:<br/>fixed vs introduced"]
    H --> I["Clean vs low-res vs photo"]
```

| Step | Status |
|---|---|
| Frozen test and test_unseen predictions (`notebooks/05_utrnet_final_test_kaggle.ipynb`) | done on Kaggle 2026-12-09 |
| Official score with `eval_ocr.py --verified`, with and without the serial-dash rule | done 2026-12-10 (`results/ocr/final_ft_*_verified.report.md`) |
| FT + Tesseract routing + serial-dash (recommended pipeline) | done 2026-12-11; confirm on `test_unseen_web` |
| Confirm V6 and fix val labels; add `N۔` lines to the synthetic corpus | needs a person to check crops |
| Fix effective batch (pick a micro-batch that divides the batch) | small code change |
| Open verification items: V3 (343 val lines), V4 (4 FBR lines without boxes), V5 (spacing rule), 459 unverified train lines | open |
| Annotate the 131 new web pages | not started |
| Layout detector, field extraction, LLM correction, capture-type comparison | not started |

---

## 9. File map

| What | Where |
|---|---|
| Project overview and baseline results | `PROJECT_DOCUMENTATION.md` |
| Rules, phase table, dated log | `docs/05_progress_log.md` |
| Word-level annotation plan | `docs/06_word_annotation_plan.md` |
| Data audit and verification list (V1 to V9) | `docs/07_data_audit_and_verification_list.md` |
| TrOCR plan (later comparison) | `docs/08_trocr_finetuning_plan.md` |
| UTRNet fine-tuning plan | `docs/09_utrnet_finetuning_plan.md` |
| Fine-tuning script | `scripts/utrnet_ft.py` |
| Pack builder (Colab/Kaggle upload) | `scripts/make_colab_pack.py` → `pack/` |
| Notebooks: 01 aligner, 02 TrOCR, 03 UTRNet Colab, 04 UTRNet Kaggle, 05 final test Kaggle | `notebooks/` |
| Synthetic data, bidi, corpus | `scripts/synth_render.py`, `synth_corpus.py`, `bidi_visual.py` |
| Scoring | `scripts/eval_ocr.py` (use `--verified data/annotations/verified_lines.tsv`) |
| Verified text | `data/annotations/verified_lines.tsv` |
| Frozen baseline config and reports | `results/ocr/` |
| Run 1 checkpoint and history | `models/utrnet_ft_run1/` (checkpoints git-ignored) |
| Early pretrained-UTRNet runs and superseded reports | `archive/old_utrnet_runs/` (see its README) |