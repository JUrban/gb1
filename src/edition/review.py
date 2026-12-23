"""Review sheets: a machine reading next to Bernays's own outlines of the proposed words.

For one manuscript line the sheet shows

  * the colour crop and the clean line image, with the tokens of the machine
    reading marked where the recogniser places them (numbered);
  * for every numbered position the proposed word and its alternatives, each
    with its posterior and with up to four outlines of the same word cut from
    *transcribed* lines of the manuscript (crop ids Hs973-212_pNNN_lLL_wKK).

A reader (human or vision-language model) can then check sign by sign whether
the outline on the line looks like the known outlines of the proposed word:
the "parallel Bernays occurrence" of HANDOFF.md §4 G.  The sheet contains no
transcription of the line itself.

  python src/edition/review.py --readings data/readings --bank data/wordbank_all --pages 74 --kind U --out data/review
"""
from __future__ import annotations

import argparse, json, os, sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

ROOT = "/project"
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
PUNCT = ".,:;!?()„“"


class Bank:
    def __init__(self, path: str, drop_worst: float = 0.3):
        recs = [json.loads(l) for l in open(f"{path}/index.jsonl", encoding="utf-8")]
        thr = float(np.quantile([r["logp_char"] for r in recs], drop_worst)) if recs else 0.0
        self.path, self.by = path, {}
        for r in recs:
            if r["logp_char"] < thr or r.get("approx"):
                continue
            core = r["tok"].strip(PUNCT)
            if core:
                self.by.setdefault(core, []).append(r)
        for v in self.by.values():
            v.sort(key=lambda r: -r["logp_char"])

    def exemplars(self, word: str, n: int = 4, not_page: int | None = None):
        """Best-aligned crops of the word, from different pages where possible."""
        out, seen = [], set()
        cand = [r for r in self.by.get(word.strip(PUNCT), []) if r["page"] != not_page]
        for r in cand:
            if r["page"] in seen:
                continue
            out.append(r); seen.add(r["page"])
            if len(out) == n:
                return out
        for r in cand:
            if r not in out:
                out.append(r)
                if len(out) == n:
                    break
        return out

    def image(self, r):
        return cv2.imread(f"{self.path}/img/{r['id']}.png", 0)


def _text(d, xy, s, font, fill=0):
    d.text(xy, s, fill=fill, font=font)


def sheet(page: int, line: dict, bank: Bank, max_alts: int = 2, max_cands: int = 4, n_ex: int = 3):
    """PIL image of the review sheet for one line record of data/readings/pNNN.json."""
    lid = line["line"]
    f1, f2 = ImageFont.truetype(FONT, 20), ImageFont.truetype(FONT, 15)
    clean = cv2.imread(f"{ROOT}/data/lines/p{page:03d}/l{lid:02d}.png", 0)
    crop_p = f"{ROOT}/data/linecrops/p{page:03d}/l{lid:02d}.jpg"
    colour = Image.open(crop_p).convert("RGB") if os.path.exists(crop_p) else None
    W = max(1200, clean.shape[1] + 20)
    rows = []
    head = Image.new("RGB", (W, 30), "white")
    _text(ImageDraw.Draw(head), (6, 4), f"p{page:03d} l{lid:02d}   (colour crop, then the cleaned line with the positions of the machine reading)", f1)
    rows.append(head)
    if colour is not None:
        if colour.width > W:
            colour = colour.resize((W, int(colour.height * W / colour.width)))
        rows.append(colour)
    spans = line.get("spans") or []
    lim = Image.new("RGB", (W, clean.shape[0] + 34), "white")
    lim.paste(Image.fromarray(255 - clean).convert("RGB"), (6, 0))
    d = ImageDraw.Draw(lim)
    for k, (tok, x0, x1, _) in enumerate(spans, 1):
        col = (200, 0, 0) if k % 2 else (0, 0, 200)
        y = clean.shape[0] + 3 + 5 * (k % 2)
        d.line([(6 + x0, y), (6 + max(x1, x0 + 4), y)], fill=col, width=3)
        _text(d, (6 + x0, clean.shape[0] + 12), str(k), f2, fill=col)
    rows.append(lim)
    conf = line.get("confusion") or []
    ev = line.get("evidence_hyp") or line.get("evidence") or []
    for k, (tok, x0, x1, _) in enumerate(spans, 1):
        w, p, alts = conf[k - 1] if k - 1 < len(conf) else (tok, None, [])
        cands, have = [(w, p, "reading")], {w.strip(PUNCT)}
        for a, q in alts:                      # other readings of the n-best list (single words only)
            ac = a.strip(PUNCT)
            if a != "∅" and " " not in a and "¤" not in a and ac and ac not in have and len(cands) <= max_alts:
                cands.append((ac, q, "n-best")); have.add(ac)
        # words of the candidate vocabulary that fit this position best optically (no language model)
        e = ev[k - 1] if k - 1 < len(ev) and ev[k - 1].get("tok") == tok else None
        for a, q in (e or {}).get("alts", [])[:4]:
            if a not in have and q > 0.05 and len(cands) < max_cands:
                cands.append((a, q, "optical")); have.add(a)
        cands = cands[:max_cands]
        cells = []
        for word, q, src in cands:
            core = word.strip(PUNCT)
            ex = bank.exemplars(core, n_ex, not_page=page) if core and core != "¤" else []
            ims = [bank.image(r) for r in ex]
            wid = 170 + sum(max(min(i.shape[1], 220), 118) + 8 for i in ims)
            cell = Image.new("RGB", (max(wid, 250), 96 + 22), "white")
            dc = ImageDraw.Draw(cell)
            _text(dc, (4, 24), word[:15], f1)
            _text(dc, (4, 52), f"{src}" + (f"  {q:.2f}" if q is not None else ""), f2, fill=(90, 90, 90))
            note = "formula" if core == "¤" else ("no known outline" if core and not ex else ("" if core else "punctuation"))
            if note:
                _text(dc, (4, 74), note, f2, fill=(150, 80, 0))
            x = 170
            for r, im in zip(ex, ims):
                im = im[:, :220]
                cell.paste(Image.fromarray(255 - im).convert("RGB"), (x, 0))
                _text(dc, (x, 98), r["id"][10:], f2, fill=(90, 90, 90))
                x += max(im.shape[1], 118) + 8
            cells.append(cell)
        row = Image.new("RGB", (max(W, 50 + sum(c.width + 14 for c in cells)), 96 + 26), "white")
        dr = ImageDraw.Draw(row)
        _text(dr, (6, 34), f"{k}", f1, fill=(200, 0, 0) if k % 2 else (0, 0, 200))
        x = 44
        for c in cells:
            row.paste(c, (x, 0)); x += c.width + 14
            dr.line([(x - 8, 6), (x - 8, 110)], fill=(190, 190, 190), width=1)
        rows.append(row)
    Wm = max(r.width for r in rows)
    out = Image.new("RGB", (Wm, sum(r.height + 4 for r in rows)), "white")
    y = 0
    for r in rows:
        out.paste(r, (0, y)); y += r.height + 4
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--readings", default=f"{ROOT}/data/readings")
    ap.add_argument("--bank", default=f"{ROOT}/data/wordbank_all")
    ap.add_argument("--pages", required=True)
    ap.add_argument("--kind", default="U", help="U untranscribed lines, T transcribed lines, all")
    ap.add_argument("--out", default=f"{ROOT}/data/review")
    args = ap.parse_args()
    bank = Bank(args.bank)
    for page in [int(x) for x in args.pages.split(",")]:
        R = json.load(open(f"{args.readings}/p{page:03d}.json"))
        os.makedirs(f"{args.out}/p{page:03d}", exist_ok=True)
        n = 0
        for l in R["lines"]:
            if args.kind != "all" and l["spec"] != args.kind:
                continue
            if not l.get("spans"):
                continue
            sheet(page, l, bank).save(f"{args.out}/p{page:03d}/l{l['line']:02d}.png")
            n += 1
        print(f"p{page:03d}: {n} sheets in {args.out}/p{page:03d}/")


if __name__ == "__main__":
    main()
