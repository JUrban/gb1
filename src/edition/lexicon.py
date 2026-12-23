"""Cumulative outline lexicon of the manuscript (HANDOFF §4 "cumulative lexicon", §5.5).

  transcription/occurrences.tsv   one row per written word: crop id, place on the page, reading
  transcription/lexicon.tsv       one row per word form: count, pages, best exemplars, dictionary reference, confidence
  edition/outlines/sheet_NN.jpg   contact sheets: the most frequent word forms, each with several of Bernays's outlines

Word positions come from CTC forced alignment of the expert transcription to the line
images (src/htr/wordbank.py); `logp` is the mean log-probability per character of that
alignment (0 = perfect), so the columns say how far the crop can be trusted.

Confidence of a lexicon entry (is this outline really this word?):
  H  at least 3 occurrences on hand-aligned lines with a good forced alignment (logp >= -0.5)
  M  at least 1 such occurrence, or at least 3 on automatically aligned lines
  L  anything else (single automatic occurrence, poor alignment)

    python src/edition/lexicon.py [--bank data/wordbank_all]
"""
from __future__ import annotations

import argparse, csv, json, os, re, sys
from collections import defaultdict

import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from alignfmt import ROOT  # noqa: E402
from htr.charset import normalize  # noqa: E402

WORD = re.compile(r"[a-zäöü]+")
GOOD = -0.5
ENDINGS = ("", "e", "en", "er", "es", "em", "n", "s", "ern", "ung", "ungen", "t", "te", "ten", "st", "et")


def page_bbox(geom, x0, x1):
    """Word columns [x0,x1) of the normalised line image -> bounding box in the rectified page image."""
    M = np.array(geom["M"], np.float64)
    A = np.vstack([M, [0, 0, 1]])
    inv = np.linalg.inv(A)
    pts = np.array([[x0 + geom["c0"], geom["top"], 1], [x1 + geom["c0"], geom["top"], 1],
                    [x0 + geom["c0"], geom["top"] + 96, 1], [x1 + geom["c0"], geom["top"] + 96, 1]], np.float64).T
    q = inv @ pts
    xs, ys = q[0] + geom["x0"], q[1] + geom["y0"]
    return int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())


def ruess_index():
    idx = {}
    p = f"{ROOT}/data/ruess/pairs.jsonl"
    pn = {}
    if os.path.exists(f"{ROOT}/data/ruess/pagenums.json"):
        pn = json.load(open(f"{ROOT}/data/ruess/pagenums.json"))["pages"]
    if os.path.exists(p):
        for ln in open(p, encoding="utf-8"):
            r = json.loads(ln)
            if r.get("grade") in ("A", "B") and r.get("word"):
                w = normalize(r["word"])
                scan = r["id"][:5]
                ref = f"Ruess {r['id']}" + (f" (p. {pn[scan]})" if pn.get(scan) else f" (scan {scan[1:]})") + f" [{r['grade']}]"
                idx.setdefault(w, ref)
    return idx


def ruess_ref(w, idx):
    if w in idx:
        return idx[w], "exact"
    for e in sorted(ENDINGS, key=len, reverse=True):
        if e and w.endswith(e) and len(w) - len(e) >= 3:
            b = w[: -len(e)]
            for cand in (b, b + "e", b + "en"):
                if cand in idx:
                    return idx[cand], f"base form {cand}"
    return "", ""


def ranges(pages):
    pages = sorted(set(pages))
    out, a = [], None
    for p in pages + [None]:
        if a is None:
            a = b = p
        elif p is not None and p == b + 1:
            b = p
        else:
            out.append(str(a) if a == b else f"{a}-{b}")
            a = b = p
    return ",".join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bank", default=f"{ROOT}/data/wordbank_all")
    ap.add_argument("--sheets", type=int, default=240, help="number of word forms on contact sheets")
    a = ap.parse_args()
    recs = [json.loads(l) for l in open(f"{a.bank}/index.jsonl", encoding="utf-8")]
    geoms = {}
    ridx = ruess_index()
    occ, forms = [], defaultdict(list)
    for r in recs:
        pg = r["page"]
        if pg not in geoms:
            geoms[pg] = {l["line"]: l["geom"] for l in json.load(open(f"{ROOT}/data/lines/p{pg:03d}.json"))["lines"]}
        bb = page_bbox(geoms[pg][r["line"]], r["x0"], r["x1"])
        m = WORD.search(normalize(r["tok"]))
        norm = m.group() if m and r["tok"] != "¤" else ""
        src = "auto" if r["auto"] else ("hand~" if r["approx"] else "hand")
        o = dict(crop=r["id"], page=pg, line=r["line"], word=r["k"], written=r["tok"], norm=norm,
                 bbox=",".join(map(str, bb)), image=f"data/pages/p{pg:03d}.png", alignment=src, logp=r["logp_char"])
        occ.append(o)
        if norm:
            forms[norm].append(o)
    os.makedirs(f"{ROOT}/transcription", exist_ok=True)
    with open(f"{ROOT}/transcription/occurrences.tsv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, ["crop", "page", "line", "word", "written", "norm", "bbox", "image", "alignment", "logp"], delimiter="\t")
        w.writeheader(); w.writerows(occ)
    rows = []
    for norm, os_ in forms.items():
        good_hand = [o for o in os_ if o["alignment"] == "hand" and o["logp"] >= GOOD]
        good_auto = [o for o in os_ if o["alignment"] != "hand" and o["logp"] >= GOOD]
        conf = "H" if len(good_hand) >= 3 else "M" if (good_hand or len(good_auto) >= 3) else "L"
        best = sorted(os_, key=lambda o: (o["alignment"] != "hand", -o["logp"]))[:5]
        ref, how = ruess_ref(norm, ridx)
        written = sorted({re.sub(r"[.,:;!?()„“]", "", o["written"]) for o in os_})
        rows.append(dict(norm=norm, written=" ".join(written[:4]), n=len(os_), pages=ranges(o["page"] for o in os_),
                         exemplars=" ".join(o["crop"] for o in best), reference=ref, ref_match=how, confidence=conf,
                         note="" if ref else "not in Ruess (A/B) under this or a base form"))
    rows.sort(key=lambda r: (-r["n"], r["norm"]))
    with open(f"{ROOT}/transcription/lexicon.tsv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, ["norm", "written", "n", "pages", "exemplars", "reference", "ref_match", "confidence", "note"], delimiter="\t")
        w.writeheader(); w.writerows(rows)
    # contact sheets
    os.makedirs(f"{ROOT}/edition/outlines", exist_ok=True)
    per, cellw, cellh, ncol = 30, 150, 100, 8
    top = [r for r in rows if r["confidence"] in "HM"][: a.sheets]
    for s in range(0, len(top), per):
        chunk = top[s:s + per]
        sheet = np.full((cellh * len(chunk), 190 + ncol * cellw, 3), 255, np.uint8)
        for i, r in enumerate(chunk):
            y = i * cellh
            cv2.putText(sheet, r["norm"].replace("ä", "ae").replace("ö", "oe").replace("ü", "ue")[:17], (6, y + 45), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 0, 0), 1, cv2.LINE_AA)
            cv2.putText(sheet, f"n={r['n']} {r['confidence']}", (6, y + 70), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (90, 90, 90), 1, cv2.LINE_AA)
            ex = sorted(forms[r["norm"]], key=lambda o: (o["alignment"] != "hand", -o["logp"]))[:ncol]
            for j, o in enumerate(ex):
                im = cv2.imread(f"{a.bank}/img/{o['crop']}.png", 0)
                if im is None:
                    continue
                im = 255 - im
                if im.shape[1] > cellw - 8:
                    im = cv2.resize(im, (cellw - 8, int(96 * (cellw - 8) / im.shape[1])), interpolation=cv2.INTER_AREA)
                h_, w_ = im.shape
                x = 190 + j * cellw + 4
                sheet[y + 2:y + 2 + h_, x:x + w_] = im[:, :, None]
            cv2.line(sheet, (0, y + cellh - 1), (sheet.shape[1], y + cellh - 1), (200, 200, 200), 1)
        cv2.imwrite(f"{ROOT}/edition/outlines/sheet_{s // per + 1:02d}.jpg", sheet, [cv2.IMWRITE_JPEG_QUALITY, 80])
    from collections import Counter
    print("occurrences", len(occ), "forms", len(rows), dict(Counter(r["confidence"] for r in rows)),
          "with Ruess reference", sum(1 for r in rows if r["reference"]))


if __name__ == "__main__":
    main()
