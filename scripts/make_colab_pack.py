#!/usr/bin/env python3
"""
make_colab_pack.py: bundle everything the Colab notebook needs into one zip you upload to Google Drive.

    python scripts/make_colab_pack.py                    # -> pack/nastaliq_colab_pack.zip

Contents
  scripts/            synth_render.py, synth_corpus.py, bidi_visual.py, ocr_ctc.py
  assets/fonts/       the OFL fonts
  data/synthetic/corpus.tsv
  real/real.tsv       one row per usable verified line: crop, page_id, split, text (reading order)
  real/img/*.png      grayscale line crops cut from the page images with the annotated text_line boxes

Real lines come from data/annotations/verified_lines.tsv minus the 14 lines still pending a human check
(results/ocr/verified_lines_excl_pending14.tsv). Statuses used: gold_ok, utrnet_ok, corrected. Lines marked
exclude / illegible are left out. Splits are kept as they are in the project (val / test / test_unseen); the
notebook trains only on val pages and never on test / test_unseen.
"""
import csv
import os
import shutil
import sys
import zipfile

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "pack")
USABLE = ("gold_ok", "utrnet_ok", "corrected")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ver = os.path.join(ROOT, "data", "annotations", "verified_lines.tsv")
    lines = {r["crop"]: r for r in csv.DictReader(open(os.path.join(ROOT, "data", "processed", "lines.tsv"),
                                                      encoding="utf-8"), delimiter="\t")}
    rows = [r for r in csv.DictReader(open(ver, encoding="utf-8"), delimiter="\t")
            if r["status"] in USABLE and r["verified_text"].strip() and r["split"] in ("val", "test", "test_unseen")]
    stage = os.path.join(OUT, "stage")
    shutil.rmtree(stage, ignore_errors=True)
    os.makedirs(os.path.join(stage, "real", "img"))
    cache, kept, skipped = {}, [], 0
    for r in rows:
        ln = lines.get(r["crop"])
        if ln is None:                                   # verified line with no box in lines.tsv (4 FBR lines): cannot be cropped
            skipped += 1
            continue
        pid = ln["page_id"]
        if pid not in cache:
            cache.clear()
            cache[pid] = Image.open(os.path.join(ROOT, "data", "interim", "images", pid + ".png")).convert("RGB")
        x, y, w, h = [float(v) for v in ln["bbox"].split(",")]
        # exactly the project's rule (export_to_json.py): truncated coordinates, RGB crop, so crops are byte-identical
        crop = cache[pid].crop((max(0, int(x)), max(0, int(y)), int(x + w), int(y + h)))
        if crop.width < 8 or crop.height < 8:
            skipped += 1
            continue
        name = os.path.basename(r["crop"])
        crop.save(os.path.join(stage, "real", "img", name))
        kept.append((name, pid, r["split"], r["verified_text"].replace("\t", " ").strip()))
    with open(os.path.join(stage, "real", "real.tsv"), "w", encoding="utf-8", newline="") as f:
        f.write("crop\tpage_id\tsplit\ttext\n")
        for k in kept:
            f.write("\t".join(k) + "\n")
    for rel in ("scripts/synth_render.py", "scripts/synth_corpus.py", "scripts/bidi_visual.py", "scripts/ocr_ctc.py", "scripts/ocr_trocr.py",
                "scripts/utrnet_ft.py", "scripts/ocr_utrnet.py", "scripts/eval_ocr.py", "scripts/postprocess_ocr.py", "scripts/paths.py",
                "data/synthetic/corpus.tsv"):
        os.makedirs(os.path.dirname(os.path.join(stage, rel)), exist_ok=True)
        shutil.copy(os.path.join(ROOT, rel), os.path.join(stage, rel))
    shutil.copytree(os.path.join(ROOT, "assets", "fonts"), os.path.join(stage, "assets", "fonts"))
    # UTRNet model code (CC BY-NC-SA, non-commercial research use). No weights: the notebook fetches those separately.
    shutil.copytree(os.path.join(ROOT, "third_party", "UTRNet"), os.path.join(stage, "third_party", "UTRNet"),
                    ignore=shutil.ignore_patterns("saved_models", "__pycache__", "*.pyc", ".git", ".DS_Store", "*.pth"))
    zp = os.path.join(OUT, "nastaliq_colab_pack.zip")
    with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
        for base, _, fs in os.walk(stage):
            for f in fs:
                p = os.path.join(base, f)
                z.write(p, os.path.relpath(p, stage))
    shutil.rmtree(stage)
    from collections import Counter
    print("real lines packed:", dict(Counter(k[2] for k in kept)), "| skipped (no box / empty crop):", skipped)
    print("wrote %s (%.0f MB)" % (zp, os.path.getsize(zp) / 1e6))


if __name__ == "__main__":
    main()
