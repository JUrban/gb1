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
    def __init__(self, path: str, drop_worst: float = 0.3, pool: int = 12):
        # pool: how many of the best-aligned crops of a word compete for being shown as its known outline.
        # 12 was used for the review sheets of round 2 and of the untranscribed lines; it can pick a minority
        # form of a frequent word (für: the 12 best-aligned crops are mostly the form joined to a following
        # word, the usual form is a bare stroke).  The second look at rejected words uses 40.
        self.pool = pool
        recs = [json.loads(l) for l in open(f"{path}/index.jsonl", encoding="utf-8")]
        thr = float(np.quantile([r["logp_char"] for r in recs], drop_worst)) if recs else 0.0
        self.path, self.by, self._ex = path, {}, {}
        for r in recs:
            if r["logp_char"] < thr or r.get("approx"):
                continue
            core = r["tok"].strip(PUNCT)
            if core:
                self.by.setdefault(core, []).append(r)
        for v in self.by.values():
            v.sort(key=lambda r: -r["logp_char"])

    def _consistent(self, recs):
        """Order crops of one word by how well their shape agrees with the other crops of that word.
        The alignment score alone lets through a few wrong cuts (a neighbouring outline, a longhand letter);
        those differ from the rest, the right ones resemble each other."""
        ims = [self.image(r) for r in recs]
        keep = [k for k, im in enumerate(ims) if im is not None and im.shape[1] >= 3]
        if len(keep) < 4:
            return recs
        wmed = float(np.median([ims[k].shape[1] for k in keep]))
        ok = [k for k in keep if 0.6 * wmed <= ims[k].shape[1] <= 1.6 * wmed]
        if len(ok) < 3:
            ok = keep
        W = int(max(ims[k].shape[1] for k in ok))
        feats = []
        for k in ok:
            im = ims[k] if ims[k].mean() < 128 else 255 - ims[k]      # ink bright, background 0
            canvas = np.zeros((im.shape[0], W), np.float32)
            canvas[:, : im.shape[1]] = im
            f = cv2.GaussianBlur(cv2.resize(canvas, (48, 24), interpolation=cv2.INTER_AREA), (0, 0), 1.5).ravel()
            f = f - f.mean()
            feats.append(f / (np.linalg.norm(f) + 1e-6))
        S = np.array(feats) @ np.array(feats).T
        score = (S.sum(1) - 1) / (len(ok) - 1)
        order = sorted(range(len(ok)), key=lambda i: -score[i])
        chosen = [recs[ok[i]] for i in order]
        return chosen + [r for r in recs if r not in chosen]

    def exemplars(self, word: str, n: int = 4, not_page: int | None = None):
        """Crops of the word that are well aligned and agree with each other in shape, from different pages where possible."""
        key = (word.strip(PUNCT), n, not_page)
        if key not in self._ex:
            self._ex[key] = self._exemplars(word, n, not_page)
        return self._ex[key]

    def _exemplars(self, word, n, not_page):
        out, seen = [], set()
        cand = [r for r in self.by.get(word.strip(PUNCT), []) if r["page"] != not_page]
        if len(cand) > n:
            cand = self._consistent(cand[:self.pool]) + cand[self.pool:]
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


def extents(spans, width):
    """Stretch of the line that each token covers, for display: from the middle of the gap to the
    previous token to the middle of the gap to the next one (the recogniser's own spans are the
    frames where it emits the token, which for a formula is a single frame)."""
    out = []
    for k, (_, x0, x1, _) in enumerate(spans):
        a = 0 if k == 0 else (spans[k - 1][2] + x0) // 2
        b = width if k == len(spans) - 1 else (x1 + spans[k + 1][1]) // 2
        out.append((max(0, min(a, x0)), min(width, max(b, x1))))
    return out


def _crop(im, scale):
    """uint8 ink-bright crop -> RGB image, black on white, enlarged, with a faint line at mid-height
    (all crops are cut from height-normalised lines, so the line shows the height of an outline)."""
    out = Image.fromarray(255 - im).convert("RGB")
    if scale != 1:
        out = out.resize((max(1, int(out.width * scale)), int(out.height * scale)), Image.LANCZOS)
    ImageDraw.Draw(out).line([(0, out.height // 2), (out.width, out.height // 2)], fill=(215, 225, 240), width=1)
    return out


def sheet(page: int, line: dict, bank: Bank, max_alts: int = 1, max_cands: int = 3, n_ex: int = 3, scale: float = 1.5,
          skip_trivial: bool = False, per_sheet: int = 7, only=None):
    """Review sheets (list of PIL images; several for a long line) for one line record of data/readings/pNNN.json,
    or None when `skip_trivial` leaves no position to compare."""
    lid = line["line"]
    f1, f2 = ImageFont.truetype(FONT, 20), ImageFont.truetype(FONT, 15)
    clean = cv2.imread(f"{ROOT}/data/lines/p{page:03d}/l{lid:02d}.png", 0)
    crop_p = f"{ROOT}/data/linecrops/p{page:03d}/l{lid:02d}.jpg"
    colour = Image.open(crop_p).convert("RGB") if os.path.exists(crop_p) else None
    H = clean.shape[0]
    W = max(1200, clean.shape[1] + 20)
    rows = []
    head = Image.new("RGB", (W, 30), "white")
    _text(ImageDraw.Draw(head), (6, 4), f"p{page:03d} l{lid:02d}   colour crop; cleaned line with the stretch of each token; then one row per token", f1)
    rows.append(head)
    if colour is not None:
        if colour.width > W:
            colour = colour.resize((W, int(colour.height * W / colour.width)))
        rows.append(colour)
    spans = line.get("spans") or []
    ext = extents(spans, clean.shape[1])
    lim = Image.new("RGB", (W, H + 34), "white")
    lim.paste(Image.fromarray(255 - clean).convert("RGB"), (6, 0))
    d = ImageDraw.Draw(lim)
    for k, ((tok, x0, x1, _), (a, b)) in enumerate(zip(spans, ext), 1):
        col = (200, 0, 0) if k % 2 else (0, 0, 200)
        y = H + 3 + 5 * (k % 2)
        d.line([(6 + a + 2, y), (6 + max(b - 2, a + 6), y)], fill=col, width=3)
        _text(d, (6 + a + 2, H + 12), str(k), f2, fill=col)
    rows.append(lim)
    conf = line.get("confusion") or []
    ev = line.get("evidence_hyp") or line.get("evidence") or []
    EH = int(H * scale)
    n_rows = 0
    shown = []                                  # (position, token) of the rows on the sheet
    for k, ((tok, x0, x1, _), (a, b)) in enumerate(zip(spans, ext), 1):
        w, p, alts = conf[k - 1] if k - 1 < len(conf) else (tok, None, [])
        cands, have = [(w, p, "reading")], {w.strip(PUNCT)}
        for al, q in alts:                     # other readings of the n-best list (single words only)
            ac = al.strip(PUNCT)
            if al != "∅" and " " not in al and "¤" not in al and ac and ac not in have and len(cands) <= max_alts:
                cands.append((ac, q, "n-best")); have.add(ac)
        # words of the candidate vocabulary that fit this position best optically (no language model)
        e = ev[k - 1] if k - 1 < len(ev) and ev[k - 1].get("tok") == tok else None
        for al, q in (e or {}).get("alts", [])[:4]:
            if al not in have and q > 0.05 and len(cands) < max_cands:
                cands.append((al, q, "optical")); have.add(al)
        cands = cands[:max_cands]
        if only is not None and k not in only:    # a second look at chosen positions only
            continue
        if skip_trivial:
            # nothing to compare: formula placeholder, punctuation, or a reading without a known outline
            if tok == "¤" or not tok.strip(PUNCT) or not bank.exemplars(w.strip(PUNCT), 1, not_page=page):
                continue
            n_rows += 1
        shown.append((k, tok))
        # the ink of this position, enlarged like the known outlines
        ia, ib = max(0, a - 6), min(clean.shape[1], b + 6)
        ink = _crop(clean[:, ia:ib][:, :300], scale)
        cells = []
        for word, q, src in cands:
            core = word.strip(PUNCT)
            ex = bank.exemplars(core, n_ex if src == "reading" else 2, not_page=page) if core and core != "¤" else []
            ims = [_crop(bank.image(r)[:, :200], scale) for r in ex]
            wid = 190 + sum(max(i.width, 120) + 8 for i in ims)
            cell = Image.new("RGB", (max(wid, 260), EH + 22), "white")
            dc = ImageDraw.Draw(cell)
            _text(dc, (4, 30), word[:16], f1)
            if len(word) > 16:
                _text(dc, (4, 54), word[16:32], f1)
            _text(dc, (4, 82), f"{src}" + (f"  {q:.2f}" if q is not None else ""), f2, fill=(90, 90, 90))
            note = "formula" if core == "¤" else ("no known outline" if core and not ex else ("" if core else "punctuation"))
            if note:
                _text(dc, (4, 104), note, f2, fill=(150, 80, 0))
            x = 190
            for r, im in zip(ex, ims):
                cell.paste(im, (x, 0))
                _text(dc, (x, EH + 2), r["id"][10:], f2, fill=(90, 90, 90))
                x += max(im.width, 120) + 8
            cells.append(cell)
        row = Image.new("RGB", (max(W, 60 + ink.width + 30 + sum(c.width + 14 for c in cells)), EH + 30), "white")
        dr = ImageDraw.Draw(row)
        col = (200, 0, 0) if k % 2 else (0, 0, 200)
        _text(dr, (6, EH // 2 - 12), f"{k}", f1, fill=col)
        row.paste(ink, (44, 0))
        dr.rectangle([43, 0, 44 + ink.width, EH], outline=col, width=1)
        _text(dr, (44, EH + 4), "ink at this position", f2, fill=col)
        x = 44 + ink.width + 24
        for c in cells:
            row.paste(c, (x, 0)); x += c.width + 14
            dr.line([(x - 8, 6), (x - 8, EH + 14)], fill=(190, 190, 190), width=1)
        dr.line([(0, EH + 28), (row.width, EH + 28)], fill=(225, 225, 225), width=1)
        rows.append(row)
    if skip_trivial and n_rows == 0:
        return None
    n_head = 3 if colour is not None else 2
    head_rows, tok_rows = rows[:n_head], rows[n_head:]
    if not tok_rows:
        tok_rows = [Image.new("RGB", (W, 4), "white")]
    outs = []
    for c in range(0, len(tok_rows), per_sheet):          # long lines: several sheets, each with the line on top
        part = head_rows + tok_rows[c:c + per_sheet]
        Wm = max(r.width for r in part)
        out = Image.new("RGB", (Wm, sum(r.height + 4 for r in part)), "white")
        y = 0
        for r in part:
            out.paste(r, (0, y)); y += r.height + 4
        outs.append(out)
    line["_review_rows"] = shown
    return outs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--readings", default=f"{ROOT}/data/readings")
    ap.add_argument("--bank", default=f"{ROOT}/data/wordbank_all")
    ap.add_argument("--pages", required=True)
    ap.add_argument("--kind", default="U", help="U untranscribed lines, T transcribed lines, all")
    ap.add_argument("--out", default=f"{ROOT}/data/review")
    ap.add_argument("--only-comparable", action="store_true",
                    help="rows only for word positions where a candidate has a known outline; lines without such a position get no sheet")
    ap.add_argument("--rows", help="TSV with columns page, line, pos: sheets for these positions only (a second look)")
    ap.add_argument("--n-ex", type=int, default=3, help="known outlines shown for the reading")
    ap.add_argument("--pool", type=int, default=12, help="best-aligned crops of a word among which the known outlines are chosen")
    args = ap.parse_args()
    bank = Bank(args.bank, pool=args.pool)
    pages = range(1, 126) if args.pages == "all" else [int(x) for x in args.pages.split(",")]
    only = None
    if args.rows:
        import csv
        only = {}
        for r in csv.DictReader(open(args.rows, encoding="utf-8"), delimiter="\t"):
            only.setdefault((int(r["page"]), int(r["line"])), set()).add(int(r["pos"]))
        args.kind = "all"
    total = rows_total = 0
    for page in pages:
        f = f"{args.readings}/p{page:03d}.json"
        if not os.path.exists(f):
            continue
        R = json.load(open(f))
        kinds = None
        if args.kind == "U":                       # the edition's notion of an untranscribed shorthand line
            from edition.build import image_formulas, line_kinds, page_data
            man = {m["page"]: m for m in json.load(open(f"{ROOT}/annotations/pages_manifest.json"))}
            kinds = line_kinds(page_data(page, man), image_formulas(page))
        n = 0
        template = []
        for l in R["lines"]:
            k = kinds.get(l["line"]) if kinds is not None else l["spec"]
            if args.kind != "all" and k != args.kind:
                continue
            if not l.get("spans") or (only is not None and (page, l["line"]) not in only):
                continue
            ims = sheet(page, l, bank, skip_trivial=args.only_comparable, n_ex=args.n_ex,
                        only=None if only is None else only[(page, l["line"])])
            if ims is None:
                continue
            os.makedirs(f"{args.out}/p{page:03d}", exist_ok=True)
            for j, im in enumerate(ims):
                im.save(f"{args.out}/p{page:03d}/l{l['line']:02d}" + ("" if len(ims) == 1 else "_" + "abcdefgh"[j]) + ".png")
            n += len(ims)
            template += [(page, l["line"], k, tok.strip(PUNCT).lower()) for k, tok in l.pop("_review_rows", [])]
        total += n
        if n:
            # the reviewer fills the columns verdict, better, note of this table
            with open(f"{args.out}/p{page:03d}/template.tsv", "w", encoding="utf-8") as f:
                f.write("page\tline\tpos\treading\tverdict\tbetter\tnote\n")
                for r in template:
                    f.write("\t".join(map(str, r)) + "\t\t\t\n")
            rows_total += len(template)
            print(f"p{page:03d}: {n} sheets, {len(template)} positions in {args.out}/p{page:03d}/")
    print("sheets:", total, " positions to review:", rows_total)


if __name__ == "__main__":
    main()
