#!/usr/bin/env python3
"""
synth_corpus.py: build the text corpus the synthetic line generator renders.

    python scripts/synth_corpus.py --wiki-pages 900        # fetch Urdu Wikipedia + write data/synthetic/corpus.tsv

Two sources, each row = (kind, text in READING ORDER):
  wiki      sentences / clauses from Urdu Wikipedia introductions (CC BY-SA), cut to 2-16 words
  template  notice-style lines: department names, dates, reference numbers, English abbreviations, URLs,
            fees and schedules, with Western and Urdu digits mixed the way the real notices mix them.
Templates are written here by hand; no text comes from the val / test / test_unseen annotation.

Leakage guard: every verified line of val, test and test_unseen (data/annotations/verified_lines.tsv, plus the
original gold text of those splits in data/processed/lines.tsv) is normalised and removed from the corpus if it
appears verbatim, and the script prints how many were removed.
"""
import argparse
import csv
import json
import os
import random
import re
import sys
import time
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "data", "synthetic")
UA = "research-dataset-collector/1.0 (academic OCR project)"
URDU_DIGITS = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")


def norm(t):
    t = re.sub(r"[ً-ٰٟـ]", "", t).translate(str.maketrans("يكه", "یکہ"))
    return re.sub(r"\s+", " ", t).strip()


# ---------------------------------------------------------------- Wikipedia
def fetch_wiki(n_pages, delay=0.6):
    sents, got = [], 0
    while got < n_pages:
        q = urllib.parse.urlencode({"action": "query", "generator": "random", "grnnamespace": 0, "grnlimit": 20,
                                    "prop": "extracts", "exintro": 1, "explaintext": 1, "exlimit": 20, "format": "json"})
        req = urllib.request.Request("https://ur.wikipedia.org/w/api.php?" + q, headers={"User-Agent": UA})
        try:
            data = json.load(urllib.request.urlopen(req, timeout=30))
        except Exception as e:
            print("wiki fetch error:", str(e)[:80]); time.sleep(3); continue
        for p in data.get("query", {}).get("pages", {}).values():
            text = p.get("extract", "")
            if text:
                got += 1
                for para in text.split("\n"):
                    for s in re.split(r"[۔؟!]\s*", para):
                        s = s.strip()
                        sents.append(s)
        print("  wiki pages: %d" % got, flush=True)
        time.sleep(delay)
    return sents


def clauses(sent, rng):
    """Cut a sentence into line-sized pieces of 2-16 words, like a printed line."""
    ws = sent.split()
    out, i = [], 0
    while i < len(ws):
        n = rng.randint(4, 14)
        piece = ws[i:i + n]
        if len(piece) >= 2:
            out.append(" ".join(piece))
        i += n
    return out


def usable(t):
    if not (6 <= len(t) <= 120):
        return False
    urdu = len(re.findall(r"[؀-ۿ]", t))
    if urdu < 0.6 * len(t.replace(" ", "")):
        return False
    return not re.search(r"[一-鿿぀-ヿ]", t)          # no CJK


# ---------------------------------------------------------------- templates
DEPTS = ["آزاد جموں وکشمیر انٹرمیڈیٹ و ثانوی تعلیمی بورڈ میرپور", "بورڈ آف انٹرمیڈیٹ اینڈ سیکنڈری ایجوکیشن لاہور",
         "بورڈ آف انٹرمیڈیٹ اینڈ سیکنڈری ایجوکیشن ملتان", "بورڈ آف انٹرمیڈیٹ اینڈ سیکنڈری ایجوکیشن راولپنڈی",
         "حکومت پاکستان وزارت مذہبی امور و بین المذاہب ہم آہنگی", "اسلامی نظریاتی کونسل اسلام آباد",
         "پاکستان ریلوے ہیڈ کوارٹرز آفس لاہور", "پاکستان الیکٹرانک میڈیا ریگولیٹری اتھارٹی",
         "سوئی ناردرن گیس پائپ لائنز لمیٹڈ", "فیصل آباد الیکٹرک سپلائی کمپنی لمیٹڈ", "وفاقی بورڈ آف ریونیو حکومت پاکستان",
         "جامعہ پنجاب لاہور", "وفاقی اردو یونیورسٹی کراچی", "ڈائریکٹوریٹ جنرل تعلقات عامہ", "محکمہ تعلیم حکومت پنجاب",
         "دفتر ناظم امتحانات", "سیکرٹری بورڈ", "چیئرمین بورڈ", "کنٹرولر امتحانات", "رجسٹرار یونیورسٹی"]
SUBJ = ["پریس ریلیز", "نوٹیفکیشن", "اعلان برائے داخلہ", "ڈیٹ شیٹ", "داخلہ شیڈول", "رجسٹریشن شیڈول", "فیس شیڈول",
        "سرکلر", "ہدایات برائے امتحانات", "تاریخ میں توسیع", "امتحانی مراکز کی فہرست", "بابت سالانہ امتحان", "اطلاع برائے عام"]
PHRASES = ["سالانہ امتحان", "ضمنی امتحان", "دسویں جماعت", "نویں جماعت", "گیارہویں جماعت", "بارہویں جماعت",
           "سیکنڈری سکول سرٹیفکیٹ", "ہائر سیکنڈری سکول سرٹیفکیٹ", "داخلہ فیس", "رجسٹریشن فیس", "لیٹ فیس", "سنگل فیس",
           "ڈبل فیس", "تین گنا فیس", "سات گنا فیس", "آخری تاریخ", "بغیر فیس", "امتحانی فیس", "پرچہ", "نتیجہ"]
ENG = ["SSC", "HSSC", "IBCC", "BISE", "CNIC", "NADRA", "PDF", "Part-I", "Part-II", "Online", "Form", "Roll No", "Email",
       "WhatsApp", "SMS", "Website", "Biometric", "Pvt", "Regular", "Fee", "Date Sheet", "Notification", "SRO", "FBR",
       "PEMRA", "HEC", "NTS", "A-1", "B-2", "(IBCC)", "(NOC)", "S.R.O."]
DOMS = ["ajkbise.net", "biselahore.com", "bisegrw.edu.pk", "ibcc.edu.pk", "hec.gov.pk", "fbr.gov.pk", "pemra.gov.pk",
        "mora.gov.pk", "cii.gov.pk", "punjab.gov.pk", "nadra.gov.pk", "sngpl.com.pk", "fesco.com.pk", "pakrail.gov.pk"]
MONTHS = ["جنوری", "فروری", "مارچ", "اپریل", "مئی", "جون", "جولائی", "اگست", "ستمبر", "اکتوبر", "نومبر", "دسمبر"]
FILEWORDS = ["بورڈ", "ثانوی امتحانات", "رجسٹریشن", "داخلہ", "پی آر", "ایڈمن", "اکیڈمک", "ٹرانسپورٹ", "گیس", "ریلوے"]


def digits(s, rng, p=0.35):
    return s.translate(URDU_DIGITS) if rng.random() < p else s


def rdate(rng):
    d, m, y = rng.randint(1, 28), rng.randint(1, 12), rng.randint(2012, 2027)
    f = rng.random()
    if f < .45:
        s = "%02d-%02d-%d" % (d, m, y)
    elif f < .65:
        s = "%d/%d/%d" % (d, m, y)
    elif f < .8:
        s = "%d.%d.%02d" % (d, m, y % 100)
    elif f < .9:
        s = "%d-%d-%02d" % (d, m, y % 100)
    else:
        s = "%d %s %d" % (d, rng.choice(MONTHS), y)
    return digits(s, rng)


def rdate_digits(rng):
    while True:
        t = rdate(rng)
        if not re.search(r"[؀-ۿ]", t.translate(str.maketrans("۰۱۲۳۴۵۶۷۸۹", "0123456789"))):
            return t


def rref(rng):
    n = rng.randint(1, 9999)
    yy = rng.randint(10, 27)
    f = rng.random()
    if f < .3:
        s = "نمبر %s/%s/%d-%d" % (rng.choice(FILEWORDS), rng.choice(FILEWORDS), n, rng.randint(1, 999))
    elif f < .5:
        s = "%d-%d / %d" % (rng.randint(1000, 9999), rng.randint(1000, 9999), 2000 + yy)
    elif f < .7:
        s = "No. %s/%d/20%d" % (rng.choice(["PF", "ADM", "ACAD", "EXAM", "REG"]), n, yy)
    elif f < .85:
        s = "F.No.%d(%d)/20%d-%s" % (rng.randint(1, 99), rng.randint(1, 9), yy, rng.choice(["Admn", "Coord", "Exam"]))
    else:
        s = "نمبر بورڈ/ثانوی امتحانات/%d-%d/%d" % (rng.randint(10, 99), rng.randint(100000, 999999), yy)
    return digits(s, rng, .2)


def rcode(rng):
    """Digits-only lines as printed: reference codes, serial numbers, amounts, years, list markers."""
    f = rng.random()
    if f < .3:
        s = "%d/%d-%d" % (rng.randint(100, 999999), rng.randint(1, 99), rng.randint(1, 999))
    elif f < .5:
        s = "%d-%d / %d" % (rng.randint(1000, 9999), rng.randint(1000, 9999), rng.randint(2012, 2027))
    elif f < .65:
        s = "%d-%d" % (rng.randint(1, 99), rng.randint(1, 99999))
    elif f < .8:
        s = "%d" % rng.randint(1, 99999)
    elif f < .9:
        s = "%d." % rng.randint(1, 30)
    else:
        s = "(%d)" % rng.randint(1, 30)
    return digits(s, rng, .25)


def english_only(rng):
    f = rng.random()
    if f < .35:
        return rng.choice(ENG)
    if f < .55:
        return "www.%s" % rng.choice(DOMS)
    if f < .7:
        return "%s@%s" % (rng.choice(["info", "exam", "secretary", "controller", "admin"]), rng.choice(DOMS))
    if f < .85:
        return "%s %s" % (rng.choice(ENG), rng.choice(ENG))
    return "No. %s/%d/20%d" % (rng.choice(["PF", "ADM", "ACAD", "EXAM", "REG"]), rng.randint(1, 9999), rng.randint(10, 27))


def template(rng):
    r0 = rng.random()
    if r0 < .45:                                  # digits-only (dates, codes): ~20% of real lines
        return rdate_digits(rng) if rng.random() < .55 else rcode(rng)
    if r0 < .55:                                  # English-only: ~5% of real lines
        return english_only(rng)
    k = rng.random()
    if k < .10:
        return rng.choice(DEPTS)
    if k < .17:
        return rng.choice(SUBJ) + rng.choice(["!", "", "۔"])
    if k < .30:
        return rdate(rng)
    if k < .42:
        return rref(rng)
    if k < .52:
        return "مورخہ %s" % rdate(rng) if rng.random() < .5 else "بتاریخ %s" % rdate(rng)
    if k < .62:
        return "%s %s %s تا %s" % (rng.choice(PHRASES), digits(str(rng.randint(2018, 2027)), rng), rdate(rng), rdate(rng))
    if k < .72:
        return "%s %s روپے %s" % (rng.choice(PHRASES), digits(str(rng.randint(100, 25000)), rng), rng.choice(ENG))
    if k < .82:
        return "%s %s %s %s" % (rng.choice(PHRASES), rng.choice(ENG), rng.choice(["اور", "سے", "کے لیے", "برائے"]),
                                rng.choice(ENG))
    if k < .90:
        return "%s www.%s %s" % (rng.choice(["ویب سائٹ", "مزید معلومات کے لیے", "رابطہ"]), rng.choice(DOMS),
                                 rng.choice(["پر دیکھیں", "سے رابطہ کریں", "ملاحظہ کریں"]))
    if k < .95:
        return "%s %s" % (rng.choice(ENG), digits(str(rng.randint(1, 99999)), rng))
    return "%s (%s) %s" % (rng.choice(PHRASES), rng.choice(ENG), digits(rdate(rng), rng))


def banned(root):
    """Normalised text of every val / test / test_unseen line (verified + original gold)."""
    ban = set()
    ver = os.path.join(root, "data", "annotations", "verified_lines.tsv")
    if os.path.exists(ver):
        for r in csv.DictReader(open(ver, encoding="utf-8"), delimiter="\t"):
            if r["split"] != "train":
                ban.add(norm(r["verified_text"])); ban.add(norm(r["original_text"]))
    lt = os.path.join(root, "data", "processed", "lines.tsv")
    if os.path.exists(lt):
        for r in csv.DictReader(open(lt, encoding="utf-8"), delimiter="\t"):
            if r["split"] != "train":
                ban.add(norm(r["text"]))
    ban.discard("")
    return ban


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--wiki-pages", type=int, default=900)
    ap.add_argument("--templates", type=int, default=6000)
    ap.add_argument("--seed", type=int, default=7)
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    rng = random.Random(a.seed)
    os.makedirs(OUT, exist_ok=True)
    cache = os.path.join(OUT, "wiki_sentences.json")
    if os.path.exists(cache):
        sents = json.load(open(cache, encoding="utf-8"))
    else:
        sents = fetch_wiki(a.wiki_pages)
        json.dump(sents, open(cache, "w", encoding="utf-8"), ensure_ascii=False)
    wiki = [c for s in sents for c in clauses(s, rng) if usable(c)]
    tmpl = [template(rng) for _ in range(a.templates)]
    ban = banned(ROOT)
    rows, seen, removed = [], set(), 0
    for kind, items in (("wiki", wiki), ("template", tmpl)):
        for t in items:
            n = norm(t)
            if n in ban:
                removed += 1
            elif n not in seen:
                seen.add(n); rows.append((kind, t))
    rng.shuffle(rows)
    with open(os.path.join(OUT, "corpus.tsv"), "w", encoding="utf-8", newline="") as f:
        f.write("kind\ttext\n")
        for k, t in rows:
            f.write("%s\t%s\n" % (k, t))
    print("corpus: %d lines (wiki %d, template %d) | removed as verbatim val/test lines: %d | banned set %d"
          % (len(rows), sum(k == "wiki" for k, _ in rows), sum(k == "template" for k, _ in rows), removed, len(ban)))


if __name__ == "__main__":
    main()
