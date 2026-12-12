#!/usr/bin/env python3
"""
bidi_visual.py: reading-order text -> left-to-right (visual) character sequence, following the PRINTED convention.

Why not python-bidi / the browser default: the strict Unicode rule turns `10-12-2021` after an Urdu word into
`2021-12-10`. The real notices print it as `10-12-2021` and the project's reading-order rule keeps it that way.

Rule (an RTL paragraph, as in an Urdu line):
  * a TOKEN (space separated) with no Urdu letter and at least one Latin letter or digit is an LTR token; consecutive
    LTR tokens form one LTR unit and keep their internal order ("Part-II BISE", "10-12-2021", "(IBCC)")
  * every other token is RTL: its LTR runs (Latin letters, digits, and - . / , : between them) keep their order,
    the rest is reversed character by character with brackets mirrored; runs are laid out right to left
  * units are laid out right to left
to_visual() returns [(logical_token_index, visual_string)] in left-to-right order, so word boxes found on the
visual line map straight back to the logical words; no inverse function is needed.

    python scripts/bidi_visual.py --check data/synthetic/set_c      # compare with the browser's word placement
"""
import argparse
import csv
import json
import re

URDU_LETTER = re.compile(r"[؀-؟ؠ-ۯۺ-ۿ]")
LTR_CHAR = re.compile(r"[A-Za-z0-9۰-۹]")
JOIN = "-./,:"
MIRROR = str.maketrans("()[]{}<>«»", ")(][}{><»«")


def is_ltr_token(tok):
    return not URDU_LETTER.search(tok) and LTR_CHAR.search(tok) is not None


def _rtl_token_visual(tok):
    runs, cur, kind = [], "", None            # kind: 'L' or 'R'
    for i, ch in enumerate(tok):
        k = "L" if LTR_CHAR.match(ch) else "R"
        if ch in JOIN and 0 < i < len(tok) - 1 and LTR_CHAR.match(tok[i - 1]) and LTR_CHAR.match(tok[i + 1]):
            k = "L"                              # separator inside a number / code: stays with the LTR run
        if k != kind and cur:
            runs.append((kind, cur)); cur = ""
        kind, cur = k, cur + ch
    if cur:
        runs.append((kind, cur))
    vis = [(r if k == "L" else r[::-1].translate(MIRROR)) for k, r in runs]
    return "".join(reversed(vis))


def to_visual(text):
    """[(logical_index, visual_token)] in left-to-right order."""
    toks = text.split()
    units, i = [], 0
    while i < len(toks):
        if is_ltr_token(toks[i]):
            j = i
            while j < len(toks) and is_ltr_token(toks[j]):
                j += 1
            units.append([(k, toks[k]) for k in range(i, j)])
            i = j
        else:
            units.append([(i, _rtl_token_visual(toks[i]))])
            i += 1
    return [t for u in reversed(units) for t in u]


def visual_string(text):
    return " ".join(v for _, v in to_visual(text))


def check(folder):
    rows = list(csv.DictReader(open(folder + "/labels.tsv", encoding="utf-8"), delimiter="\t"))
    ok = n = 0
    bad = []
    for r in rows:
        ws = r["text"].split()
        if len(ws) < 2:
            continue
        bx = json.loads(r["word_boxes"])
        browser = [i for i, _ in sorted(enumerate(bx), key=lambda t: t[1][0] + t[1][2] / 2)]
        mine = [i for i, _ in to_visual(r["text"])]
        n += 1
        ok += browser == mine
        if browser != mine and len(bad) < 6:
            bad.append((r["text"], browser, mine))
    print("lines %d, word order identical to the browser's: %d (%.2f%%)" % (n, ok, 100.0 * ok / n))
    for b in bad:
        print(b)


def selftest():
    r = lambda w: w[::-1]
    assert visual_string("مورخہ 10-12-2021") == "10-12-2021 " + r("مورخہ")
    assert visual_string("Part-II BISE") == "Part-II BISE"
    assert visual_string("نمبر (IBCC) ہے") == r("ہے") + " (IBCC) " + r("نمبر")
    assert visual_string("تا 25.8.18 بتاریخ") == r("بتاریخ") + " 25.8.18 " + r("تا")
    assert [i for i, _ in to_visual("a b کا c d")] == [3, 4, 2, 0, 1]
    assert _rtl_token_visual("2018ء") == "ء2018"
    assert _rtl_token_visual("(کتاب)") == "(" + r("کتاب") + ")"          # brackets mirror, so they still enclose the word
    print("selftest ok")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--check")
    a = ap.parse_args()
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    selftest()
    if a.check:
        check(a.check)
