#!/usr/bin/env python3
"""
make_gt_check_sheets.py: stack line crops into numbered contact sheets for checking ground truth
against the image, with an index of the current verified text.

    python scripts/make_gt_check_sheets.py --split test --sample 100 --seed 1 --out data/review/gt_check/sample
    python scripts/make_gt_check_sheets.py --crops AJK_0247_p02_L16 AJK_0247_p02_L18 --out data/review/gt_check/x

Reads verified_lines.tsv (status + verified_text) and data/processed/lines/<crop>.png.
Writes <out>/sNNN.png (crops numbered in red, ~900 px tall each) and <out>/index.tsv
(n, sheet_no, crop, status, verified_text). Look at each sheet next to its index rows and write
corrections as a JSON fix file for apply_gt_fixes.py.
"""
import argparse
import os
import random
import sys

from PIL import Image, ImageDraw

import paths as P
from eval_ocr import read_tsv

WIDTH, MAX_H = 2000, 900


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except AttributeError:
        pass
    ap = argparse.ArgumentParser()
    ap.add_argument("--verified", default=os.path.join("data", "annotations", "verified_lines.tsv"))
    ap.add_argument("--crops", nargs="*", help="explicit crop ids")
    ap.add_argument("--split", help="restrict to a split, e.g. test or test_unseen")
    ap.add_argument("--sample", type=int, help="random sample size (default: all matching lines)")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    rows = {os.path.splitext(os.path.basename(r["crop"]))[0]: r for r in read_tsv(args.verified)}
    if args.crops:
        ids = args.crops
    else:
        ids = sorted(c for c, r in rows.items() if not args.split or r["split"] == args.split)
        if args.sample:
            ids = random.Random(args.seed).sample(ids, min(args.sample, len(ids)))
    os.makedirs(args.out, exist_ok=True)
    lines_dir = os.path.join(P.PROCESSED_DIR, "lines")
    sheet_no, cur, height = 0, [], 0

    def flush():
        nonlocal sheet_no, cur, height
        if not cur:
            return
        canvas = Image.new("RGB", (WIDTH + 60, sum(im.height + 8 for _, im in cur)), "white")
        draw, y = ImageDraw.Draw(canvas), 0
        for n, im in cur:
            draw.text((5, y + im.height // 2 - 5), str(n), fill="red")
            canvas.paste(im, (60, y))
            y += im.height + 8
            draw.line((0, y - 4, WIDTH + 60, y - 4), fill="red")
        canvas.save(os.path.join(args.out, "s%03d.png" % sheet_no))
        sheet_no, cur, height = sheet_no + 1, [], 0

    with open(os.path.join(args.out, "index.tsv"), "w", encoding="utf-8", newline="") as f:
        f.write("n\tsheet\tcrop\tstatus\tverified_text\n")
        for n, cid in enumerate(ids):
            im = Image.open(os.path.join(lines_dir, cid + ".png")).convert("RGB")
            if im.width > WIDTH:
                im = im.resize((WIDTH, int(im.height * WIDTH / im.width)))
            elif im.width < 600 and im.height < 150:
                im = im.resize((im.width * 2, im.height * 2))
            if height + im.height > MAX_H:
                flush()
            cur.append((n, im))
            height += im.height + 8
            r = rows.get(cid, {})
            text = (r.get("verified_text") or "").replace("\t", " ").replace("\n", " ")
            f.write("%d\t%d\t%s\t%s\t%s\n" % (n, sheet_no, cid, r.get("status", ""), text))
        flush()
    print("%d crops -> %d sheets in %s" % (len(ids), sheet_no, args.out))


if __name__ == "__main__":
    main()
