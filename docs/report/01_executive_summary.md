# Nastaliq Document Intelligence: Progress Report

**Part 1 of 4: Executive summary**

Course project, Group 2. Status as of 11 December 2026.

---

## 1. What the project is

Government notices in Pakistan and Azad Kashmir are published as scans and phone photos of Urdu text in the **Nastaliq** script.
They are hard for machines to read: the script is cursive and slanted, letters change shape with position, and notices mix Urdu with
English words, digits and dates that run in the opposite direction.

The project builds a pipeline that takes one such image and produces a structured record:

| Field | Example |
|---|---|
| Department | Azad Jammu & Kashmir Intermediate and Secondary Education Board, Mirpur |
| Reference number | 8389-8400 / 2026 |
| Date | 12-11-2026 |
| Subject | Press release |

and shows **where on the page** each value came from. The pipeline combines a Nastaliq OCR model, layout analysis and an LLM that
corrects OCR mistakes. It is measured with four numbers (layout mAP, field F1, character error rate CER, word error rate WER), plus the number of OCR errors the LLM
fixes against the number it introduces. A stretch goal compares clean scans, low-resolution images and phone photos.

## 2. The pipeline

```
 page image
     |
     v
 [1] Layout analysis ........ boxes for header, subject, date, reference no., table, body, stamp ..... not started
     |
     v
 [2] Line detection .......... one image per text line ........................................ basic version only
     |
     v
 [3] Line OCR (Nastaliq) .... fine-tuned UTRNet-Large; Tesseract for digit / English lines ........ DONE, measured
     |
     v
 [4] Post-processing ......... digit-order fix, serial-number rule ................................ done
     |
     v
 [5] LLM correction .......... fix OCR errors in context; count fixed vs introduced ............... not started
     |
     v
 [6] Field extraction ........ department, reference no., date, subject, each linked to a region .. not started
     |
     v
 structured record  ->  field F1, mAP, CER, WER
```

Work so far has gone into the foundation (data and trustworthy ground truth) and stage 3, the OCR, because OCR errors limit everything after them.
Our own priority is the word error rate: WER is about 3.6 times CER here, and every wrong word is a wrong word for the later stages.

## 3. Headline results

Scored against **human-verified** text, with the same normalisation for every system.

| System | AJK test (2,495 lines): CER / WER | FBR unseen (818 lines): CER / WER |
|---|---|---|
| Starting point: UTRNet-Large + Tesseract hybrid (frozen in November) | 13.8% / 49.6% | 13.8% / 35.2% |
| Pretrained UTRNet-Large alone | 15.7% / 51.3% | 14.8% / 35.8% |
| **Fine-tuned UTRNet (this work)** | **9.5% / 30.3%** | **12.9% / 30.1%** |
| **Fine-tuned + Tesseract routing + serial-number rule** | **8.2% / 28.7%** | **12.3% / 30.1%** |

In words: on the main test set the share of wrong words fell from about **one in two to under three in ten**. On a completely different issuer (FBR, clean digital PDFs, different layout)
it fell from 35% to 30%.

How far to trust these numbers (details in Part 3):

* The AJK test pages come from the same issuer as the training pages and share boilerplate wording, so part of that gain is familiarity. The FBR figure is the fairer estimate of generalisation.
* One training run, one checkpoint. No confidence intervals yet.
* The final configuration (frozen routing + serial rule) was chosen after seeing test numbers, although it only uses rules that were fixed before. It should be confirmed on fresh pages.

## 4. What has been done

| Area | Work | Result |
|---|---|---|
| Data | 684 source documents collected from AJK BISE (672) and FBR (12), rendered to 789 pages, split by document | 5,407 annotated text lines; test sets never used for training |
| Ground truth | Every test line and 1,081 validation lines re-read by people against the image | 3,330 verified test lines; reviewers changed 80% of the original text, so earlier scores were against a noisy reference |
| Baselines | UTRNet-Large, Tesseract, rule-based hybrid; configuration frozen before testing | 13.8% CER / 49.6% WER on test |
| Extra data | 126 more public documents downloaded, triaged, 131 pages kept (28 held out as a further unseen set); 30,000 synthetic lines rendered with real Nastaliq shaping | Used for training (synthetic) and future testing (documents) |
| OCR fine-tuning | UTRNet-Large adapted to our documents using own, synthetic and public Urdu lines, with checks against memorising | WER 51.3% to 30.3% on test |
| Evaluation | One frozen test run, per-content and per-capture-type breakdowns, variant comparisons | Part 3 |
| Tooling | Colab and Kaggle notebooks, one-page OCR command, scoring scripts, documentation | Part 4 |

## 5. Where the remaining errors are

* **Digit-only lines** (dates, numbers): still about 54% word errors on test after routing.
* **Urdu mixed with English or digits:** 13.6% CER on test and 22 to 23% on FBR.
* **Very long lines and stylised headings:** still fail.
* **Label inconsistency:** the same printed mark (number followed by the Urdu full stop) is written two ways in our hand-corrected validation labels; a small review is pending.
* **Whole pages:** reading a full page needs a trained line and layout detector; the current detector is a simple heuristic.

## 6. What is left

| Step | Why it matters |
|---|---|
| Layout detector (mAP) | graded metric; needed to cut real pages into lines properly |
| Field extraction and F1 with region links | graded metric; the end product |
| LLM correction, errors fixed against introduced | graded metric |
| Clean vs low-resolution vs phone-photo comparison | stretch goal; capture tags already exist |
| Second OCR training run with corrected labels and more real lines | removes known label noise; likely the biggest remaining OCR gain |
| Confirm the final OCR configuration on the 28 held-out new pages | removes the "chosen after seeing test" caveat |

## 7. Report structure

1. Executive summary (this document)
2. Data and ground truth
3. OCR models and experiments
4. Challenges, lessons, roadmap and how to reproduce

All code, notebooks, scores and the dated project log are in the project repository (branch `utrnet-finetune-and-docs`).
