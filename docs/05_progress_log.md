# Project Rules and Progress Log

This file is the team's single record of what is decided, what is done and what comes next. Update it **in the same
sitting as the work**, never afterwards from memory. Each entry has a date, what was done, the command or file, the
result with its caveat, and who did it.

## 1. Rules

### Data and ground truth
1. **Originals are never edited.** Raw files, `lines.tsv`, the original gold and raw model predictions stay as they are.
   Corrections go into separate, versioned files (for example `verified_lines.tsv`).
2. **Ground truth is what is printed.** Western digits stay Western, Urdu digits stay Urdu, English stays English, in
   reading order, in the same place. Nothing is converted or translated in the labels. See `06_word_annotation_plan.md` §4.
3. **No model output is ground truth until a person has checked it against the image.** (Lesson from review batch b4,
   where 316 of 358 "corrections" were UTRNet's own output.)
4. **Personal data:** names with roll numbers, CNICs, result lists, ID cards or private contact details are excluded.
   Officials named in their official role are fine. Check images before annotating.
5. **Every number carries its reference.** Say whether a score is against verified or unverified text, which split, how
   many lines, and which lines were excluded.

### Splits and evaluation
6. **Split by document, and by issuer for new sources.** No issuer or near-duplicate appears on both sides.
7. **`test`, `test_unseen` and `test_unseen_web` are never used for training, tuning or choosing thresholds.** Word boxes
   and synthetic text must not come from them.
8. **Freeze before testing.** Settings are fixed on validation data, saved in a config file, then the test run happens once.
9. **Compare systems on identical lines**, with the same normalisation (`eval_ocr.py`).
10. **Report separately by content type** (Urdu only, Urdu + digits, Urdu + English, digits only, English only) and by capture
    type (scan, photo, digital, low resolution).

### Working method
11. **Plan first, then build.** A phase starts when its plan is written here with a "done when" test.
12. **One change at a time**, with the command that reproduces it saved in `scripts/`.
13. **Heavy and regenerable data is git-ignored** (synthetic images, rendered pages, packs). Scripts and small tables are committed.
14. **A changed plan is a logged decision** with the reason, not a silent edit.
15. **Check visually.** A passing consistency check is not proof that boxes or text are right. Look at images.

## 2. Phase status

| # | Phase | Status |
|---|---|---|
| 1 | Data collection, triage, splits (684 documents, 789 pages) | Done |
| 2 | Page annotation (layout, 4 fields), 239 human + Gemini for the rest | Done; 550 pages machine-generated |
| 3 | Line crops and line text, 5,407 lines | Done |
| 4 | Baselines on lines: UTRNet, Tesseract, hybrid | Done |
| 5 | Human verification of line text: val 1,067, test + test_unseen 3,330 usable | Done; 343 val lines and 14 test lines pending |
| 6 | Frozen run on test / test_unseen, scored on verified text | Done (hybrid 13.8% CER / 49.6% WER on test) |
| 7 | More public documents: 126 downloaded, 122 triaged to `data/interim_web/` | Done; unannotated |
| 8 | Synthetic line generator (fonts, mixed script, degradation, exact word boxes) | Done; set of 3,000 lines tested |
| 9 | **Word-level ground truth** (plan in `06_word_annotation_plan.md`) | Aligner run in progress; review not started; no longer blocks phase 10 |
| 9b | **Data audit and verification list** (`07_data_audit_and_verification_list.md`) | Done; team verification (V1 to V9) open |
| 10a | **Fine-tune UTRNet-Large + public datasets** (`09_utrnet_finetuning_plan.md`), first OCR model to try | **Done.** Run 1 (Kaggle T4): monitor WER 61.2%→32.1%. Verified test: FT alone 9.5%/30.3%, FBR 12.9%/30.1%. **Recommended pipeline** FT+Tesseract A+B+serial-dash: test **8.2%/28.7%**, FBR **12.3%/30.1%**. Confirm routing on `test_unseen_web` when annotated |
| 10b | Fine-tune TrOCR on Urdu Nastaliq (`08_trocr_finetuning_plan.md`), later comparison | Code and notebook ready and CPU-tested; not scheduled |
| 11 | Layout detector (mAP@0.5) | [YOLO field ensemble](../reports/layout_analysis_report.md): 62.2% validation mAP50, text_line AP50 91.6%; field review needed before freeze |
| 12 | Field extraction and field F1, values linked to image regions | [Validation scores](../results/fields/val/report.md) for the four fields with source boxes; not a frozen test result. |
| 13 | LLM correction, with errors fixed and introduced counted | Guarded Gemini correction is an optional stage in the web pipeline; counted evaluation already reported on `llm-error-correction` |
| 14 | Clean vs low-resolution vs phone-photo comparison | Done on frozen `final_ft_c1s` verified lines; see `results/ocr/capture_compare.report.md` |

## 3. Log

### 2026-11 (before this log)
- Phases 1 to 6 as described in `PROJECT_DOCUMENTATION.md` §4 to §12 and `04_test_ground_truth_verification.md`.

### 2026-12-02 to 2026-12-05
- **Direction decisions.**
  - Original idea was a from-scratch OCR. Changed to fine-tuning a pretrained TrOCR, because a from-scratch model on
    about 1,000 real lines is unlikely to beat the UTRNet baseline (13.8% CER). UTRNet and Tesseract stay as baselines only.
  - Word-level boxes are wanted by the team for training and error analysis. They are not in the course brief, so they
    must not delay layout, fields or LLM correction.
- **Bidi check.** Converting reading order to visual order with the standard algorithm round-trips only 85.9 to 89.6% of
  mixed lines, because it reverses dates (`10-12-2021` becomes `2021-12-10`). The notices print dates left to right.
  Added `scripts/bidi_visual.py`, which follows the printed convention; it matched the browser's word order on 929 of 929
  synthetic lines.
- **New documents.** `urdu_nastaliq_candidates.csv` (275 candidates) -> `scripts/download_candidates.py` -> 126 downloaded,
  22 skipped because robots.txt forbids it (BISE Multan 20, BISE Peshawar 2). Hash check: 126 of 126 match.
- **Triage of new documents.** `scripts/triage_new.py` (separate from `triage.py`, so existing page ids do not change).
  Reviewer removed 7 pages; 131 pages remain: 103 train, 28 `test_unseen_web` from 6 held-out issuers. No near-duplicate
  of any existing page; no issuer on both sides. Pages are not yet annotated.
- **Synthetic data.** `scripts/synth_corpus.py` + `scripts/synth_render.py`: Urdu Wikipedia pieces plus notice templates,
  rendered in Chromium (real Nastaliq shaping), with degradation and exact word boxes. 76 lines matching val/test text
  were removed; 0 verbatim matches remain.
- **CTC aligner notebook** (`notebooks/01_ctc_aligner_colab.ipynb`): trains a small from-scratch CRNN/CTC and forces the
  verified text onto each line image to get proposed word boxes. Bugs found while running on Colab: relative file URL
  (fixed), silent retry loop (fixed). Run in progress.

### 2026-12-05  Data audit and change of approach
- What: read all docs and scripts; measured where word errors come from; listed gaps and a verification list.
- How: analysis over `results/ocr/hybrid_final_*.tsv` vs `verified_lines_excl_pending14.tsv`; details in
  `07_data_audit_and_verification_list.md`.
- Result: on test, 83% of word errors are ordinary Urdu words (42.8% of Urdu words wrong); digits, English and mixed tokens
  together cause about 15%. Val vocabulary is only 1,998 distinct words. First analysis was wrong because quote
  characters made the parser drop about 700 test lines; fixed with `csv.QUOTE_NONE` (rule added in doc 07 §4).
- Decision: digits and English stay as printed (team confirmed). Priority is exact Urdu words: more real checked Urdu lines
  first, spacing rule, then fine-tune TrOCR. Word boxes continue but no longer gate fine-tuning.
- Next: team works through the verification list (doc 07 §5); aligner run finishes and its output is kept as proposals.
- By: Claude, with team input.

### 2026-12-05  V1 re-check sheet and aligner run
- What: prepared the 14-line human check (V1) and received the team's first answers.
- How: `data/review/human_check_v1/`. The first answer file (`v1_answers_old_broken.tsv`) lost its quoting when saved,
  so multi-line Urdu cells split across rows and columns shifted (a `17` landed in the status column). It was not
  applied. Replaced by `v1_answers.xlsx` (crop image beside each row, status dropdown).
- Result: V1 not yet applied; no verified data changed.
- Lesson: do not collect answers in TSV files that contain multi-line text; use the Excel sheets.
- Also: team reports the aligner notebook run finished. Its output (`word_boxes.tsv`, `ckpt/best.pt`, `charset.json` in
  the Drive folder `aligner_run1`) is not in the project folder yet. Next: copy to `data/word_boxes/` and measure box
  quality before anyone reviews boxes (plan 06 §3).
- By: Claude, with team input.

### 2026-12-05  Aligner run 1: word boxes checked
- What: checked `word_boxes.tsv` from the Colab aligner run. Moved to `data/word_boxes/aligner_run1_word_boxes.tsv`
  (and the 148 MB `synthetic_clean.tar` to `data/synthetic/`, git-ignored). `ckpt/best.pt` and `charset.json` were not
  copied; not needed yet.
- Result (automatic checks): 4,302 of 4,378 verified lines aligned (98.3%); 76 failed (val 15, test 33, test_unseen 28).
  39,456 words. Box count equals token count on every aligned line; 0 boxes outside the crop; 7 tiny boxes; 2 heavily
  overlapping neighbour pairs. Median confidence: val -0.043 (the aligner trained on 80% of val pages, so val looks
  better than it is), test -0.129, test_unseen -0.135.
- Result (visual check, 9 typical + 9 lowest-confidence test lines): typical lines have plausible but loose boxes
  (some too wide or shifted by part of a word); not accurate enough to treat as ground truth. The lowest-confidence lines
  are mostly crops containing two or three lines of text, or handwriting; alignment cannot work on those.
- Decision: boxes are proposals only. Low confidence mostly signals a bad line crop, so the review queue must first
  separate "bad crop" from "bad boxes". Real-line IoU has not been measured; needs the 100-line gold set (plan 06 §3).
- Open: the aligner's synthetic-line IoU and monitor CER (printed by the notebook) have not been recorded here.
- By: Claude.

### 2026-12-05  V1 done: the 14 pending test lines resolved
- What: the team filled `data/review/human_check_v1/v1_answers.xlsx` (14 lines). 12 were multi-line or partial crops and
  are now `exclude`; 2 digit fixes: `AJK_0049_p02_L02` `(iv) 64` -> `(iv) 49`, `AJK_0274_p02_L01` `(iv) =` -> `(iv) 17`.
- How: answers -> `data/review/gt_fixes/fix_024_v1_human_check.json` -> `apply_gt_fixes.py` (14/14 applied, dry run
  first) -> `merge_review.py` for test + test_unseen. Backup of the previous `verified_lines.tsv` kept outside the repo.
  Check after the merge: exactly 14 rows changed, 0 added or removed, val rows untouched (1,067 usable, 15 conflicts).
- Result: the 14-line exclusion is no longer needed. Rescored with the full `verified_lines.tsv` (reports
  `results/ocr/final_test_verified_v2.report.md`, `final_test_unseen_verified_v2.report.md`): test 2,495 lines, hybrid
  13.8% CER / 49.6% WER (UTRNet w800 15.7% / 51.3%); test_unseen 823 lines, hybrid 13.8% / 35.2%. Same numbers as the
  earlier reports to one decimal. No model, threshold or routing changed. Older reports kept as the superseded record.
- Note: 12 of the 14 had been scored before (as pending they were excluded; as `exclude` they still are), so this
  changes the count only by +2 lines (2,493 -> 2,495).
- By: Claude, from the team's answers.

### 2026-12-06  V2 done: 15 val conflicts merged
- What: merged the filled adjudication sheet `data/review/val_adjudication_b1_reviewed.xlsx` (reviewer Aleena Ahmed,
  2026-11-29): 14 corrected, 1 illegible.
- How: previewed the merge in a scratch folder, then ran `merge_review.py` with the three val batch sheets
  (`val_review_b1_reviewed`, `val_review_b2_reviewed_v2`, `reviewd_b3`) plus the adjudication sheet. Backups of
  `verified_lines.tsv`, `review_conflicts.tsv` and `review_agreement.json` kept outside the repo.
- Check: 16 val rows changed (15 conflicts resolved; 1 double-reviewed line with identical text, status label flipped);
  0 rows added or removed; test and test_unseen rows untouched (2,495 and 822 usable); conflicts left: 0.
- Result: val usable lines 1,067 -> 1,081. Rescored (`results/ocr/final_val_verified_v2.report.md`): hybrid 14.6% CER /
  53.9% WER (was 14.5% / 53.8%); UTRNet w800 15.3% / 54.5% (was 15.2% / 54.5%). Differences are within 0.1 point.
  The frozen configuration was chosen on the old val reference; it was not re-tuned.
- Still open: 343 val lines (batch b4 re-review). The sheet `val_rereview_b4_b1.xlsx` is blank. The original b4 review was
  rejected because 316 of 358 corrections matched UTRNet's output; no human-reviewed b4 file is in the project.
- By: Claude.

### 2026-12-06  TrOCR fine-tuning code and notebook written (phase 10)
- What: `scripts/ocr_trocr.py` and `notebooks/02_trocr_finetune_colab.ipynb`; plan in `08_trocr_finetuning_plan.md`.
  Pack rebuilt (now includes `ocr_trocr.py`, reads `verified_lines.tsv`; val 1,081 / test 2,495 / test_unseen 818 lines).
- Tested on CPU only (a few steps): model build, train, evaluate, save/reload (identical weights), predict. Two bugs found
  and fixed (image-size check in the encoder; unloadable save format). No GPU run, no accuracy result.
- Decision: V3 (343 val lines) does not block fine-tuning; training uses 80% of the 1,081 verified val lines plus synthetic
  data, monitored on the other 20% of val pages. More real data comes from a confirm-only review (doc 07 §3).
- Environment note: `transformers` and `sentencepiece` were installed into the Python environment that also runs UTRNet
  (`.venv-utrnet`). UTRNet was not re-run afterwards.
- By: Claude.

### 2026-12-06  Decision: fine-tune UTRNet first, with public datasets; TrOCR later
- Decision (team): fine-tune UTRNet-Large first and use public Urdu datasets; make sure it does not overfit and generalises to
  unseen data; keep the TrOCR fine-tune (doc 08) as a later comparison. Reason: UTRNet already reads Urdu; it is CTC-based
  (README: HRNet + DBiLSTM + CTC), not a TrOCR model, and its strength comes from its datasets.
- What: `scripts/utrnet_ft.py`, `notebooks/03_utrnet_finetune_colab.ipynb`, plan `09_utrnet_finetuning_plan.md`.
  Pack rebuilt (117 MB): now includes the UTRNet model code (no weights), `eval_ocr.py` and friends.
- Found while building: (1) official `train.py` drops labels over 100 characters, which is 19% of our lines; (2) UTRNet's
  `HRBlock` modifies a tensor in place, breaking `backward()` on current PyTorch; patched without changing outputs (max logit
  difference 0.0); (3) the pack's line crops differed slightly from the project's (rounded vs truncated coordinates, gray vs
  RGB), which changed 5 of 12 baseline predictions; fixed, now 16/16 identical to the earlier per-line predictions.
- Tested on CPU only (a few steps). No GPU run, no accuracy result. Public dataset downloads not tested.
- Open: licence, format and size of the public datasets; the run itself.
- By: Claude.

### 2026-12-06  First Colab run: out of GPU memory (fixed)
- What: the quick test in `03_utrnet_finetune_colab.ipynb` failed with CUDA out of memory on a T4 (15 GB): batch 16 at width
  800 does not fit. Earlier a Drive-wide recursive search also made the pack-loading cell hang (fixed: 3-level search).
- Fix: `utrnet_ft.py` now trains in smaller pieces with gradient accumulation (effective batch unchanged) and picks the piece
  size automatically; new setting `MICRO_BATCH` (None = automatic). Tested on CPU (2 x 2 accumulation); GPU probe not yet run.
- Next: rerun from the quick test (restart the runtime first so the old memory is freed), then the full run.
- By: Claude.

### 2026-12-06  Colab GPU full: Kaggle version of the UTRNet notebook
- What: the Colab GPU runtime was unavailable, so the same fine-tuning was prepared for Kaggle. New `notebooks/04_utrnet_finetune_kaggle.ipynb`
  (generated from notebook 03; only the environment cells differ: files come from an attached Kaggle Dataset, results go to
  `/kaggle/working`, scratch to `/kaggle/temp`). `finetune()` has a new `time_budget_s` argument: training stops after the epoch that
  would pass the budget (default 10 h; Kaggle sessions end at 12 h) and `best.pt` is kept.
- Upload set: `pack/kaggle_upload/` = `nastaliq_colab_pack.zip` (rebuilt, contains the new `utrnet_ft.py`), `best_norm_ED.pth`
  (UTRNet-Large weights, 190 MB) and `synthetic_clean.tar` (16,000 synthetic lines, 148 MB). Weights and tar are in the dataset so the run
  needs no Internet; Internet is only needed for the public datasets (gdown).
- Tested on the PC (CPU): the notebook's input-finding, pack extraction, weights and tar cells; a 3-epoch run stops on the time budget.
  Not tested: Kaggle itself, GPU speed, the P100 with the installed PyTorch (the notebook checks and says to switch to T4 x2 if it fails).
- Decision / next: run on Kaggle (commit run for the long training), send back the epoch lines, section 6 table and examples.
- By: Claude.

### 2026-12-06  First Kaggle run: quick test failed on the weights path (fixed)
- What: setup, 30,000 synthetic lines (rendered, the tar was not in the dataset) and both public sets loaded fine on a T4 (UTRSet-Real 10,984
  lines: train 8,930 + test 2,054; UPTI 10,061; 0 equal-text removals). The quick test then stopped with `FileNotFoundError ... saved_models/UTRNet-Large/best_norm_ED.pth`.
- Cause: the quick-test and training cells did not pass `weights=WEIGHTS` to `finetune()`, which then looked in the default folder. Weights were found
  in the dataset but never handed over. (On Colab it only worked when the weights had been downloaded to the default folder.) Notebook bug, not a script bug.
- Fix: both calls now pass `weights=WEIGHTS` in notebooks 03 and 04. No pack rebuild or dataset re-upload needed; re-import the notebook.
- Note: the dataset did not contain `synthetic_clean.tar`, so 30,000 lines were rendered again (about 10 minutes). Adding the tar to the dataset saves that.
- By: Claude.

### 2026-12-07  UTRNet fine-tune run 1 (Kaggle T4): results and a label problem
- What: notebook 04, commit run, 8 epochs (early stop), 33,600 s (9.3 GPU hours). Mixture per step: own 817 lines 25%, synthetic 29,982 lines 30%,
  public 21,045 lines (UTRSet-Real train+test splits, UPTI) 45%. Output in `/kaggle/working/utrnet_ft_run1` (best.pt = epoch 5).
- Result on the **monitor set** (257 lines, held-out val pages; it also picked the checkpoint, so slightly optimistic):

| | pretrained CER / WER | epoch 5 CER / WER |
|---|---|---|
| ALL (257) | 18.4% / 61.2% | **12.0% / 32.1%** |
| urdu_only (91) | 16.0% / 58.3% | 11.6% / 34.2% |
| urdu+digits (83) | 16.0% / 59.8% | 9.0% / 29.0% |
| urdu+latin (24) | 20.6% / 65.2% | 12.1% / 29.2% |
| digits_only (56) | 65.3% / 83.9% | 62.9% / 75.0% |
| latin_only (3) | too few to read | |

  Monitor WER by epoch: 39.5, 35.2, 34.6, 37.2, **32.1**, 32.6, 32.3, 32.8. Epochs 6 to 8 did not improve (differences of 1 to 2 points are noise on 257 lines).
- Overfitting check: probe CER (own training lines) 2.9% vs monitor CER 12.0%, ratio 0.24, warning fired from epoch 2. The model fits its training lines
  much better than new pages, but monitor WER still fell until epoch 5, so this is a generalisation gap, not a failure. Monitor pages come from the same
  issuer as the training pages: the FBR `test_unseen` run is still the real check.
- Numbers must not be compared with the test results: pretrained WER is 61.2% on the monitor set and 51.3% on test, so the sets differ in difficulty.
- **Problem found: inconsistent label for the same printed mark.** Numbered lines are printed `2۔` (digit + Urdu full stop, drawn as a short dash).
  In the verified val labels 85 serial-only lines are written `N-` (ASCII hyphen; all 85 have status `corrected`, i.e. typed by hand) and 42 are written `N۔`;
  at line start 60 lines have `N- text` and 100 have `N۔ text`. In test it is 49 `N۔` against 2 `N-`. The model learned the hyphen (the monitor examples show
  `5۔` read as `5-`, `21۔` as `21-`), which explains most of the digits_only result and will cost points on test, where the reference uses `۔`.
  The synthetic corpus has no digit + `۔` at all.
- Smaller finding: the run used effective batch 24, not 16 (micro-batch 12 x 2 accumulation steps; the code rounds the number of pieces up). Not harmful, but the
  config says 16. Fix: pick a piece size that divides the batch.
- Still weak: dates inside long lines (`01-8-25` read as `S7---25`), very long lines with many words (merged or dropped words), digits-only lines, the Latin word run `Online Account`.
- Decision / next: (1) download `utrnet_ft_run1` from the Kaggle Output tab to `models/utrnet_ft_run1/`; (2) run the frozen test and test_unseen predictions once
  with `best.pt` and score with `eval_ocr.py --verified`; report raw and with a documented rule that maps a leading `N-` to `N۔`; (3) fix the val labels (rule
  above, listed as V6 in doc 07) and add `N۔` serial lines to the synthetic corpus before any second run.
- By: Claude.

### 2026-12-08  Run 1 checkpoint received; frozen test run prepared for Kaggle
- What: `results.zip` from Kaggle contains `best.pt` and `last.pt` (190 MB each), `config.json`, `history.json` and the section 6 plot. Unpacked to
  `models/utrnet_ft_run1/` (checkpoints are git-ignored now). The zip holds no test predictions (`RUN_FINAL_TEST` was False, as intended).
  `history.json` matches the log of 2026-12-07 (9 entries: baseline + 8 epochs; best epoch 5, monitor WER 32.1%).
- Checked: `best.pt` loads on the PC and reads lines correctly (24 val lines, which are training pages, so this is a sanity check and not a result).
  CPU speed is 5.3 s per line, so test + test_unseen (3,313 lines) would take about 5 hours here: run it on Kaggle GPU instead.
- New: `notebooks/05_utrnet_final_test_kaggle.ipynb`. Predicts test and test_unseen for the fine-tuned and the pretrained model on the same crops, same seeds;
  writes `final_{finetuned,pretrained}_{test,test_unseen}.tsv`. Upload set for the checkpoint: `pack/kaggle_upload_ft/` (`best.pt`, `config.json`).
  The official score is `eval_ocr.py --verified data/annotations/verified_lines.tsv` on those files, with and without the `N-` to `N۔` rule (doc 07, V6).
- Frozen: settings of run 1 (epoch 5 checkpoint). Nothing is tuned after seeing test numbers.
- By: Claude.

### 2026-12-09  Kaggle final-test notebook, version 1 failed (fixed)
- What: notebook 05 stopped at the weights cell with `max() iterable argument is empty`. Setup before it was fine (pack found, T4 works).
- Cause: the attached dataset (`evaluation`) holds the pack and the checkpoint but not `best_norm_ED.pth` (pretrained weights are in the older `utr-net` dataset),
  and the notebook required both. Notebook design error, not a model problem.
- Fix: the pretrained weights are now optional (looked up in any attached dataset, else downloaded with gdown if Internet is On, else the run continues with the
  fine-tuned model only). The cell also prints which `.pt` / `.pth` / `config.json` files it can see. Re-import the notebook; the dataset needs no change.
- By: Claude.

### 2026-12-09  Overview document written
- What: `docs/10_architecture_and_history.md`: target architecture, data and training diagrams, every attempt so far with its outcome, the bugs met and fixed,
  current numbers with their caveats, next steps, file map. No code or data changed.
- By: Claude.

### 2026-12-09  Frozen test run on Kaggle: first (provisional) numbers
- What: notebook 05 ran on a Kaggle T4 (35 min for 6,626 predictions; about 0.3 s per line). Fine-tuned `best.pt` (epoch 5, settings frozen after run 1) and the pretrained
  weights predicted the same crops with the same per-line seeds. Files: `final_{finetuned,pretrained}_{test,test_unseen}.tsv`, still on Kaggle (Output tab).
- Quick-look scores printed by the notebook (pack reference text, light normalisation; **not** the official `eval_ocr.py --verified` score):

| | test (2,495 lines) CER / WER | test_unseen FBR (818 lines) CER / WER |
|---|---|---|
| pretrained UTRNet w800 | 15.7% / 51.3% | 15.5% / 36.4% |
| **fine-tuned (epoch 5)** | **9.5% / 30.3%** | **13.6% / 30.7%** |
| frozen hybrid (UTRNet + Tesseract), earlier official score | 13.8% / 49.6% | 13.8% / 35.2% |

- Checks: the pretrained row on test equals the earlier official score (15.7% / 51.3%) to one decimal, so the Kaggle pipeline (GPU, pack crops, per-line seed) reproduces the
  baseline. On test_unseen the quick look gives 15.5% / 36.4% for pretrained against the official 14.7% / 35.5%: the quick look uses 818 lines (the official score has 823)
  and a lighter normalisation, so the official rescoring is needed before quoting any FBR number.
- Reading: on AJK test the gain is large (WER 51.3% to 30.3%), but test pages come from the same issuer as the training pages and share boilerplate wording, so part of
  it may be vocabulary and template familiarity. The FBR set (different issuer and layout) is the fair generalisation check: smaller gain, WER 36.4% to 30.7%, CER 15.5% to 13.6%.
  The fine-tuned model alone is compared with the hybrid (which adds Tesseract on digit and English lines); a fine-tuned + Tesseract hybrid has not been tried.
- Next: download the four TSVs into `results/ocr/`, score with `eval_ocr.py ... --verified data/annotations/verified_lines.tsv` (raw, and with the `N-` to `N۔` rule of doc 07 V6),
  write the verified report and replace the provisional numbers above.
- By: Claude.

### 2026-12-10  Frozen test run scored on verified text (official numbers)
- What: the four prediction files from Kaggle (notebook 05) were copied to `results/ocr/` and scored with
  `python scripts/eval_ocr.py <pretrained.tsv> <finetuned.tsv> --verified data/annotations/verified_lines.tsv`. Reports:
  `results/ocr/final_ft_test_verified.report.md`, `results/ocr/final_ft_test_unseen_verified.report.md`. Reference: human-verified text; test 2,495 lines, test_unseen 818 lines
  (823 verified, 5 not in the pack: 4 without a box and one empty after cropping); nothing excluded by heuristic.
- Result (official):

| System | test CER / WER / exact | test_unseen (FBR) CER / WER / exact |
|---|---|---|
| UTRNet w800 pretrained | 15.7% / 51.3% / 19.9% | 14.8% / 35.8% / 39.0% |
| **UTRNet fine-tuned (run 1, epoch 5)** | **9.5% / 30.3% / 26.7%** | **12.9% / 30.1% / 42.7%** |
| + serial-dash rule (`scripts/serial_dash_rule.py`) | 9.3% / 29.5% / 29.9% | 12.9% / 30.1% / 42.7% |
| Frozen hybrid (pretrained + Tesseract), earlier score on 823 lines | 13.8% / 49.6% / 28.8% | 13.8% / 35.2% / 41.3% |

  The quick look in the Kaggle notebook matched the official test numbers (9.5% / 30.3%); on FBR the official scoring gives 12.9% / 30.1% (quick look 13.6% / 30.7%, lighter normalisation).
- By content (test; fine-tuned vs pretrained, CER / WER): urdu_only (894) 4.0% / 23.3% vs 6.9% / 39.2%; urdu+digits (722) 7.9% / 31.9% vs 14.9% / 52.9%;
  urdu+latin (285) 13.6% / 30.8% vs 20.7% / 59.0%; digits_only (490) 29.0% / 69.1% vs 64.1% / 87.0%; latin_only (104) 78.4% / 87.8% vs 86.4% / 111.3%.
  By capture type (test): photo (1,088) 6.4% / 25.5%, scan (1,407) 11.9% / 34.0%.
- By content (FBR): urdu_only (464) 4.0% / 20.1% vs 4.4% / 24.2%; urdu+digits (67) 12.8% / 37.6% vs 14.5% / 39.7%; urdu+latin (174) 22.3% / 40.0% vs 25.9% / 48.1%;
  digits_only (99) 40.8% / 38.9% vs 54.7% / 50.0%; latin_only (13) 80.0% vs 83.3%.
- Reading:
  1. The fine-tuned model alone beats the frozen hybrid on both sets in WER (30.3% vs 49.6% on test, 30.1% vs 35.2% on FBR) and in CER.
  2. The large gain on AJK plain Urdu (WER 39.2% to 23.3%) shrinks on FBR (24.2% to 20.1%, CER 4.4% to 4.0%). So a good part of the AJK gain is issuer familiarity
     (same boilerplate and vocabulary as the training pages). The FBR gain, WER 35.8% to 30.1%, is the fair generalisation estimate, and it comes mostly from lines with digits and English.
  3. The remaining errors are mostly in digit-only and Latin-only lines, where the hybrid's Tesseract path was much better (hybrid CER 19 to 20% on digits-only, 19% on English-only on test)
     than the fine-tuned model alone (29.0% and 78.4%). Not yet combined.
  4. Serial-dash rule: 478 of 2,495 test lines start with `N-` in the fine-tuned output and are changed (2 of 818 on FBR). Effect: test WER 30.3% to 29.5%, exact lines 26.7% to 29.9%. The
     rule was derived from the val labels (doc 07 V6) before looking at test; it still needs the person sign-off on the label convention before it is part of the pipeline.
- Caveats: one training run, one checkpoint (chosen on the monitor set), model alone. Monitor 257 lines. No confidence intervals yet (page-level bootstrap not run).
- Next: a fine-tuned + Tesseract routing rule chosen on held-out monitor lines (not on test); V6 sign-off; decide on run 2 (doc 10 §8).
- By: Claude.

### 2026-12-11  Routing fine-tuned UTRNet with Tesseract: protocol (written before any result)
- Why: after fine-tuning, digit-only and English-only lines are the main remaining errors (test CER 29.0% and 78.4%; the old hybrid had 19 to 20%).
- Rule for this experiment (rules 7, 8): the routing rule is chosen on the 257 **monitor** lines only (held-out val pages, never trained on), then applied **once** to test and test_unseen
  using the existing Tesseract `eng` predictions (`results/ocr/tesseract_eng_{test,test_unseen}.tsv`). Val lines outside the monitor pages are training pages for the fine-tuned model and must not be used.
- Candidates, fixed now: (0) no routing; (1) frozen rules A + B with min_conf 70 (the 2026-11-20 config, unchanged); (2) rule A only; (3) A + B with min_conf 60; (4) A + B with min_conf 80.
  Selection metric: WER, then CER, on the monitor lines, reported with the content-type table. The monitor set has only about 56 digit-only and 3 English-only lines, so a difference of
  a few points is not decisive; if candidates are within noise, the frozen rule (1) is kept without change.
- Step 1: fine-tuned predictions for the monitor lines on this PC (`scripts/predict_ft_monitor.py`, CPU, about 5 s per line, about 25 min). Output `results/ocr/ft_run1_monitor.tsv`.
- By: Claude.

### 2026-12-11  Routing experiment, step 2: monitor results
- What: fine-tuned predictions for the 257 monitor lines (`results/ocr/ft_run1_monitor.tsv`, CPU, about 25 min) combined with `tesseract_eng_val.tsv` by the pre-declared candidates
  (`combine_ocr.py`, unchanged) and scored with `eval_ocr.py --verified` (`results/ocr/monitor_routing.report.md`). Same lines for the pretrained model (`utrnet_large_w800_val_det.tsv`) and the old frozen hybrid.
- Result (257 monitor lines, CER / WER / exact):

| Candidate | ALL | digits_only (56) | latin_only (3) |
|---|---|---|---|
| (0) fine-tuned, no routing | 11.4% / 31.9% / 26.8% | 29.8% / 64.3% | 84.0% / 100% |
| (1) frozen rules A + B, min_conf 70 | 11.2% / 32.1% / 22.6% | **48.2% / 91.1%** | 21.0% / 16.7% |
| (2) rule A only | 11.2% / 32.1% / 22.6% | 48.2% / 91.1% | 21.0% / 16.7% |
| (3) A + B, min_conf 60 | 11.4% / 32.2% / 22.6% | not split out | |
| (4) A + B, min_conf 80 | 11.2% / 32.1% / 22.6% | not split out | |
| pretrained UTRNet / old hybrid | 18.4% / 61.2% / 15.2%; 17.4% / 61.1% / 11.7% | 65.3% / 83.9%; 53.9% / 101.8% | |

- Reading: the candidates tie on the overall numbers, but the tie hides opposite effects. The frozen rule sends all 56 digit-only lines to Tesseract and makes them much worse (CER 29.8% to 48.2%,
  exact lines 26.8% to 22.6%), while it fixes the 3 English-only lines (84.0% to 21.0%). After fine-tuning, UTRNet reads digit-only lines better than Tesseract did in the old hybrid, so the frozen rule
  (made for the pretrained model) should **not** be used with the fine-tuned model. This is a change of the plan's default (it said: keep the frozen rule if the candidates tie), made because the
  per-content table shows harm, not noise.
- Post-hoc candidate (5), disclosed as such (not in the pre-declared set): `scripts/route_ft_tesseract.py`, rule A': Tesseract only if UTRNet's output has no Urdu letter **and** Tesseract's output has at least 3 Latin letters
  (so digit-only lines stay with UTRNet). Monitor: 11.0% / 31.6% / 26.8% overall; routes 7 lines (the 3 English-only lines go to 20.0% CER, but 4 digit-only lines are also routed, digit-only 29.8% to 34.3%).
  The overall gain over (0) is 0.3 WER points: within noise on 257 lines.
- Limits: the monitor set has only 3 English-only lines, so it cannot validate any English rule on its own. Independent evidence for English routing: on the 51 English-only val lines, Tesseract `eng` had
  22.9% CER against 80.6% for UTRNet (doc 12.6 of PROJECT_DOCUMENTATION; Tesseract is not trained on our data, so that figure is not affected by the fine-tuning split). The fine-tuned model reads English-only
  lines at 78 to 84% CER on test and monitor.
- Decision: the **headline system stays the fine-tuned model alone** (no routing). Routing variants (1) and (5) are run once on test and test_unseen and reported next to it for information. Adopting any
  routing rule after seeing those numbers would be tuning on test; it needs fresh held-out lines (for example the 28 `test_unseen_web` pages once annotated, or more English-only lines from a new split).
- By: Claude.

### 2026-12-11  Routing experiment, step 3: test and test_unseen (informational) and a correction
- What: routing variants applied once to the fine-tuned predictions with the existing Tesseract `eng` predictions and scored with `eval_ocr.py --verified`
  (`results/ocr/final_ft_routing_test.report.md`, `final_ft_routing_test_unseen.report.md`, `final_ft_c1s_*.report.md`). Variants: c0 = fine-tuned alone; c1 = frozen rules A + B (`combine_ocr.py`, unchanged since 2026-11-20);
  c5 = post-hoc rule A' (`route_ft_tesseract.py`); s = serial-dash rule (`serial_dash_rule.py`).
- Result (CER / WER / exact lines):

| System | test (2,495) | test_unseen FBR (818) |
|---|---|---|
| fine-tuned alone (c0) | 9.5% / 30.3% / 26.7% | 12.9% / 30.1% / 42.7% |
| c0 + serial rule | 9.3% / 29.5% / 29.9% | 12.9% / 30.1% / 42.7% |
| c1: + frozen Tesseract routing A + B | 8.4% / 29.3% / 31.9% | 12.3% / 30.1% / 44.3% |
| c5: + routing A' (English only) | 8.5% / 29.4% / 27.9% | 12.3% / 29.8% / 43.6% |
| **c1 + serial rule** | **8.2% / 28.7% / 33.3%** | **12.3% / 30.1% / 44.3%** |
| old hybrid (pretrained + Tesseract), earlier score on 823 FBR lines | 13.8% / 49.6% / 28.8% | 13.8% / 35.2% / 41.3% |

  By content (test, CER): digits_only c0 29.0% -> c1 19.1% (c5 29.5%); latin_only c0 78.4% -> c1 15.9%, c5 13.8%. FBR: digits_only 40.8% -> 14.4% (c1); latin_only 80.0% -> 4.2% (c1), 2.1% (c5).
  Urdu-only and Urdu + digits lines are unchanged by routing (differences of 0.1 to 0.3 points).
- **Correction:** the monitor result of step 2 (frozen routing makes digit-only lines worse, CER 29.8% to 48.2%) did not hold on test (29.0% to 19.1%) or FBR (40.8% to 14.4%). The 56 monitor
  digit-only lines were not representative of the test digit-only lines (cause not investigated; one possibility is the mix of numbered-list lines, which this set could hold more of). My decision to drop the
  frozen digit routing was therefore wrong; the plan's original default (keep the frozen rule when candidates tie) would have been right. Lesson: a 56-line subgroup is too small to overrule a rule that was frozen on 1,067 val lines.
- Status of the numbers: the headline declared before test was "fine-tuned alone" (c0). The frozen routing (c1) and the serial rule use only rules fixed before this test run (routing frozen 2026-11-20; serial rule
  from val labels), so **c1 + serial rule is the recommended pipeline**, but my choice of it comes after seeing test numbers, so report c0 beside it, and confirm c1 + serial on fresh data (the 28 `test_unseen_web` pages
  once annotated). c5 stays a post-hoc variant and is not recommended on this evidence: it does not help digit-only lines and the gain over c1 is only on English-only lines.
- Remaining errors: digit-only lines (test WER 53.5% after routing), Urdu + English lines (test CER 13.6%, FBR 23.1%), and Urdu + digits (test WER 32.2%).
- By: Claude.

### 2026-12-11  One-page command with the fine-tuned model
- What: `scripts/ocr_image.py` (one page image, crude projection-profile line detection, then line OCR) now loads `models/utrnet_ft_run1/best.pt` by default when it exists
  (else the pretrained weights; `--weights` overrides) and applies the serial-dash rule (`--no-serial-rule` turns it off). The Tesseract routing is not part of this script.
- Test: `python scripts/ocr_image.py data/interim/images/AJK_0075_p01.png --out-dir results/single/AJK_0075_p01_ft` (a test-split page; 23 lines detected, CPU, a few minutes).
  Single-line headings and paragraph lines read well (for example the department header and the notification body lines); tables, multi-line blocks (merged by the projection-profile detector) and the
  small-print list items come out as garbage. That is a line-detection limit (no layout detector yet), not a recogniser result: the scored numbers use the annotated line boxes.
- By: Claude.

### 2026-12-11  Single-page OCR: garbled single letters traced to merged line crops; line detector improved
- Problem (user report): on `AJK_0075_p01` several output lines were isolated letters (`ا رن اری یں ر ا`) instead of words.
- Cause: not the recogniser. Every garbled line was a crop 1.8 to 7.8 times taller than the median line (multi-line paragraph blocks, whole table regions), because `ocr_image.py`
  cut the page at gaps in ink density only. A crop with several lines or table cells squeezed to height 32 is unreadable for a model trained on single lines. On crops of normal height the same model reads full words.
- Fix in `scripts/ocr_image.py` (no model change): remove table rules and borders; split bands taller than 1.9x the page's median line height at the deepest ink valley; split each row at blank gaps wider than
  2.2 line heights (table cells), read cells right to left; drop specks. Boxes went from 23 to 67 (49 rows). `.txt` output joins cells of one row with ` | `.
- Result on the same page: paragraphs and table cells now read as full words (for example the body paragraphs 01 to 09, the department header, the table headings and most date cells).
  Still wrong: English words inside Urdu text (`Online Account`, `Batch`, `Deactive`), the large stylised heading (notification), the grey-boxed late-fee note, and many numbers in the fee tables
  (digits in table cells). These are the known weak areas (Latin and digit lines); the Tesseract routing would help the English and digit-only cells and is not part of this script.
- Limit: still a projection-profile detector, not a layout model. Skewed photos, curved lines and handwriting will still be mis-cut. A trained line / layout detector remains phase 11.
- By: Claude.

### 2026-12-12  README and docs aligned with fine-tune results
- What: updated `README.md`, `PROJECT_DOCUMENTATION.md`, and docs `01`, `02`, `05` (phase table), `08`, `09`, `10` so the
  headline stage and numbers match fine-tune run 1 and the recommended FT + Tesseract + serial-dash pipeline
  (test 8.2% CER / 28.7% WER; FBR 12.3% / 30.1%).
- How: documentation-only edit on `main` content; no model or data change.
- By: Aleena Ahmed.

### 2026-12-19  Phase 11: page layout and OCR evidence baseline
- What: exported the eight semantic classes on all pages and trained `text_line` separately on
  the 10 pass-2 training pages (601 lines). Reused the verified local semantic checkpoint.
- How: `scripts/export_layout_annotations.py`, `validate_layout_dataset.py`, `train_layout_yolo.py`,
  `evaluate_layout.py`, `predict_layout.py`, and `ocr_image.py --layout`. Commands, checkpoint
  paths and settings are in the [layout report](../reports/layout_analysis_report.md).
- Result: 789 pages and 12,473 boxes. Combined validation on 32 pages (31 with line boxes):
  49.3% mAP50, 26.3% mAP50:95 against mixed-source layout annotations, not verified OCR text.
- Decision / next: 3/30 date matches. Review the [74 flagged pages](../reports/layout/field_review.json),
  improve small-field detection, then freeze before any held-out layout scoring. Word detection stays separate.
- By: coding assistant on `feature/layout-analysis`.

### 2026-12-19  Phase 11: source-matched training and multiscale inference
- What: fine-tuned the region checkpoint for 20 epochs on 136 Label Studio-route training pages.
  Fused predictions at multiple resolutions, then trimmed excess vertical padding from lines.
- How: `scripts/evaluate_layout.py '@configs/layout_multiscale.args' --split val`. See
  [metrics](../reports/layout/multiscale/metrics/val.json) and [recipe](../reports/layout_analysis_report.md).
- Result: same 1,887 validation boxes; mAP50 49.3% → 60.9%, pooled F1 83.2%. The
  80% mAP50 target remains open. No held-out model scoring.
- Next: audit overlapping body/date/reference annotations, then reassess field recall.
- By: coding assistant on `feature/layout-analysis`.

### 2026-12-20  Phase 11: small fields and human review
- What: trained a 640 px model on 136 source-matched training pages, combined three region
  checkpoints, and calibrated operating thresholds for date, reference, signature and subject.
- How: `scripts/evaluate_layout.py '@configs/layout_fields.args' --split val`. The
  [saved metrics](../reports/layout/fields/metrics/val.json) reproduce the selection run exactly.
- Result: mAP50 60.9% → 62.2%, pooled F1 83.2% → 83.8% against the same 1,887 boxes.
  Dates matched 5/30, references 8/23 and stamps/signatures 25/53. Date and signature
  false positives increased. No held-out scoring or annotation changes.
- Next: [review field boxes](../reports/layout_analysis_report.md#correcting-field-boxes).
  The local queues flag 91 training and 21 validation pages. Only confirmed training
  reviews can enter the isolated retraining copy. The 80% mAP50 target remains open.
- By: coding assistant on `feature/layout-analysis`.

### 2026-12-20  Attach layout, OCR, fields and the web app
- What: joined layout detection, line OCR, optional Gemini correction and field
  extraction into one pipeline, then exposed it through a FastAPI backend and a
  browser frontend.
- How: `python scripts/run_app.py`; `python scripts/run_pipeline.py <page>`;
  `python scripts/test_pipeline_app.py`.
- Result: a page upload returns overlay boxes, line text, and the four fields
  (`department`, `reference_no`, `date`, `subject`) with source boxes. YOLO is
  used when local checkpoints exist; otherwise the app falls back to line
  projection and OCR heuristics. Field F1 is not scored.
- Next: restore the local YOLO checkpoints on the machine that trained them,
  then score field F1 on validation.
- By: coding assistant on `cursor/pipeline-api-frontend-7787`.

### 2026-12-20  Brief evaluation: field F1, capture comparison, evidence UI
- What: scored validation field extraction, compared frozen OCR by capture type,
  and showed the brief metrics plus click-to-highlight evidence in the web app.
- How: `python scripts/eval_fields.py --split val --run --out results/fields/val`;
  `python scripts/eval_capture.py`; `GET /api/evaluation`. Combined numbers are in
  [`reports/project_evaluation.md`](../reports/project_evaluation.md).
- Result: validation field F1 on 32 pages, fallback layout + pretrained UTRNet,
  Gemini off, against processed page annotations: corrected exact micro F1
  7.4%, relaxed micro F1 33.5% (see scoring correction below).
  Frozen OCR capture comparison on 3,313 verified `test` + `test_unseen` lines:
  clean digital CER 12.3%, clean scan 10.2%, phone photo 6.1%, low-res 6.5%.
  Those capture groups mix issuer and content, so they are not a controlled
  degradation of the same pages. Layout remains 62.2% validation mAP50. Guarded
  Gemini on `test` still fixes 806 characters and introduces 266.
- Next: restore fine-tuned UTRNet and YOLO weights, review date/reference labels,
  then freeze before any held-out field or layout score.
- By: Aleena Ahmed on `cursor/pipeline-api-frontend-7787`.

### 2026-12-20  Integrate the trained layout preset and correct field scoring
- What: imported four checkpoints from `feature/layout-analysis` (`8e39f7b`).
  Their hashes and inference settings match the YOLO validation report. The
  preset now resolves paths from the project root even when launched elsewhere.
- How: `python -m pytest -q scripts/test_pipeline_app.py scripts/test_layout.py`;
  `POST /api/analyze` with `AJK_0150_p01`. The CPU runtime needs matching
  Torch and TorchVision builds. The API returned 13 lines and four field boxes.
- Scoring correction: a wrong nonempty value counts as both a false positive
  and a false negative. The original fallback scores of 12.4% and 45.9% were
  inflated. Recounting the same 102 predictions against 113 target values
  gives 8 exact and 36 relaxed matches. Cached fallback pages are now rejected
  when running with YOLO.
- Result: `scripts/eval_fields.py --split val --pred-dir results/fields/yolo_val/pages --out results/fields/val`
  scored 32 pages (1,520 lines) with YOLO, pretrained UTRNet + Tesseract and
  Gemini off. Exact micro F1 rose to 8.8%, relaxed to 35.1%. All 115 values
  had boxes, but only 6 exact matches had IoU ≥ 0.5. Complete relaxed records
  fell from 2/32 to 0/32. `/api/evaluation` serves this run. No held-out runs.
- By: Aleena Ahmed on `cursor/finetuned-layout-7787`.

### 2026-12-20  Public website and signed-in document workspace
- What: added Home, Services, How it works and About with a saved public sample.
  Local accounts use Argon2id and revocable sessions. Each user can upload
  public scans, revisit their jobs, review source boxes, edit a transcript copy,
  and export TXT or the original structured JSON.
- How: `python scripts/run_app.py`; `python -m pytest -q scripts/test_accounts.py
  scripts/test_pipeline_app.py scripts/test_layout.py`. Checked desktop and mobile
  navigation, account creation, login, a file upload, source highlights and exports.
- Result: 38 tests passed, including owner-only access and restart persistence.
  The public `AJK_0150_p01` PNG produced 13 lines with YOLO and pretrained
  UTRNet/Tesseract. Gemini was off. The existing reference error (`03-2025`)
  and other OCR errors remain; the website does not change model accuracy.
- By: Aleena Ahmed on `cursor/nastaliq-website-7787`.

### 2026-12-20  Serve login and workspace pages by path
- What: `/login`, `/signup`, `/workspace`, `/sample` and `/job/...` now open the site.
  Visiting `/login` previously returned JSON `Not Found` because the server only
  served files, and the page links used hashes.
- How: browser request to `/login`; `python -m pytest -q scripts/test_accounts.py`.
- Result: those paths return the site and show the login or signup form.
- By: Aleena Ahmed on `cursor/nastaliq-website-7787`.

### Template for new entries

```
### YYYY-MM-DD  <short title>
- What: ...
- How: command / file
- Result: numbers with their reference and caveat
- Decision / next: ...
- By: name
```

## 4. Notes from the code and document review (2026-12-05)

Things found while reading the whole project. None is a blocker; each should be tidied.

| Finding | Where | Action |
|---|---|---|
| Label Studio has no word-level label; `text_line` is the finest box | `configs/labelstudio_config.xml` | New config for word boxes (plan §3) |
| Only 4,382 of 5,407 lines have usable verified text. The 459 `train` lines and the 343 val lines from batch b4 are unverified | `verified_lines.tsv`, `lines.tsv` | Verify before using as training labels |
| 4 verified `test_unseen` lines have no box in `lines.tsv` | FBR_0682_p01 L12 L13, FBR_0684_p01 L13 L14 | Excluded from the Colab pack; check why |
| `PROJECT_DOCUMENTATION.md` roadmap still says the test run's "reference not yet verified" | §14 diagram | Update wording |
| Test-check count differs: 14 checks (`PROJECT_DOCUMENTATION.md`) vs 15/15 (`02_scripts_reference.md`) | docs | Make consistent |
| Machine-annotated page count appears as 550 and 539 | `03_concepts_and_decisions.md` vs `PROJECT_DOCUMENTATION.md` | Make consistent |
| The page annotation guide says "do not convert digits", which matches rule 2 | `annotation_guide.md` | Keep |
| `eval_ocr.py` maps Urdu and Arabic-Indic digits to ASCII before scoring, so Urdu-digit or Western-digit output scores the same | `eval_ocr.py:62` | Keep; this is why post-OCR digit conversion cannot hurt scores |
