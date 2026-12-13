# Nastaliq Document Intelligence: Progress Report

**Part 4 of 4: Challenges, lessons, roadmap and how to reproduce**

---

## 1. Approaches that were tried and set aside

| Attempt | What happened | Outcome |
|---|---|---|
| Surya (layout + OCR model) to label pages automatically | corrupted Urdu letters, merged lines, wrong regions | rejected as ground truth; its boxes only seeded a layout dataset |
| Ink-density heuristics for page regions | rigid bands that failed on skewed pages | removed |
| Tesseract on Urdu | 70% CER | used only for digit-only and English-only lines |
| Scoring against the original text | 6 to 9 points too pessimistic | replaced by human-verified text |
| Word boxes from a forced aligner as ground truth | plausible but loose | kept as proposals only |
| Routing decision from a 56-line subgroup | wrong on test | corrected; frozen rule restored |

## 2. Technical problems met and how they were fixed

| Problem | Cause | Fix |
|---|---|---|
| About 700 test lines silently dropped from an analysis | quote characters broke CSV parsing | read prediction files without quote handling |
| Review answers shifted into the wrong columns | multi-line Urdu cells saved as tab-separated text | collect review answers in Excel sheets, not text tables |
| OCR output changed between identical runs | UTRNet uses random dropout at test time, one mask per batch | reseed per line, so each line's output is fixed |
| Digit groups in dates reversed | the model reads in one direction | post-processing rule; training on reading-order labels |
| Training crashed in the network's backward pass | an in-place tensor operation in the HRNet block | equivalent out-of-place version (identical outputs) |
| Out of GPU memory (15 GB T4, batch 16, width 800) | full-resolution features for every line | micro-batches with gradient accumulation, found automatically |
| Colab GPU quota full | free-tier limits | moved to Kaggle, added a time budget that stops cleanly before the 12-hour session limit |
| Notebook did not pass the weights file to the trainer | notebook bug | fixed (Colab and Kaggle versions) |
| Pretrained weights not found in the final-test notebook | weights were in a different Kaggle dataset | made optional, with a download fallback |
| Crops in the training pack differed slightly from the project's crops | rounding and grayscale conversion | same crop rule as the project; 16 of 16 predictions identical |
| Garbled single letters in whole-page output | line detector cut crops containing several lines or table cells | rules and borders removed, tall bands split, table cells separated (67 line boxes instead of 23) |
| Same printed mark labelled two ways (`5-` and `5۔`) | hand-typed corrections used a hyphen | post-processing rule now; label review pending |

## 3. Lessons

1. **Ground truth first.** Re-reading the reference text moved scores by 6 to 9 points and exposed that model output had been accepted as truth in one review batch.
2. **Never tune on a test set; write the protocol before the result.** The monitor-set mistake in routing was caught only because the one-time test run was available. Rules frozen on more data should not be overruled by small subgroups.
3. **Check for memorising explicitly.** Held-out pages, a probe on training lines and a text-equality filter caught the gap between training and held-out error early.
4. **A different issuer is the honest test.** The gain on the main issuer overstated what generalises.
5. **Look at the images.** Garbled output was a segmentation problem, found by looking at crop heights, not a recogniser problem.
6. **Keep a dated log.** Every decision, number and caveat is recorded in the project log, with the reference text and line count behind each score.

## 4. Limitations to state in any write-up

* Results are from one training run and one checkpoint; no confidence intervals.
* The test pages of the main issuer resemble the training pages; the unseen-issuer set has only 30 pages (818 lines), and 99 of its lines are digit-only.
* The final OCR configuration was chosen after test numbers were visible (though using only rules fixed beforehand).
* Most page-level layout labels are machine-made.
* Public training datasets have unverified licences and conventions; the UTRNet code and weights are licensed for non-commercial research use only.
* Whole-page reading depends on a heuristic line detector. Photos with skew or curvature, handwriting and stylised headings still fail.

## 5. Roadmap

| Priority | Step | Output |
|---|---|---|
| 1 | Layout and line detector (YOLO-style) trained on the existing nine-class boxes | layout mAP@0.5; proper line crops for whole pages |
| 2 | Field extraction: department, reference number, date, subject, each linked to its page region | field F1 with provenance |
| 3 | LLM correction of OCR output, counting errors fixed and introduced | corrected CER/WER and a fixed-versus-introduced table |
| 4 | Clean vs low-resolution vs phone-photo comparison | per-capture-type results |
| 5 | Second OCR run: corrected serial-number labels, more verified real lines, serial lines in synthetic data, exact batch size | lower digit and mixed-script errors |
| 6 | Confirm final OCR configuration on the 28 held-out new pages (needs annotation) | removes the "chosen after test" caveat |
| 7 | Optional: TrOCR comparison, word-list decoding | comparison table |

Open data-quality items: 343 validation lines unverified; 4 FBR lines without boxes; a sign-off on the spacing rule; the serial-number label convention.

## 6. How to reproduce and run

Repository: `Nastaliq-Document-Intelligence`, branch `utrnet-finetune-and-docs`. Python 3 with PyTorch; UTRNet code and weights are third-party (non-commercial licence) and are not part of the repository.

**Run the OCR on one page** (CPU, a few minutes):

```
python scripts/ocr_image.py "path/to/page.jpg"
```

Writes the text, a table of lines with boxes, the page with numbered boxes and the line crops to `results/single/<name>/`.

**Score a prediction file against verified text:**

```
python scripts/eval_ocr.py results/ocr/final_finetuned_test.tsv --verified data/annotations/verified_lines.tsv
```

**Main scripts and notebooks**

| Item | Purpose |
|---|---|
| `scripts/utrnet_ft.py` | fine-tuning loop with held-out monitor, probe, leak filter, micro-batching, time budget |
| `scripts/make_colab_pack.py` | builds the upload pack (verified lines, code, fonts) for Colab or Kaggle |
| `notebooks/04_utrnet_finetune_kaggle.ipynb` | training run (Kaggle GPU) |
| `notebooks/05_utrnet_final_test_kaggle.ipynb` | one-time frozen prediction of the test sets |
| `scripts/combine_ocr.py`, `scripts/serial_dash_rule.py` | Tesseract routing, serial-number rule |
| `scripts/synth_render.py`, `scripts/synth_corpus.py` | synthetic Nastaliq lines |
| `scripts/eval_ocr.py` | scoring with content-type and capture-type breakdowns |
| `docs/05_progress_log.md` | dated log of every step, with caveats |
| `results/ocr/` | final and fine-tuned prediction files and score reports |
| `archive/old_utrnet_runs/` | early pretrained-UTRNet runs and superseded reports, kept for reference |

## 7. Ethics and data handling

* Only public documents were used; sites that forbid automated access were skipped.
* Documents with personal data (names with roll numbers, ID numbers, result lists, private contacts) are excluded; officials in their official role are acceptable.
* Third-party code, weights and datasets keep their own licences; UTRNet is non-commercial research use only.
* Heavy and regenerable data (page images, synthetic lines, model checkpoints) are not committed to the repository.
