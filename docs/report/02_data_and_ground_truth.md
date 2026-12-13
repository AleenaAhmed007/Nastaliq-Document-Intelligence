# Nastaliq Document Intelligence: Progress Report

**Part 2 of 4: Data and ground truth**

---

## 1. Sources

| Source | Documents | What they are | Role |
|---|---|---|---|
| AJK BISE (Azad Jammu & Kashmir Board of Intermediate and Secondary Education, Mirpur) | 672 files, 2010 to 2026 | notices, press releases, notifications; phone photos, flatbed scans, a few digital PDFs | main training, validation and test data |
| FBR (Federal Board of Revenue) | 12 statutory notifications | clean digital PDFs, different layout and vocabulary | **unseen-issuer** test: measures generalisation |
| Further public documents | 275 candidates listed, 126 downloaded | other boards and offices | extra data and a further unseen test (see section 5) |

Documents were downloaded by script with a hash recorded for each file. Sites whose `robots.txt` forbids automated access were skipped (22 candidates).
Files containing personal data (names with roll numbers, ID numbers, result lists, private contacts) are excluded; officials named in their official role are fine.

## 2. Pages, splits and capture types

684 documents render to **789 pages**. Splitting is **by document**, so no document and no near-duplicate appears on both sides of a split.

| Split | Pages | Purpose |
|---|---:|---|
| train | 675 | layout training and prompt examples |
| val | 32 | tuning, and (for OCR) training data and a held-out monitor set |
| test | 52 | final evaluation on the main issuer |
| test_unseen | 30 | final evaluation on a different issuer (FBR) |

| Capture type | Pages |
|---|---:|
| phone photo | 409 (52%) |
| scan | 350 (44%) |
| digital (FBR) | 30 (4%) |

## 3. Annotation

Every page carries layout boxes for nine classes and the four target fields.

| Class | Boxes |
|---|---:|
| text_line | 5,407 |
| body | 2,380 |
| stamp_signature | 898 |
| header_department | 744 |
| subject | 703 |
| distribution_list | 702 |
| reference_no | 663 |
| date | 616 |
| table | 362 |

About 240 pages were annotated by people in Label Studio; the remaining pages were annotated with a vision language model (Gemini) and previewed for checking. Layout results therefore
need the caveat that most boxes are machine-made. An earlier attempt with the Surya layout and OCR model was rejected: it corrupted Urdu letters, merged lines and mislabelled regions.
Using a model's output as ground truth would measure agreement between models, not accuracy.

## 4. Line transcriptions and the problem with the first reference text

Each page was cut into **5,407 line crops** with their text. The first OCR scores were against this original text. Human review showed it was unreliable.

* On the validation set, reviewers changed **858 of 1,067 lines (80%)**. Scored against the corrected text, the original annotation itself has 16.2% CER.
* On test and test_unseen, a random audit found 16.7% (+/- 4%) of first-pass lines still contained real errors (garbled model output accepted as correct, reversed dates, slashes read as letters).
  The whole set was re-checked. **1,132 lines were corrected**, 4 reviewer disagreements adjudicated, 24 watermark or stray-mark lines excluded.
* A fresh random sample of 100 lines afterwards had **0 real errors** (93 exact, 6 dot or space differences fixed, 1 too blurry): the remaining error rate is estimated below 3%.
* Agreement between two independent reviewers on 185 doubly reviewed lines: 97.8%.

| Split | Lines in split | Verified and used for scoring |
|---|---:|---:|
| val | about 1,437 | 1,081 (343 lines of one batch are still unverified) |
| test | 2,546 | 2,495 |
| test_unseen | 823 | 823 (818 usable for model runs; 4 lines have no box and 1 is empty after cropping) |

A review batch (b4) was rejected because 316 of its 358 "corrections" were identical to the OCR model's own output: reviewers had accepted the model's text.
**Rule adopted: no model output counts as ground truth until a person has checked it against the image.**

### Ground-truth conventions

* The label is what is **printed**, in reading order. Digits stay as printed (Western or Urdu), English stays English. Nothing is converted or translated. The scorer maps all digit forms to ASCII before comparing, so no form is penalised.
* Urdu runs right to left, but dates and English words inside it run left to right. The standard bidirectional-text algorithm does not match the printed date convention (it turns `10-12-2021` into `2021-12-10`),
  so a small converter following the printed convention was written; it agrees with a browser's rendering on 929 of 929 synthetic lines.
* Original files, original gold text and raw model outputs are never edited. Corrections live in separate versioned files.

## 5. More data

* **New public documents.** From 275 candidates, 126 were downloaded and 122 triaged. After a manual check 7 pages were removed and **131 pages** kept: 103 for training and **28 pages from 6 held-out issuers** reserved as a further unseen test.
  No page is a near-duplicate of existing data and no issuer appears on both sides. These pages are not annotated yet.
* **Synthetic lines.** Sentences from Urdu Wikipedia and notice templates are rendered in a Chromium browser, which applies real Nastaliq letter shaping, with two Nastaliq fonts, and then degraded
  (blur, noise, rotation, JPEG compression, low resolution). **30,000 lines** were rendered; lines whose text equals any validation or test line were removed. Exact word boxes come for free.
* **Public OCR datasets** (used for training only): UTRSet-Real (about 11,000 printed Urdu lines) and UPTI (about 10,000 lines). Their licences and conventions were not independently verified.

## 6. Word-level boxes

For word-level analysis a small character recogniser was trained from scratch and used to force-align the verified text onto each line image. **98.3%** of verified lines aligned; the proposed word boxes are
plausible but loose, and the lowest-confidence lines are mostly bad crops (two or three lines in one crop, handwriting). The boxes are kept as **proposals only**, not ground truth, and do not block the OCR work.

## 7. Where the word errors came from (analysis that set the priority)

On the frozen test run, **83% of word errors were ordinary Urdu words** (42.8% of Urdu words were wrong); digits, English and mixed tokens caused about 15%. The validation vocabulary has only
1,998 distinct words, and 8.8% of test Urdu words (43.6% on the FBR set) never appear there. This is why more varied training text and a real fine-tuned recogniser, not rules, were the priority.
