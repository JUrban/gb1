#!/usr/bin/env python
"""Put the transcription of the 1927 lecture on the rows that pipeline.py found in its photographs.

    scripts/align1927.py --model models/X/last.pt [--blocks 1,2,3] [--out data/ms1927/align]

The transcription is given by manuscript page (scripts/ref1927.py), the photographs by rows without text.  For every
block the rows of the pages it stands on are taken in order and the block's tokens are distributed over them by the
dynamic programme of src/autoalign.py (CTC score of every token span on every row under the recogniser; rows may stay
empty, tokens may be skipped, both at a cost).  The pages of a block: those numbered N up to the page before the
next block, at most `--span` pages (default 2), plus the page before when --back is given for that block.

Output: OUT/bNNN.json (rows with their token span, text and score per symbol) and OUT/rows.jsonl (one training item
per row that received text: img, text, w, block, page, line, score).  NOT to be used for anything that is still to be
tested on the 1927 photographs."""
import argparse, json, os, re, sys

import numpy as np
import torch

ROOT = "/project"
sys.path[:0] = [f"{ROOT}/src", f"{ROOT}/scripts"]
from alignfmt import line_text                                                   # noqa: E402
from autoalign import DEFAULT_P, line_logprobs, load_model, span_scores, span_targets  # noqa: E402
from htr.charset import normalize                                                # noqa: E402
from texparse import tokenize_block                                              # noqa: E402
import ref1927                                                                   # noqa: E402


def blocks():
    """[(page number, {"tokens": [...]})] in the order of the transcription."""
    src = open(f"{ROOT}/PB-MathLog27-30.tex", encoding="utf-8").read().split("\n")
    a = next(i for i, l in enumerate(src) if l.strip().startswith(r"\section*{Mathematische Logik 1927?}"))
    b = next(i for i, l in enumerate(src) if l.strip().startswith(r"\section*{Mathematische Logik 1929/30}"))
    body = "\n".join(src[a + 1:b])
    out, pos, page = [], 0, 1
    for m in ref1927.MARK.finditer(body):
        out.append((page, body[pos:m.start()])); page, pos = int(m.group(1)), m.end()
    out.append((page, body[pos:]))
    res = []
    for page, chunk in out:
        toks = [t for p in re.split(r"\\[nN]par\b", chunk) for t in tokenize_block(p)]
        res.append((page, dict(tokens=toks)))
    return res


def align_tokens(block, rows, lps, P, dev):
    """rows: [(name, line, w)]; lps: their log-probabilities.  Returns ([(name, line, i, j or None, score per symbol)], total)."""
    toks = block["tokens"]; n = len(toks); nl = len(rows)
    text = span_targets(block, n)
    ink = np.array([max(r[2], 1) for r in rows], float)
    cum = np.concatenate([[0], np.cumsum(ink)]) / ink.sum()
    band, NEG = P["band"], -1e18
    best = np.full((nl + 1, n + 1), NEG); back = np.zeros((nl + 1, n + 1, 2), dtype=np.int32)
    best[0, 0] = 0.0
    free = np.array([t["k"] in ("gap", "note") or bool(t.get("ed")) for t in toks])
    skip = np.array([0.0 if free[k] else P["skip_tok"] * max(1, len(normalize(toks[k]["t"])) if toks[k]["k"] != "m" else 1) for k in range(n)])
    for l in range(nl):
        for i in range(n):
            v = best[l, i] - skip[i]
            if v > best[l, i + 1]:
                best[l, i + 1] = v; back[l, i + 1] = (i, 2)
        lo = max(0, int(cum[l] * n - band * n)); hi = min(n, int(cum[l] * n + band * n) + 1)
        T = lps[l].shape[0]
        sc = span_scores(lps[l], text, n, (lo, hi), dev)
        free_sc = float(lps[l].max(-1).values.sum())
        null = -(P["null_const"] + P["null_frame"] * T)
        row, nxt = best[l], best[l + 1]
        for i in range(n + 1):
            if row[i] > NEG / 2 and row[i] + null > nxt[i]:
                nxt[i] = row[i] + null; back[l + 1, i] = (i, 1)
        for (i, j), s in sc.items():
            if row[i] > NEG / 2:
                v = row[i] + (s - free_sc) * P["am"]
                if v > nxt[j]:
                    nxt[j] = v; back[l + 1, j] = (i, 0)
    for i in range(n):
        v = best[nl, i] - skip[i]
        if v > best[nl, i + 1]:
            best[nl, i + 1] = v; back[nl, i + 1] = (i, 2)
    out, l, j = [], nl, n
    while l > 0 or j > 0:
        i, kind = back[l, j]
        if kind == 2:
            j = i
        elif kind == 1:
            out.append((rows[l - 1][0], rows[l - 1][1], None, None, 0.0)); l -= 1
        else:
            out.append((rows[l - 1][0], rows[l - 1][1], int(i), int(j), float(best[l, j] - best[l - 1, i]) / max(1, len(text(int(i), int(j)))))); l -= 1; j = i
    return out[::-1], float(best[nl, n])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True); ap.add_argument("--blocks"); ap.add_argument("--out", default=f"{ROOT}/data/ms1927/align")
    ap.add_argument("--span", type=int, default=2, help="at most this many pages per block")
    ap.add_argument("--back", default="", help="blocks whose text begins on the page before their number, e.g. 12")
    ap.add_argument("--band", type=float, default=None)
    a = ap.parse_args()
    M = json.load(open(f"{ROOT}/annotations/ms1927/mapping.json"))
    page_of = dict(M["pages"], **M.get("recovered", {}))
    where = {}                                                       # page number -> (run folder, page name)
    for n, p in M["pages"].items():
        if p is not None:
            where[p] = (f"{ROOT}/data/ms1927/P", n)
    for n, p in M.get("recovered", {}).items():
        where[p] = (f"{ROOT}/data/ms1927/P_sup", n)
    B = blocks(); nums = [p for p, _ in B]
    want = {int(x) for x in a.blocks.split(",")} if a.blocks else set(nums)
    back = {int(x) for x in a.back.split(",") if x}
    dev = "cuda" if torch.cuda.is_available() else "cpu"
    model = load_model(a.model, dev)
    os.makedirs(a.out, exist_ok=True)
    for k, (page, block) in enumerate(B):
        if page not in want or not any(t["k"] not in ("gap", "note") and not t.get("ed") for t in block["tokens"]):
            continue
        nxt = nums[k + 1] if k + 1 < len(nums) else page + a.span
        pages = [p for p in range(page - (1 if page in back else 0), min(nxt, page + a.span)) if p in where]
        if page not in pages:
            print(f"block {page}: its page was not photographed or found"); continue
        rows, imgs = [], []
        for p in pages:
            d, name = where[p]
            for l in json.load(open(f"{d}/lines/{name}.json"))["lines"]:
                rows.append((name, l["line"], l["w"])); imgs.append(f"{d}/lines/{name}/l{l['line']:02d}.png")
        lps = line_logprobs(model, imgs, dev)
        P = dict(DEFAULT_P)
        if a.band is not None:
            P["band"] = a.band
        res, total = align_tokens(block, rows, lps, P, dev)
        n = len(block["tokens"]); used = sum(j - i for _, _, i, j, _ in res if i is not None)
        real = sum(1 for t in block["tokens"] if t["k"] not in ("gap", "note") and not t.get("ed"))
        out = []
        for (name, line, i, j, s), img, (_, _, w) in zip(res, imgs, rows):
            out.append(dict(page=name, ms_page=page_of[name], line=line, img=img, w=w, i=i, j=j, score=round(s, 3),
                            text=normalize(line_text(block, list(range(i, j)))) if i is not None else ""))
        json.dump(dict(block=page, pages=pages, tokens=n, tokens_placed=used, rows=out), open(f"{a.out}/b{page:03d}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        got = [r for r in out if r["text"]]
        print(f"block {page:3d}: pages {pages}, {len(rows)} rows, {len(got)} with text; tokens {n} ({real} written), placed {used}; "
              f"score per symbol median {np.median([r['score'] for r in got]) if got else 0:.2f}", flush=True)
    items = []
    for f in sorted(os.listdir(a.out)):
        if re.fullmatch(r"b\d+\.json", f):
            j = json.load(open(f"{a.out}/{f}", encoding="utf-8"))
            items += [dict(img=r["img"], text=r["text"], w=r["w"], block=j["block"], page=r["page"], line=r["line"], score=r["score"]) for r in j["rows"] if r["text"]]
    with open(f"{a.out}/rows.jsonl", "w", encoding="utf-8") as f:
        for it in items:
            f.write(json.dumps(it, ensure_ascii=False) + "\n")
    print(len(items), "rows with text ->", f"{a.out}/rows.jsonl")


if __name__ == "__main__":
    main()
