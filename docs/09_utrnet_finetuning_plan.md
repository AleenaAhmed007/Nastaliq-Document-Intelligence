# UTRNet Fine-Tuning Plan (phase 10a)

Status 2026-12-12: **run 1 complete and documented.** Kaggle monitor WER 61.2%→32.1%; verified frozen test: FT alone 9.5% CER / 30.3% WER (FBR 12.9% / 30.1%); **recommended pipeline** = FT + frozen Tesseract A+B + serial-dash → **8.2% / 28.7%** (FBR **12.3% / 30.1%**). See `05_progress_log.md` (2026-12-10/11) and `10_architecture_and_history.md` §7. Read `05_progress_log.md` §1 (rules) first. This replaces TrOCR (doc 08) as the first model to try; TrOCR stays as a later comparison.

## 1. Why UTRNet first
- UTRNet-Large already reads printed Urdu: 15.7% CER / 51.3% WER on test, 13.8% / 49.6% with the Tesseract hybrid.
- It is **not** a TrOCR model: its README and `train.py` show HRNet + DBiLSTM + CTC, built on the deep-text-recognition-benchmark code.
  Its strength comes from data (UTRSet-Real, UTRSet-Synth, IIITH, UPTI, UrduDoc), not from the architecture.
- Adapting a model that already reads Urdu needs far less data than teaching TrOCR to read Urdu from ~870 lines.
- Goal: lower WER (about 83% of word errors are ordinary Urdu words, see doc 07 §1).

## 2. What `scripts/utrnet_ft.py` does
A custom loop around UTRNet's own `model.py`, because `third_party/UTRNet/train.py`:
- **drops every label over 100 characters**: 19% of our verified lines (median 32, 90th percentile 133, max 553);
  the script uses `max_len=200` at width 800 (the model gives one output step per pixel column);
- fine-tunes with Adadelta at learning rate 1 and has no early stopping, held-out check or source mixing.

Kept the same as UTRNet: character set (`UrduGlyphs.txt`; it covers all but about 3% of our lines, the rest lose a few
characters such as `|` and `﴿ ﴾`), horizontal flip, resize to height 32, right padding, CTC loss, reading-order labels.

| Setting | Default | Why |
|---|---|---|
| Width | 800 | the project found 800 clearly better than 400 on long lines |
| Optimiser | AdamW, lr 1e-4, weight decay 1e-2, warm-up then cosine, grad clip 5 | low rate so it adapts and does not forget |
| Mixture per step | own 25%, synthetic 30%, public 45% | public and synthetic data stop the model memorising ~800 own lines |
| Early stopping | 3 epochs without a better monitor WER | |
| Checkpoint | best monitor WER; the pretrained model is the fallback | cannot end up worse than the start on the monitor set |

**HRNet patch.** UTRNet's `HRBlock.forward` modifies a tensor in place that later layers still read. On current PyTorch this
makes `backward()` fail. `patch_hrnet()` computes the same values without the in-place operation. Checked on real
crops: logits identical to the original (max difference 0.0). Inference is unchanged.

## 3. Data and leakage
| Source | Used for |
|---|---|
| Own verified lines from 80% of val pages (about 817) | training, mild augmentation |
| Synthetic lines (clean crops, degraded on the fly) | training |
| Public Urdu datasets, optional | training |
| Other 20% of val pages (about 254 lines) | **monitor**: picks the checkpoint, early stopping |
| 250 of our own training lines, no augmentation | **probe**: memorisation check |
| `test`, `test_unseen`, `test_unseen_web` | **not loaded in training**; scored once at the end |

Text-equality filter: public and synthetic lines whose normalised text equals any monitor, test or test_unseen line are
removed, and the count is printed. This stops exact leakage; it cannot stop near-duplicates or the same template.

## 4. Overfitting: what is guarded and what is not
Guarded: held-out pages, probe CER vs monitor CER (a warning prints if the probe CER is under half the monitor CER),
early stopping, mixed sources, low learning rate, test sets never touched.
**Not guarded:** the monitor pages come from the same issuer (AJK board notices) as the training lines, so a good monitor
score does not prove the model works on a different issuer. The `test_unseen` (FBR) run is that check. It is only
meaningful if nothing is tuned after seeing it.

## 5. Public datasets
Links are in `third_party/UTRNet/README.md` (Google Drive): UTRSet-Real, UTRSet-Synth, IIITH, UPTI; UrduDoc needs a licence
agreement. **Unverified:** their format, size, licence and label conventions (for example Urdu or Western digits). The
notebook prints the downloaded layout and handles LMDB and image + gt-file layouts (both tested on small mock data, not on
the real downloads). If a layout is not recognised it stops and prints the folder tree. Google Drive may refuse large files;
`PUBLIC_LOCAL` accepts a folder downloaded by hand. The UTRNet repository is CC BY-NC-SA: non-commercial research use.
Digits in labels do not affect scoring because `eval_ocr.py` maps all digit forms to ASCII.

## 6. How to run
1. `python scripts/make_colab_pack.py`; upload `pack/nastaliq_colab_pack.zip` (about 117 MB) to Drive, delete the old zip.
2. Open `notebooks/03_utrnet_finetune_colab.ipynb` on a GPU runtime, run top to bottom. Section 4 is a speed check; read the
   steps/s figure before the full run (the default is 12 epochs of 1,500 steps).
3. Send back: the epoch lines, the table and plot in section 6, the side-by-side examples.
4. Final run (section 7) only once, after the settings are frozen. Score with
   `python scripts/eval_ocr.py final_finetuned_test.tsv final_pretrained_test.tsv --verified data/annotations/verified_lines.tsv`.

## 6b. Running on Kaggle (when Colab has no GPU)
`notebooks/04_utrnet_finetune_kaggle.ipynb` is notebook 03 with Kaggle paths. Training code is the same (`scripts/utrnet_ft.py`).
1. Create a private Dataset from the three files in `pack/kaggle_upload/` (`nastaliq_colab_pack.zip`, `best_norm_ED.pth`, `synthetic_clean.tar`).
   Rebuild with `python scripts/make_colab_pack.py` first if `utrnet_ft.py` changed.
2. New Notebook > File > Import notebook > the `.ipynb`; Add Input > the dataset; Accelerator GPU P100 (or T4 x2: only one GPU is used);
   Internet On only for the public datasets; Persistence: Files only.
3. Run cells 0 to quick test interactively; then **Save Version > Save & Run All (Commit)** for the full run. Output tab > download
   `utrnet_ft_run1/` into `models/`.
4. `TIME_BUDGET_H` (default 10) ends training cleanly after the epoch that would pass the budget. If the quick test shows a slow speed,
   lower `STEPS_PER_EPOCH` or `EPOCHS` (a Kaggle account has about 30 GPU hours a week).

## 7. What was tested (CPU, 2026-12-06)
- The pack crops now match the project's crops byte for byte (truncated coordinates, RGB). Pretrained predictions through
  the new code were identical to the project's earlier per-line predictions on 16 of 16 lines. (The first pack used rounded
  coordinates and grayscale, which changed 5 of 12 lines slightly; fixed.)
- HRNet patch gives identical logits; backward and training steps run; early stopping, checkpoint and reload work;
  LMDB and gt-file public sources load; the equal-text filter removes a planted test line; `predict_tsv` output scores
  correctly with `eval_ocr.py`.
- **Found on the first Colab run (T4, 15 GB):** batch 16 at width 800 ran out of GPU memory. The script now trains in smaller pieces with gradient accumulation (effective batch stays 16) and finds the largest piece that fits (`find_micro_batch`, which holds back 1.5 GB for the optimizer and restores batch-norm statistics after probing). The accumulation path was tested on CPU; the memory probe itself has not run on a GPU yet.
- **Not tested:** GPU speed, mixed precision, the real public downloads, any accuracy.

## 8. Risks
- Public data may use other conventions (digits, spacing, punctuation) and may be mostly books, not notices.
- Fine-tuning can raise WER on lines with digits or English if public data has few of them: check the content-type table.
- Monitor set is only about 254 lines, so WER differences of one or two points are noise.
- Date groups come out reversed in UTRNet; training on reading-order labels may fix it, which the table reports before and
  after `fix_ltr_line` ("raw" vs "pp").

## 9. Next
Run 1 beat the pretrained hybrid on verified test and FBR. Next: confirm the recommended routing on annotated
`test_unseen_web` pages; V6 serial-label sign-off; optional word-list decoding / run 2; then layout, fields, and LLM
correction. TrOCR (doc 08) remains a later comparison only.
