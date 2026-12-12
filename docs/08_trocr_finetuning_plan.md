# TrOCR Fine-Tuning Plan (phase 10)

Status 2026-12-12: **archived.** `scripts/ocr_trocr.py` and `notebooks/02_trocr_finetune_colab.ipynb` were removed once
UTRNet fine-tuning became the final OCR path (doc 09; recommended pipeline test 8.2% CER / 28.7% WER). This document is
kept only as the historical TrOCR comparison plan. Read `05_progress_log.md` §1 (rules) first.

## 1. Goal and success test
Read one Urdu Nastaliq line image and output its text in reading order, with lower CER and WER than the baselines.

| Reference point (verified text) | CER | WER |
|---|---|---|
| UTRNet-Large w800 (pretrained), test | 15.7% | 51.3% |
| Frozen hybrid (pretrained + Tesseract), test | 13.8% | 49.6% |
| Fine-tuned UTRNet + Tesseract + serial-dash (current best) | 8.2% | 28.7% |

Success: lower CER and WER than the **current best UTRNet pipeline** on the frozen test run, with the content-type
breakdown. A model that is close but not better is still a valid result if reported honestly.

## 2. Model
`scripts/ocr_trocr.py`. Start: `microsoft/trocr-small-printed` (62M parameters, encoder DeiT-small, 6-layer decoder).

| Part | Change |
|---|---|
| Image encoder | Kept as initial weights. Input changed from 384x384 to **64 x 1024**; position embeddings resized (bicubic) to the 4 x 64 patch grid |
| Text decoder body | Kept as initial weights |
| Vocabulary | English BPE (64,044 tokens) replaced by **our characters** (about 214: Urdu letters and digits, ASCII, anything in the training text); embeddings and output layer are new |
| Targets | Line text in **reading order** (as verified). The attention decoder can read a date or an English run left to right inside a right-to-left line |
| Result | 28.8M parameters (encoder 21.8M, decoder 7.0M) |

Images: gray, resized to height 64, width capped at 1024, content **right-aligned** (an Urdu line starts on the right).
Lines wider than 16:1 are squeezed horizontally (known limitation; check long lines).

## 3. Data and leakage
| Source | Use |
|---|---|
| Synthetic lines (`synth_render.py --clean`), degraded on the fly | Training, 20,000 drawn per epoch with fresh noise |
| Real verified lines from **80% of val pages** (about 870 lines) | Training from epoch 2, repeated 3x, mild augmentation |
| Real verified lines from the other **20% of val pages** (about 250) | Monitor set, picks the best checkpoint |
| `test`, `test_unseen`, `test_unseen_web` | **Never loaded by the training code** |

Split is by page, so no page is on both sides. The pack is built from `data/annotations/verified_lines.tsv`
(val 1,081 usable lines after V1 and V2).

## 4. Training schedule
Epoch 1 synthetic only; epochs 2 to 12 mix synthetic and real. AdamW, encoder lr 1e-4, decoder lr 5e-4, linear warm-up then
cosine decay, mixed precision, batch 32. Monitor CER/WER/exact match each epoch; the lowest-CER weights are kept.
All values are parameters of `train()` in the notebook's settings cell.

## 5. How to run
1. Rebuild and upload the pack: `python scripts/make_colab_pack.py`, upload `pack/nastaliq_colab_pack.zip` to Drive
   (delete the old zip, because the new one adds `scripts/ocr_trocr.py`).
2. Open `notebooks/02_trocr_finetune_colab.ipynb`, GPU runtime, run top to bottom. The quick test cell (section 3) must pass
   before section 4.
3. Output on Drive: `trocr_run1/best.pt`, `last.pt`, `chars.json`. Copy into `models/trocr_run1/`.

## 6. What was tested (CPU, 2026-12-06)
Model builds with the wide input; training steps and loss run; evaluation, saving and reloading give identical weights;
prediction runs; the metric function treats Urdu and ASCII digits alike. Not tested: GPU speed, memory, any accuracy.
Bugs found by the tests: the embedding layer checked the old 384x384 size (fixed); the Hugging Face save format could not
be reloaded for the wide encoder (fixed by saving weights and rebuilding the model).

## 7. Risks
- Only about 870 real training lines and two real Nastaliq fonts in the synthetic data: the model may overfit the fonts.
  Watch monitor CER, which is on real lines.
- A pretrained decoder trained on English may help little; if so, the plan is a smaller from-scratch decoder.
- Monitor metrics use a light normalisation. The final numbers must come from `eval_ocr.py` on the frozen run.
- First-epoch CER is expected to be poor (synthetic only). Judge from epoch 2 on.

## 8. Not yet done
- GPU run and its results.
- Word-level inputs (word crops from the aligner boxes) as extra training samples.
- More real lines (pre-label then confirm: see `07_data_audit_and_verification_list.md` §3).
- The frozen test run, which happens once after settings are fixed on the monitor set.
