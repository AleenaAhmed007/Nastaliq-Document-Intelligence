#!/usr/bin/env python3
"""
synth_render.py: render synthetic Nastaliq line images (with word boxes) and degrade them like scans / photos.

    python scripts/synth_render.py --n 2000 --out data/synthetic/set_a           # needs data/synthetic/corpus.tsv
    python scripts/synth_render.py --n 40 --out data/synthetic/preview --montage

Output (in --out):
    images/S000001.png ...   grayscale line crops
    labels.tsv               image, text (reading order), font, n_words, word_boxes
                             word_boxes = JSON list of [x, y, w, h] per word, same order as text.split()
The text is the LOGICAL string; Chromium does the bidi layout and the shaping, so an English word or a date
inside an Urdu line is laid out left to right exactly as in a printed notice. Word boxes come from the browser
(one span per word) and follow the geometric augmentation, so synthetic words have exact ground truth.

Degradations (random per line): ink colour and weight, paper tone and texture, uneven lighting, small rotation
and shear, blur, down-and-up scaling (low resolution), sensor noise, JPEG artefacts, faint speckle, and the
cut-off ink / faint strokes of a photocopy. Strength is drawn per line, so clean and ugly lines are both common.
Fonts: assets/fonts (OFL). Add more Nastaliq fonts by dropping .ttf files there and listing them in FONTS.
"""
import argparse
import asyncio
import csv
import html
import json
import os
import pathlib
import random
import re
import sys

import cv2
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT_DIR = os.path.join(ROOT, "assets", "fonts")
# name -> (file, weight options, sampling weight). Nastaliq faces dominate; Naskh is a minority style.
FONTS = {"NotoNastaliq": ("NotoNastaliqUrdu-VF.ttf", [400, 500, 600, 700], 5),
         "Gulzar": ("Gulzar-Regular.ttf", [400], 4),
         "NotoNaskh": ("NotoNaskhArabic-VF.ttf", [400, 500, 700], 1)}
LINE_GAP = 40


URDU_LETTER = re.compile(r"[؀-؟ؠ-ۯۺ-ۿ]")      # Arabic-block letters (not the ۰-۹ digits)


def is_ltr_token(tok):
    """A token typed in Latin letters / digits / their punctuation, no Urdu letter: printed left to right as one unit."""
    return not URDU_LETTER.search(tok) and re.search(r"[A-Za-z0-9۰-۹]", tok) is not None


def layout_html(text):
    """One <span class=w> per word. Consecutive LTR tokens ('Part-II BISE', '10-12-2021') are wrapped in a single
    LTR isolate, so they read left to right inside the Urdu line exactly as in the printed notices. (The browser's
    default bidi rule would show 10-12-2021 as 2021-12-10 after an Urdu word, which is NOT how the real notices print.)"""
    toks, out, i = text.split(), [], 0
    while i < len(toks):
        if is_ltr_token(toks[i]):
            j = i
            while j < len(toks) and is_ltr_token(toks[j]):
                j += 1
            out.append('<bdi dir="ltr">%s</bdi>' % " ".join('<span class="w">%s</span>' % html.escape(t) for t in toks[i:j]))
            i = j
        else:
            out.append('<span class="w">%s</span>' % html.escape(toks[i]))
            i += 1
    return " ".join(out)


def build_html(items, rng):
    css = "".join("@font-face{font-family:%s;src:url('%s');font-weight:100 900}" %
                  (k, pathlib.Path(os.path.abspath(os.path.join(FONT_DIR, v[0]))).as_uri())
                  for k, v in FONTS.items() if os.path.exists(os.path.join(FONT_DIR, v[0])))
    divs = []
    for i, (text, font, weight, size) in enumerate(items):
        words = layout_html(text)
        divs.append('<div class="l" id="l%d" dir="rtl" style="font-family:%s;font-weight:%d;font-size:%dpx">%s</div>'
                    % (i, font, weight, size, words))
    return ("<html><meta charset=utf-8><style>%s body{margin:0;background:#fff;color:#000}"
            ".l{display:inline-block;white-space:nowrap;margin:%dpx 20px;padding:14px 12px;line-height:1.9}"
            ".w{display:inline}</style><body>%s</body></html>" % (css, LINE_GAP // 2, "<br>".join(divs)))


JS = """() => [...document.querySelectorAll('.l')].map(l => {
  const r = l.getBoundingClientRect(), x0 = r.left + window.scrollX, y0 = r.top + window.scrollY;
  return {x: x0, y: y0, w: r.width, h: r.height,
          words: [...l.querySelectorAll('.w')].map(w => { const q = w.getBoundingClientRect();
                  return [q.left + window.scrollX - x0, q.top + window.scrollY - y0, q.width, q.height]; })};
})"""


async def render_batch(page, items, rng, tmp):
    path = os.path.join(tmp, "batch.html")
    open(path, "w", encoding="utf-8").write(build_html(items, rng))
    await page.goto(pathlib.Path(os.path.abspath(path)).as_uri())        # absolute file:// URL (a relative path pointed at /)
    await page.evaluate("document.fonts.ready")
    await page.wait_for_timeout(250)
    boxes = await page.evaluate(JS)
    png = await page.screenshot(full_page=True)
    sheet = cv2.imdecode(np.frombuffer(png, np.uint8), cv2.IMREAD_GRAYSCALE)
    out = []
    for b in boxes:
        x, y, w, h = int(b["x"]), int(b["y"]), int(np.ceil(b["w"])), int(np.ceil(b["h"]))
        crop = sheet[y:y + h, x:x + w]
        out.append((crop, [[q[0], q[1], q[2], q[3]] for q in b["words"]]))
    return out


# ---------------------------------------------------------------- degradation
def tight_crop(img, wboxes, rng):
    """Crop to the ink with a small random margin, like an annotator's box; shift word boxes to match."""
    ink = np.where(img < 200)
    if len(ink[0]) == 0:
        return img, wboxes
    y0, y1, x0, x1 = ink[0].min(), ink[0].max(), ink[1].min(), ink[1].max()
    m = [rng.randint(1, 10) for _ in range(4)]
    y0, y1 = max(0, y0 - m[0]), min(img.shape[0], y1 + 1 + m[1])
    x0, x1 = max(0, x0 - m[2]), min(img.shape[1], x1 + 1 + m[3])
    img = img[y0:y1, x0:x1]
    return img, [tighten(img, [b[0] - x0, b[1] - y0, b[2], b[3]]) for b in wboxes]


def tighten(img, b):
    """Shrink a browser word box to the ink inside it (the browser box spans the whole line height)."""
    H, W = img.shape
    xa, xb = max(0, int(b[0])), min(W, int(np.ceil(b[0] + b[2])))
    ya, yb = max(0, int(b[1])), min(H, int(np.ceil(b[1] + b[3])))
    ink = np.where(img[ya:yb, xa:xb] < 160)
    if len(ink[0]) == 0:
        return [float(xa), float(ya), float(max(1, xb - xa)), float(max(1, yb - ya))]
    return [float(xa + ink[1].min()), float(ya + ink[0].min()),
            float(ink[1].max() - ink[1].min() + 1), float(ink[0].max() - ink[0].min() + 1)]


def lowfreq(h, w, rng, scale=64):
    n = rng.random()
    g = np.random.RandomState(rng.randint(0, 2 ** 31)).rand(max(2, h // scale + 2), max(2, w // scale + 2)).astype(np.float32)
    return cv2.resize(g, (w, h), interpolation=cv2.INTER_CUBIC)


def degrade(img, wboxes, rng):
    img, wboxes = tight_crop(img, wboxes, rng)
    h, w = img.shape
    ink = (255 - img).astype(np.float32) / 255.0
    strength = rng.choice([0.0, 0.0, 0.3, 0.6, 1.0])                  # how ugly this line gets
    # ink weight: thin or bold strokes
    k = rng.choice([0, 0, 1, -1])
    if k:
        ker = np.ones((2, 2), np.uint8)
        ink = cv2.dilate(ink, ker) if k > 0 else cv2.erode(ink, ker)
    ink_col = rng.uniform(0.0, 0.35 + 0.3 * strength)                 # darkest ink value (0 = black)
    paper = rng.uniform(0.80, 1.0) if strength else rng.uniform(0.93, 1.0)
    bg = np.full((h, w), paper, np.float32)
    bg *= 1.0 - 0.18 * strength * lowfreq(h, w, rng)                  # uneven lighting / shadow
    bg += np.random.RandomState(rng.randint(0, 2 ** 31)).randn(h, w).astype(np.float32) * 0.02 * (1 + strength)
    out = bg * (1.0 - ink * (1.0 - ink_col))
    # faint photocopy strokes
    if rng.random() < 0.3 * strength:
        out = np.clip(out + 0.35 * strength * (cv2.GaussianBlur(ink, (0, 0), 1.5) < 0.2) * ink, 0, 1)
    out = (np.clip(out, 0, 1) * 255).astype(np.uint8)
    # geometry: rotation + shear + slight aspect change; word boxes follow
    ang, sh, sx = rng.uniform(-1.5, 1.5) * (0.3 + strength), rng.uniform(-0.06, 0.06) * strength, rng.uniform(0.9, 1.1)
    M = cv2.getRotationMatrix2D((w / 2, h / 2), ang, 1.0)
    M[0, 1] += sh
    M[0, :] *= sx
    pad = int(0.15 * max(h, w))
    nw, nh = int(w * sx + pad), int(h + pad)
    M[0, 2] += pad / 2
    M[1, 2] += pad / 2
    fill = int(np.median(out[:2]) if out.size else 255)
    out = cv2.warpAffine(out, M, (nw, nh), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=fill)
    nb = []
    for (x, y, bw, bh) in wboxes:
        pts = np.array([[x, y, 1], [x + bw, y, 1], [x, y + bh, 1], [x + bw, y + bh, 1]], np.float32) @ M.T
        nb.append([float(pts[:, 0].min()), float(pts[:, 1].min()), float(np.ptp(pts[:, 0])), float(np.ptp(pts[:, 1]))])
    # trim the empty border the rotation added, with a small random margin; word boxes shift with it
    inkm = np.where(out < fill - 45)
    if len(inkm[0]):
        m = [rng.randint(1, 10) for _ in range(4)]
        ty0, ty1 = max(0, inkm[0].min() - m[0]), min(out.shape[0], inkm[0].max() + 1 + m[1])
        tx0, tx1 = max(0, inkm[1].min() - m[2]), min(out.shape[1], inkm[1].max() + 1 + m[3])
        out = out[ty0:ty1, tx0:tx1]
        nb = [[b[0] - tx0, b[1] - ty0, b[2], b[3]] for b in nb]
    # low resolution: shrink then enlarge
    if rng.random() < 0.25 + 0.4 * strength:
        f = rng.uniform(0.3, 0.8)
        out = cv2.resize(cv2.resize(out, None, fx=f, fy=f, interpolation=cv2.INTER_AREA), (out.shape[1], out.shape[0]),
                         interpolation=cv2.INTER_LINEAR)
    sigma = rng.uniform(0, 0.6 + 1.4 * strength)
    if sigma > 0.3:
        out = cv2.GaussianBlur(out, (0, 0), sigma)
    if strength and rng.random() < 0.7:
        out = np.clip(out.astype(np.float32) + np.random.RandomState(rng.randint(0, 2 ** 31)).randn(*out.shape) * 6 * strength,
                      0, 255).astype(np.uint8)
    if strength and rng.random() < 0.4:                               # speckle / dust
        for _ in range(rng.randint(2, 18)):
            cv2.circle(out, (rng.randrange(out.shape[1]), rng.randrange(out.shape[0])), rng.randint(0, 1), int(rng.uniform(40, 160)), -1)
    q = rng.randint(25, 95) if strength else rng.randint(70, 98)
    out = cv2.imdecode(cv2.imencode(".jpg", out, [cv2.IMWRITE_JPEG_QUALITY, q])[1], cv2.IMREAD_GRAYSCALE)
    return out, nb


def load_corpus(path, kinds):
    rows = list(csv.DictReader(open(path, encoding="utf-8"), delimiter="\t"))
    return {k: [r["text"] for r in rows if r["kind"] == k] for k in kinds}


async def run(a):
    from playwright.async_api import async_playwright          # only the renderer needs it, not training
    rng = random.Random(a.seed)
    pools = load_corpus(os.path.join(ROOT, "data", "synthetic", "corpus.tsv"), ["wiki", "template"])

    def pick():                                                       # a.template_share of lines come from the templates
        tmpl = rng.random() < a.template_share
        return tmpl, rng.choice(pools["template"] if tmpl else pools["wiki"])
    os.makedirs(os.path.join(a.out, "images"), exist_ok=True)
    tmp = os.path.join(a.out, "_tmp")
    os.makedirs(tmp, exist_ok=True)
    have = [k for k, v in FONTS.items() if os.path.exists(os.path.join(FONT_DIR, v[0]))]
    fw = [FONTS[k][2] for k in have]
    labels, done, fails = [], 0, 0
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page(viewport={"width": 2400, "height": 800})
        while done < a.n:
            batch = []
            for _ in range(min(a.batch, a.n - done)):
                is_tmpl, t = pick()
                if not is_tmpl and rng.random() < a.join and len(t.split()) < 8:   # join short Wikipedia pieces only
                    t = t + " " + pools["wiki"][rng.randrange(len(pools["wiki"]))]
                if len(t) > 110:                                        # keep lines to a size the browser can screenshot
                    t = " ".join(t.split()[:14])
                font = rng.choices(have, fw)[0]
                batch.append((t, font, rng.choice(FONTS[font][1]), rng.randint(26, 54)))
            try:
                rendered = await render_batch(page, batch, rng, tmp)
            except Exception as e:                                     # one bad batch must not stop the run, a broken setup must
                import traceback
                fails += 1
                print("  batch failed (%d in a row): %s" % (fails, str(e)[:300]), flush=True)
                if fails >= 4:
                    traceback.print_exc()
                    sys.exit("rendering keeps failing, see the error above (fonts, Chromium, or page size)")
                await page.close()
                page = await browser.new_page(viewport={"width": 2400, "height": 800})
                continue
            fails = 0
            for (text, font, weight, size), (crop, wb) in zip(batch, rendered):
                if crop.size == 0 or crop.shape[1] > 4000:
                    continue
                img, boxes = (tight_crop(crop, wb, rng) if a.clean else degrade(crop, wb, rng))
                done += 1
                name = "S%06d.png" % done
                cv2.imwrite(os.path.join(a.out, "images", name), img)
                labels.append((name, text, font, len(text.split()), json.dumps([[round(v, 1) for v in b] for b in boxes])))
            print("  rendered %d/%d" % (done, a.n), flush=True)
        await browser.close()
    with open(os.path.join(a.out, "labels.tsv"), "w", encoding="utf-8", newline="") as f:
        f.write("image\ttext\tfont\tn_words\tword_boxes\n")
        for r in labels:
            f.write("\t".join(map(str, r)) + "\n")
    if a.montage:
        make_montage(a.out, labels)
    print("wrote %d lines to %s" % (len(labels), a.out))


def make_montage(out, labels, n=14):
    rows = []
    for name, text, font, nw, wb in labels[:n]:
        im = cv2.imread(os.path.join(out, "images", name), 0)
        vis = cv2.cvtColor(im, cv2.COLOR_GRAY2BGR)
        for x, y, w, h in json.loads(wb):
            cv2.rectangle(vis, (int(x), int(y)), (int(x + w), int(y + h)), (0, 0, 255), 1)
        s = 900 / vis.shape[1] if vis.shape[1] > 900 else 1
        rows.append(cv2.resize(vis, None, fx=s, fy=s))
    W = max(r.shape[1] for r in rows)
    sheet = np.full((sum(r.shape[0] + 6 for r in rows), W, 3), 255, np.uint8)
    y = 0
    for r in rows:
        sheet[y:y + r.shape[0], :r.shape[1]] = r
        y += r.shape[0] + 6
    cv2.imwrite(os.path.join(out, "montage.png"), sheet)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=2000)
    ap.add_argument("--out", default=os.path.join("data", "synthetic", "set_a"))
    ap.add_argument("--template-share", type=float, default=0.35,
                    help="share of lines from the notice templates (dates, refs, English); real val is ~40%% Urdu-only")
    ap.add_argument("--batch", type=int, default=40)
    ap.add_argument("--join", type=float, default=0.5)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--montage", action="store_true")
    ap.add_argument("--clean", action="store_true",
                    help="save clean tight crops + word boxes only (no degradation); training applies degrade() on the fly")
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    asyncio.run(run(a))


if __name__ == "__main__":
    main()
