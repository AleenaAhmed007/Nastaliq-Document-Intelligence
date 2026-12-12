#!/usr/bin/env python3
"""
route_ft_tesseract.py: route fine-tuned UTRNet lines to Tesseract `eng` only when the line is English.

    python scripts/route_ft_tesseract.py ft_pred.tsv tesseract_eng.tsv --out routed.tsv [--min-latin 3]

Rule A' (decided from predictions only, never from the reference): use the Tesseract prediction if
  the fine-tuned UTRNet prediction has no Urdu letter  AND  the Tesseract prediction has at least --min-latin Latin letters.
Otherwise keep the UTRNet prediction. Digit-only lines stay with UTRNet.

Why not the frozen rules A + B (combine_ocr.py): after fine-tuning, UTRNet reads digit-only lines better than Tesseract on the
held-out monitor lines (CER 29.8% vs 48.2% when routed), while English-only lines are still far better in Tesseract
(CER 84.0% vs 21.0%, but only 3 lines). A' keeps the English routing and drops the digit routing. combine_ocr.py is unchanged.
Output columns: crop, page_id, split, type, pred, source, why.
"""
import argparse
import re

from eval_ocr import URDU_LETTER, read_tsv

LATIN = re.compile(r"[A-Za-z]")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("primary")
    ap.add_argument("fallback")
    ap.add_argument("--out", required=True)
    ap.add_argument("--min-latin", type=int, default=3)
    a = ap.parse_args()
    fb = {r["crop"]: r.get("pred") or "" for r in read_tsv(a.fallback)}
    prim = read_tsv(a.primary)
    miss = [r["crop"] for r in prim if r["crop"] not in fb]
    if miss:
        raise SystemExit("%d crops missing from %s, e.g. %s" % (len(miss), a.fallback, miss[0]))
    n = 0
    with open(a.out, "w", encoding="utf-8", newline="") as f:
        f.write("crop\tpage_id\tsplit\ttype\tpred\tsource\twhy\n")
        for r in prim:
            p, t = r.get("pred") or "", fb[r["crop"]]
            use = not URDU_LETTER.search(p) and len(LATIN.findall(t)) >= a.min_latin
            n += use
            f.write("\t".join([r["crop"], r.get("page_id", ""), r.get("split", ""), r.get("type", ""),
                               (t if use else p).replace("\t", " "), "fallback" if use else "primary", "A'" if use else "-"]) + "\n")
    print("%d / %d lines routed to Tesseract -> %s" % (n, len(prim), a.out))


if __name__ == "__main__":
    main()
