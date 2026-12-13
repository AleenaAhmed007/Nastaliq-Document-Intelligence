# Nastaliq Document Intelligence: Progress Report

**Part 3 of 4: OCR models and experiments**

All error rates are micro-averaged over all lines. CER = character edits / reference characters; WER = word edits / reference words.
Unless stated, the reference is the human-verified text and the same normalisation is applied to every system (digit forms unified, Arabic/Urdu letter variants unified, diacritics removed).

---

## 1. Baselines (before any training)

Engines tried on the validation lines, with configuration then frozen and run once on the test sets.

| Engine | Notes |
|---|---|
| UTRNet-Large (ICDAR 2023) | HRNet + BiLSTM + CTC, pretrained on printed Urdu; input height 32, width 400 or 800 |
| Tesseract 5.4 (Urdu+English, English) | line mode |
| Hybrid | UTRNet, but a line goes to Tesseract-English if UTRNet's output has no Urdu letter, or Tesseract is confident (mean word confidence at least 70) and read Latin letters or digits. Decided from predictions only |

| System (verified validation text, 1,067 lines) | CER | WER |
|---|---|---|
| UTRNet width 400 | 17.7% | 64.5% |
| UTRNet width 800 | 15.2% | 54.5% |
| Tesseract Urdu+English | 70.6% | 95.6% |
| Tesseract English | 89.9% | 100% |
| **Hybrid, frozen** | **14.5%** | **53.8%** |

* Width 800 beats 400 only on long lines (more than 25 times wider than high: CER 16.3% to 10.9%); short lines are unchanged.
* UTRNet is non-deterministic at test time (random "temporal dropout", one mask per batch). A line's output depended on its batch. The fix was to reseed from each line's name, which made repeated runs identical.
* UTRNet reads one direction, so digit groups in dates came out reversed; a small post-processing rule repairs them.
* Tesseract is useless on Urdu but much better than UTRNet on digit-only and English-only lines, which is why the hybrid exists.

Frozen run on the test sets (verified text):

| System | AJK test (2,493 lines at the time): CER / WER | FBR unseen: CER / WER |
|---|---|---|
| UTRNet width 800 | 15.7% / 51.3% | 14.7% / 35.5% |
| Hybrid | **13.8% / 49.6%** | **13.8% / 35.2%** |

This hybrid is the system to beat.

## 2. The decision to fine-tune

Roughly half of all words were still wrong, mostly ordinary Urdu words. A recogniser trained from scratch on about 1,000 real lines would not beat a model that already reads Urdu, so the plan became:
**adapt the pretrained UTRNet to our documents**, add public Urdu data and synthetic data so it does not simply memorise the few hundred lines we have, and keep test data untouched.
A TrOCR (image-to-text transformer) fine-tune was also prepared, but UTRNet was chosen first because it already reads Urdu; TrOCR remains a later comparison.

## 3. The network that was fine-tuned

UTRNet-Large, 47.3 million parameters.

```
 line image (grayscale, height 32, width up to 800, flipped so it reads right to left)
     |
 HRNet feature extractor ........ 45.3 M parameters
     4 stages, parallel streams at full, 1/2, 1/4, 1/8 resolution that keep exchanging information;
     fine strokes (dots, diacritics) are never discarded.  Output: 32 channels x 32 x 800
     |
 average over height ............ one 32-number feature per pixel column (800 time steps)
     |
 temporal dropout ............... zeroes 20% of the columns while training (5 masks averaged when testing)
     |
 two stacked bidirectional LSTMs  1.9 M parameters   (hidden size 256: each column sees the whole line)
     |
 linear layer + CTC ............. 0.05 M parameters  (181 Urdu glyphs + blank = 182 classes)
     |
 greedy decoding: best class per column, merge repeats, drop blanks  ->  text in reading order
```

CTC (connectionist temporal classification) lets the model learn from only a line image and its text, without character positions. **Every weight was updated** (nothing frozen), at a low learning rate, so
the pretrained Urdu knowledge is adapted, not erased. The only change to the model code removes an in-place tensor operation that made training fail on current PyTorch; outputs are identical.

## 4. Training data and the guards against memorising

| Source | Lines | Share of each training step |
|---|---:|---:|
| Own verified lines (80% of validation pages) | 817 | 25% |
| Synthetic lines | 29,982 | 30% |
| Public Urdu lines (UTRSet-Real 10,984; UPTI 10,061) | 21,045 | 45% |

| Guard | What it does |
|---|---|
| Held-out pages | 20% of validation pages (257 lines) are never trained on; the checkpoint is chosen on them ("monitor set") |
| Probe | CER on 250 of the model's own training lines; a warning prints if it falls below half of the monitor CER (a sign of memorising) |
| Text-equality filter | synthetic and public lines whose text equals any monitor, test or unseen line are removed |
| Mixed sources, low learning rate, early stopping | stop the model from fitting 800 lines |
| Test sets never loaded | the two test sets are scored once at the end, with settings frozen |

Settings: AdamW, learning rate 1e-4, weight decay 0.01, 150 warm-up steps then cosine decay, gradient clipping 5, mixed precision, input width 800, labels up to 200 characters
(the original training script drops every label over 100 characters, which is 19% of our lines), mild augmentation on real lines.
Effective batch 24 (12 lines at a time, 2 accumulation steps; the planned batch was 16 and the difference is harmless).
Training ran on a Kaggle T4 GPU: **1,500 steps per epoch, about 67 minutes per epoch, 8 epochs, 9.3 GPU hours**, stopped early.

## 5. Training behaviour

| Epoch | Monitor WER | Monitor CER | Probe CER (own training lines) |
|---:|---:|---:|---:|
| 0 (pretrained) | 61.2% | 18.4% | 12.9% |
| 1 | 39.5% | 14.1% | 5.5% |
| 2 | 35.2% | 13.3% | 5.0% |
| 3 | 34.6% | 12.7% | 4.0% |
| 4 | 37.2% | 13.7% | 4.8% |
| **5 (kept)** | **32.1%** | **12.0%** | 2.9% |
| 6 | 32.6% | 12.3% | 2.8% |
| 7 | 32.3% | 12.0% | 2.5% |
| 8 | 32.8% | 11.9% | 2.2% |

(Figure: `models/utrnet_ft_run1/results_plot.png` in the repository.) Monitor WER stops improving after epoch 5; training ended after three flat epochs.
The probe CER keeps falling while the monitor CER flattens: the model fits its own training lines far better than new pages (ratio 0.24). This is a generalisation gap, not a collapse, since monitor WER still improved until epoch 5.

## 6. Final results on the frozen test sets

Predictions for the fine-tuned and the pretrained model were made on identical crops with identical per-line seeds. The pretrained row reproduces the earlier official score exactly, which confirms the pipeline.

| System | AJK test (2,495): CER / WER / exact lines | FBR unseen (818): CER / WER / exact lines |
|---|---|---|
| Pretrained UTRNet | 15.7% / 51.3% / 19.9% | 14.8% / 35.8% / 39.0% |
| Fine-tuned | 9.5% / 30.3% / 26.7% | 12.9% / 30.1% / 42.7% |
| + serial-number rule | 9.3% / 29.5% / 29.9% | 12.9% / 30.1% / 42.7% |
| + Tesseract routing (frozen rules) | 8.4% / 29.3% / 31.9% | 12.3% / 30.1% / 44.3% |
| **+ routing + serial-number rule** | **8.2% / 28.7% / 33.3%** | **12.3% / 30.1% / 44.3%** |
| Earlier frozen hybrid (reference, 823 FBR lines) | 13.8% / 49.6% / 28.8% | 13.8% / 35.2% / 41.3% |

### By content type, AJK test (fine-tuned alone vs pretrained)

| Content | Lines | CER / WER fine-tuned | CER / WER pretrained |
|---|---:|---|---|
| Urdu only | 894 | 4.0% / 23.3% | 6.9% / 39.2% |
| Urdu + digits | 722 | 7.9% / 31.9% | 14.9% / 52.9% |
| Urdu + English | 285 | 13.6% / 30.8% | 20.7% / 59.0% |
| Digits only | 490 | 29.0% / 69.1% | 64.1% / 87.0% |
| English only | 104 | 78.4% / 87.8% | 86.4% / 111.3% |

### By content type, FBR unseen

| Content | Lines | CER / WER fine-tuned | CER / WER pretrained |
|---|---:|---|---|
| Urdu only | 464 | 4.0% / 20.1% | 4.4% / 24.2% |
| Urdu + digits | 67 | 12.8% / 37.6% | 14.5% / 39.7% |
| Urdu + English | 174 | 22.3% / 40.0% | 25.9% / 48.1% |
| Digits only | 99 | 40.8% / 38.9% | 54.7% / 50.0% |
| English only | 13 | 80.0% / 133% | 83.3% / 227% |

By capture type (AJK test, fine-tuned): phone photos 6.4% CER / 25.5% WER (1,088 lines); scans 11.9% / 34.0% (1,407 lines).

### Tesseract routing and the serial-number rule

* **Routing.** After fine-tuning, lines with no Urdu letter in the output (digit-only and English-only lines) are still read much better by Tesseract: digit-only CER 29.0% to 19.1% and English-only 78.4% to 15.9% on AJK test; 40.8% to 14.4% and 80.0% to 4.2% on FBR.
  Urdu-only and Urdu + digit lines are unaffected.
* **Serial-number rule.** Numbered list items are printed as a digit followed by the Urdu full stop (drawn as a short dash). The model often wrote an ASCII hyphen ("5-"), because 85 hand-corrected validation lines were labelled with a hyphen.
  The rule rewrites a hyphen that follows a leading 1 to 3 digit number and precedes a space or the line end; hyphens in dates are untouched. 478 of 2,495 test lines were changed; WER 30.3% to 29.5% and exact lines 26.7% to 29.9%.

## 7. Reading the results honestly

1. **The AJK gain is partly familiarity.** Plain-Urdu word errors fell from 39.2% to 23.3% on AJK test but only from 24.2% to 20.1% on FBR. Test pages share the issuer, templates and boilerplate wording of the training pages.
   The FBR gain (WER 35.8% to 30.1%) is the fair generalisation estimate, and it comes mostly from lines with digits and English.
2. **A wrong decision caught by the test run.** On the 257 monitor lines Tesseract routing looked harmful (digit-only CER 29.8% to 48.2%), so I first recommended dropping it. On test it helps a lot. The monitor's 56 digit-only lines were too few and not representative.
   A rule frozen on 1,067 validation lines should not be overruled by a 56-line subgroup. The routing rule was then applied unchanged.
3. **The final configuration was chosen after seeing test numbers.** Fine-tuned alone was declared the headline before testing; routing plus serial rule uses only rules fixed beforehand, but the choice came afterwards. Report both rows, and confirm on fresh pages.
4. **One run, one checkpoint**, selected on a 257-line monitor set. No confidence intervals yet. Differences of one or two points on small subgroups are noise.
5. Scores against the original (unverified) text were 6 to 9 points worse (for example CER 23.1% against 13.8% for the hybrid on AJK test): annotation noise, not only the OCR, limited the earlier numbers.

## 8. Remaining weaknesses (after routing)

* Digit-only lines: 53.5% WER on AJK test.
* Urdu mixed with English: 13.6% CER on AJK test, 22 to 23% on FBR (English words embedded in Urdu text are read poorly, for example `Online Account`).
* Dates inside long lines; very long lines with many words; large stylised headings; grey-boxed notes.
* Only 817 own training lines and two Nastaliq fonts in the synthetic data.

## 9. Other models prepared

* **From-scratch character recogniser** (used for word-box alignment): proved the aligner idea, not an OCR contender.
* **TrOCR-small fine-tune**: code and a Colab notebook exist and run on CPU; not yet run on a GPU. Kept as a later comparison.
