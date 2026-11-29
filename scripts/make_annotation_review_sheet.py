#!/usr/bin/env python3
"""
make_annotation_review_sheet.py: Excel sheet for human verification of PAGE-LEVEL annotations
(layout boxes + the four fields), as opposed to make_review_sheet.py which checks text lines.

    python scripts/make_annotation_review_sheet.py --split test
    python scripts/make_annotation_review_sheet.py --split test_unseen --out data/review/test_unseen_annotation_review.xlsx

One row per page: the annotated preview image (boxes drawn on the page), who made the annotation
(gold = human in Label Studio, gemini = Gemini Vision, not human-checked,
"gemini, hand-corrected" = Gemini output later fixed by hand/script, still not human-verified), the extracted field
values, box counts, and empty reviewer columns. Gemini pages are listed first.
Reads data/processed/pages/*.json and data/annotations/export.json; nothing is modified.
"""
import argparse, collections, io, json, os, sys, zipfile
from PIL import Image
import openpyxl
from openpyxl.drawing.image import Image as XLImage
from openpyxl.styles import Alignment, Font, PatternFill

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths as P

LABELS = ["header_department", "reference_no", "date", "subject", "body", "table",
          "stamp_signature", "distribution_list"]


# Gemini pages whose boxes/text were later corrected by hand/script (still NOT human-verified).
HAND_CORRECTED = {"AJK_0037_p01", "AJK_0046_p01", "AJK_0143_p01"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--split", default="test")
    ap.add_argument("--out", default=None)
    ap.add_argument("--thumb-w", type=int, default=520)
    a = ap.parse_args()
    out = a.out or os.path.join("data", "review", "%s_annotation_review.xlsx" % a.split)

    gem = set()
    z = os.path.join("data", "annotations", "gemini_cache.zip")
    cache = os.path.join("data", "annotations", "gemini_cache")
    if os.path.isdir(cache):
        gem |= {f[:-5] for f in os.listdir(cache) if f.endswith(".json")}
    if os.path.exists(z):
        gem |= {n.split("/")[-1][:-5] for n in zipfile.ZipFile(z).namelist() if n.endswith(".json")}

    pages = []
    for fn in os.listdir(os.path.join("data", "processed", "pages")):
        p = json.load(open(os.path.join("data", "processed", "pages", fn), encoding="utf-8"))
        if p["split"] == a.split:
            pages.append(p)
    pages.sort(key=lambda p: (p["page_id"] not in gem, p["page_id"]))

    wb = openpyxl.Workbook(); ws = wb.active; ws.title = a.split
    head = ["#", "preview", "page_id", "type", "annotator", "department", "reference_no", "date", "subject",
            "page_flags", "boxes (label:count)", "boxes_ok (yes/no)", "fields_ok (yes/no)", "issues", "reviewer", "review_date"]
    ws.append(head)
    for c in ws[1]:
        c.font = Font(bold=True, color="FFFFFF"); c.fill = PatternFill("solid", fgColor="305496")
        c.alignment = Alignment(wrap_text=True, vertical="center")
    widths = [5, 75, 16, 8, 11, 34, 18, 18, 18, 22, 30, 12, 12, 40, 12, 12]
    for i, w in enumerate(widths):
        ws.column_dimensions[openpyxl.utils.get_column_letter(i + 1)].width = w

    for i, p in enumerate(pages, 1):
        pid = p["page_id"]
        F = p["fields"]
        cnt = collections.Counter(r["label"] for r in p["regions"] if r["label"] in LABELS)
        who = ("gemini, hand-corrected" if pid in HAND_CORRECTED else "gemini") if pid in gem else "gold"
        txt = lambda k: (F[k]["text"] if F[k] else "(absent)")
        ws.append([i, None, pid, p["type"], who, txt("department"), txt("reference_no"), txt("date"), txt("subject"),
                   ", ".join(p["page_flags"]), ", ".join("%s:%d" % (k, cnt[k]) for k in LABELS if cnt[k]),
                   None, None, None, None, None])
        r = i + 1
        prev = os.path.join("data", "previews", pid + "_annotated.png")
        if os.path.exists(prev):
            im = Image.open(prev).convert("RGB")
            h = int(im.height * a.thumb_w / im.width)
            im = im.resize((a.thumb_w, h), Image.LANCZOS)
            buf = io.BytesIO(); im.save(buf, "JPEG", quality=80); buf.seek(0)
            xi = XLImage(buf); xi.width, xi.height = a.thumb_w, h
            ws.add_image(xi, "B%d" % r)
            ws.row_dimensions[r].height = h * 0.75
        else:
            ws.cell(r, 2, "preview missing")
        for c in ws[r]:
            c.alignment = Alignment(wrap_text=True, vertical="top")
        if who != "gold":
            ws.cell(r, 5).fill = PatternFill("solid", fgColor="FFE699")
    ws.freeze_panes = "C2"
    os.makedirs(os.path.dirname(out), exist_ok=True)
    wb.save(out)
    print("wrote %s: %d pages (%d gemini)" % (out, len(pages), sum(p["page_id"] in gem for p in pages)))


if __name__ == "__main__":
    main()
