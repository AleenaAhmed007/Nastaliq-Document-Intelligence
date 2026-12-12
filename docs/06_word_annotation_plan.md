# Word-Level Annotation Plan

Status: **plan, not yet started.** Read `05_progress_log.md` §1 (rules) first.

## 1. Goal and scope

Turn the existing line-level annotation into word-level: every word of every verified text line gets its own box.

Used for:
- training a word-level recogniser, and extra short samples for line-level fine-tuning
- word-level error analysis (which words fail, which cause the 50% WER)
- checking where the OCR reads a value (a date or reference number) on the page

Not required by the course brief. Layout, fields and LLM correction have priority (progress log phases 11 to 13).

## 2. What exists

| Item | Count | Note |
|---|---|---|
| Lines with usable verified text | 4,382 | val 1,067; test 2,493; test_unseen 822 |
| Words in them | 41,405 | average 4.5 characters |
| Lines with a Western digit | 2,181 (50%) | |
| Lines with English letters | 728 (17%) | |
| Digit characters | 10,824 Western vs 31 Urdu | notices print Western digits |
| Lines in `train` split | 459 | text unverified |

A browser-drawn gap rule (split at empty columns) matched the word count on under 7% of lines, so manual drawing or
automatic gap splitting is not a way to do this. Nastaliq words have internal gaps and touching neighbours.

## 3. Method

The text is already known and verified. Only the boxes are missing, so we align text to image instead of drawing boxes.

```
verified line text  +  line crop
        │
        ▼
1. PROPOSE   CTC forced alignment: the aligner model assigns each character to an image column; the
             space between tokens marks word edges; each region is snapped to the ink it contains.
             Output: one box per whitespace token + a confidence (notebook 01).
        │
        ▼
2. REVIEW    Label Studio, one line per task, proposed boxes loaded as pre-annotations.
             Annotators drag, resize, merge or split boxes. They never retype text here.
             Queue: lowest-confidence 20% of lines first, plus a random 5% of the rest.
        │
        ▼
3. MEASURE   Gold set of 100 lines drawn from scratch by two annotators (no proposals shown).
             Compare gold vs gold (agreement) and gold vs proposals (quality).
        │
        ▼
4. ACCEPT    Proposals are accepted for lines not reviewed only if the gold set shows
             >= 95% of words with IoU >= 0.5 against the proposals. Otherwise review more lines.
```

**Why the gold set:** it is the only honest number for how good automatic boxes are. Alignment checked on synthetic lines
alone says nothing about real photographs.

**Order of work**
1. Aligner run (notebook 01) finishes -> `word_boxes.tsv`.
2. Build `configs/labelstudio_words.xml` and a script that creates one task per line with the proposed boxes.
3. Pilot: 20 lines, two annotators, time them. Adjust the rules below.
4. Gold set of 100 lines, then the review queue, then the acceptance check.

## 4. Rules for words, digits and English

These are the settled rules. Change them only through the log.

### 4.1 What counts as a word
- A word is one **whitespace-separated token** of the verified text, in reading order.
- Punctuation attached to a token (`(IBCC)`, `2026۔`, `-5`) belongs to that token, as in the text.
- A date such as `10-12-2021`, a reference such as `37/8-28`, or a URL is **one word**.
- The box is the tight rectangle around all ink of the token, including dots, diacritics and attached punctuation.
- If the picture shows a gap where the text has no space, or the reverse, **do not change the text** in this pass. Mark the
  box `space_mismatch`. Text fixes go through the normal verification process.
- Illegible, covered or cut-off words get `unclear`; the box is still drawn where the word should be.
- Watermarks, stamps and stray marks that the line text excludes get no box.

### 4.2 Digits
- **The label is what is printed.** Western digits stay Western; Urdu digits stay Urdu. Mixed lines stay mixed.
- **Not** converted to Urdu digits in the ground truth. Reasons:
  1. 10,824 of the 10,855 digits in the verified text are Western. Converting would rewrite about half of all lines and
     make the labels disagree with the image.
  2. A model trained on such labels would be taught to write digits that are not on the page, and the human checker
     could no longer compare output with the document.
  3. `eval_ocr.py` already maps all digit forms to ASCII before scoring, so conversion cannot change CER or WER.
- **Urdu digits are produced after OCR, as a display option.** A deterministic function maps 0-9 to ۰-۹ for output, for
  field values and for the final report. It is a pure function with a test; it is not a model.
- Fields keep one canonical internal form (for example date as `dd-mm-yyyy` in ASCII digits) for Field F1. Dates written in
  words (about 20 on the test split) need a normalisation rule in the field extractor.

### 4.3 English
- English stays English, **in the same position** in the line, spelled as printed. Not translated, not transliterated.
- Word order follows the printed convention already used in `scripts/bidi_visual.py`: runs of English letters and digits
  read left to right inside the right-to-left line, and each such run keeps its internal order.
- Translation or transliteration of English words into Urdu, if wanted, belongs to the LLM step. It is then counted as an
  LLM change in the "fixed vs introduced" numbers, not hidden inside the OCR.

### 4.4 Boxes in two coordinate systems
Each word is stored in line-crop pixels and in page pixels (line `bbox` offset added), so word boxes can be drawn on the
page preview and linked to fields.

## 5. Files and format

`data/word_boxes/words.tsv` (new, tracked), one row per word:

| Column | Meaning |
|---|---|
| `crop`, `page_id`, `split` | as in `lines.tsv` |
| `word_idx` | position in the whitespace-split reading-order text, 0-based |
| `text` | the token, copied from `verified_lines.tsv` |
| `x, y, w, h` | box in line-crop pixels |
| `page_x, page_y` | box origin in page pixels |
| `source` | `auto` (aligner only), `human` (edited), `gold` (drawn from scratch) |
| `flags` | `space_mismatch`, `unclear`, empty |
| `conf` | alignment confidence of the line |

A manifest next to it records the verified-text hash and the aligner checkpoint, as the review manifests do.

## 6. Quality and acceptance

| Check | Target |
|---|---|
| Word count per line equals token count of verified text | 100% (by construction; any mismatch is a bug) |
| Gold vs gold: words with IoU >= 0.5 | >= 95% |
| Proposals vs gold: words with IoU >= 0.5 | >= 95% to accept unreviewed lines |
| Reviewed lines: visual check of 100 random lines | 0 wrong-order or merged boxes |
| Leakage: words from `test`, `test_unseen`, `test_unseen_web` in any training file | 0 |

Test-split word boxes are for evaluation and error analysis only (rule 7).

## 7. Beyond the verified lines

| Source | Lines | What is needed first |
|---|---|---|
| val, test, test_unseen | 4,382 | nothing; text is verified |
| `train` split | 459 | verify the text, then align |
| New web pages (103 train + 28 test) | not yet annotated | line boxes and text: pre-label with the OCR, correct by hand (rule 3), then align |
| Synthetic lines | any number | none; word boxes are exact from the browser |

## 8. Open points
- How many annotators are available, and how many hours per week. This sets the size of the review queue.
- Whether the 343 val lines still pending (batch b4) and the 14 test lines get verified before word boxes are made.
- The 4 `test_unseen` lines that have verified text but no box in `lines.tsv` need a look.
