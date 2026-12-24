"""Automatic line alignment: place the page-level transcription on the segmented lines.

For every line l and every contiguous token span (i, j) we compute the CTC
log-likelihood of the span's text given the line image under the current
recogniser, and find by dynamic programming the monotone assignment of spans
to lines that maximises the total score.  Lines may be left empty (page
numbers, rules, untranscribed material) and tokens may be skipped (ink not
segmented), both at a cost.

  python src/autoalign.py --model models/X/best.pt --eval            # accuracy against hand alignments
  python src/autoalign.py --model models/X/best.pt --pages all --write   # write annotations/align_auto/pNNN.txt

Output format = annotations/align format plus a per-line score comment.
"""
from __future__ import annotations

import argparse, json, os, sys

import cv2
import numpy as np
import torch
import torch.nn.functional as F

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from alignfmt import ROOT, blocks, block_of, line_text, load as load_align  # noqa: E402
from htr.charset import encode, normalize, set_units, vocab_size  # noqa: E402
from htr.model import build_model  # noqa: E402

MAX_SPAN = 34          # max tokens on one line


def default_device():
    """GPU if there is one (hide it with HIP_VISIBLE_DEVICES= CUDA_VISIBLE_DEVICES= to run on the CPU,
    e.g. while training jobs fill the GPU memory)."""
    return "cuda" if torch.cuda.is_available() else "cpu"


def scheme_of(path):
    """(units, signs) of a checkpoint: the target scheme its outputs are written in."""
    ck = torch.load(path, map_location="cpu")
    return ck.get("units"), ck.get("signs", False)       # signs: False, True (scheme r1) or a scheme name


def load_model(path, dev=None):
    dev = dev or default_device()
    ck = torch.load(path, map_location="cpu")
    a = ck["args"]
    set_units(ck.get("units"), signs=ck.get("signs", False))           # the target scheme belongs to the model
    m = build_model(vocab_size(), a).to(dev).eval()
    m.load_state_dict(ck["model"])
    return m


PAD = 320      # blank columns appended to every line at inference (see line_logprobs)


@torch.no_grad()
def line_logprobs(model, img_paths, dev=None, bs=1, pad=None):
    """CTC log-probabilities (T, V) for each line image.

    One line per forward pass by default: the encoder's GroupNorm layers compute
    their statistics over the padded width, so the output of a line depends
    slightly on what it is batched with (measured on dev: 23 of 61 greedy
    readings changed between bs=1 and bs=16).  bs=1 makes every reading a
    function of the line image alone.

    In training every line carries blank padding up to the width of its batch; read alone it
    carried at most 15 px, a condition the model never met.  With `pad` blank columns appended
    the raw dev CER of five models fell by 0.6-1.4 points (code audit, 24 Dec 2026:
    data/agents/audit, pad.log); 320 px is the value tried there, set pad=0 for the old behaviour.

    Models trained with --norm masked ignore padding: none is added and bs may be raised freely."""
    if pad is None:
        pad = 0 if getattr(model, "masked", False) else PAD
    dev = dev or next(model.parameters()).device
    out = [None] * len(img_paths)
    order = sorted(range(len(img_paths)), key=lambda k: cv2.imread(img_paths[k], 0).shape[1])
    for s in range(0, len(order), bs):
        idx = order[s:s + bs]
        ims = [cv2.imread(img_paths[k], 0) for k in idx]
        W = (max(im.shape[1] for im in ims) + 15) // 16 * 16 + pad
        X = torch.zeros(len(ims), 1, 96, W)
        for k, im in enumerate(ims):
            X[k, 0, :, : im.shape[1]] = torch.from_numpy(im.astype(np.float32) / 255.0)
        xl = torch.tensor([im.shape[1] for im in ims])
        with torch.autocast("cuda", dtype=torch.bfloat16):
            lg = model(X.to(dev), xl)
        lp = F.log_softmax(lg.float(), -1)
        T = model.out_len(xl)
        for k, i in enumerate(idx):
            out[i] = lp[k, : int(T[k])].contiguous()
    return out


def span_targets(block, n_tok):
    """Encoded text of every token (so that span text = concatenation with spacing rules applied)."""
    cache = {}

    def text(i, j):
        if (i, j) not in cache:
            cache[(i, j)] = encode(normalize(line_text(block, list(range(i, j)))))
        return cache[(i, j)]
    return text


@torch.no_grad()
def span_scores(lp, text, n_tok, lo_hi, dev="cuda", chunk=2048):
    """CTC log-likelihood of spans (i,j), i in [lo,hi), for one line. Returns dict (i,j)->score."""
    T = lp.shape[0]
    cand, tg = [], []
    lo, hi = lo_hi
    for i in range(lo, hi):
        for j in range(i + 1, min(n_tok, i + MAX_SPAN) + 1):
            t = text(i, j)
            if len(t) == 0:
                continue
            # CTC feasibility (repeats need an extra frame)
            need = len(t) + sum(1 for a, b in zip(t, t[1:]) if a == b)
            if need > T:
                break
            cand.append((i, j)); tg.append(t)
    res = {}
    for s in range(0, len(cand), chunk):
        c = cand[s:s + chunk]; t = tg[s:s + chunk]
        B = len(c)
        yl = torch.tensor([len(x) for x in t])
        Y = torch.zeros(B, int(yl.max()), dtype=torch.long)
        for k, x in enumerate(t):
            Y[k, : len(x)] = torch.tensor(x)
        l = F.ctc_loss(lp[:, None, :].expand(T, B, lp.shape[1]), Y.to(dev), torch.full((B,), T), yl.to(dev),
                       blank=0, reduction="none", zero_infinity=False)
        for k, v in zip(c, (-l).tolist()):
            res[k] = v
    return res


def align_block(model, pages, P, dev="cuda"):
    """P: dict of tunable parameters. Returns list of (page, line_id, i, j or None, score)."""
    block = block_of(pages[0])
    toks = block["tokens"]
    n = len(toks)
    lines = []
    for pg in pages:
        L = json.load(open(f"{ROOT}/data/lines/p{pg:03d}.json"))
        for l in L["lines"]:
            lines.append((pg, l["line"], l["w"], l["ink"]))
    imgs = [f"{ROOT}/data/lines/p{pg:03d}/l{lid:02d}.png" for pg, lid, _, _ in lines]
    lps = line_logprobs(model, imgs, dev)
    text = span_targets(block, n)
    nl = len(lines)
    # expected token position of each line from cumulative ink (prior + band for pruning)
    ink = np.array([max(l[3], 1) for l in lines], float)
    cum = np.concatenate([[0], np.cumsum(ink)]) / ink.sum()
    band = P["band"]
    NEG = -1e18
    best = np.full((nl + 1, n + 1), NEG)
    back = np.zeros((nl + 1, n + 1, 2), dtype=np.int32)      # (prev_i, kind) kind 0=span,1=null line,2=token skip
    best[0, 0] = 0.0
    # tokens that carry no ink (gaps, notes, editorial) are free to skip
    free = np.array([t["k"] in ("gap", "note") or bool(t.get("ed")) for t in toks])
    skip_cost = np.array([0.0 if free[k] else P["skip_tok"] * max(1, len(normalize(toks[k]["t"])) if toks[k]["k"] != "m" else 1) for k in range(n)])
    for l in range(nl):
        # token skips within row l (before line l is consumed)
        for i in range(n):
            v = best[l, i] - skip_cost[i]
            if v > best[l, i + 1]:
                best[l, i + 1] = v; back[l, i + 1] = (i, 2)
        lo = max(0, int(cum[l] * n - band * n)); hi = min(n, int(cum[l] * n + band * n) + 1)
        T = lps[l].shape[0]
        sc = span_scores(lps[l], text, n, (lo, hi), dev)
        # free decoding score of the line (best path) for normalisation
        free_sc = float(lps[l].max(-1).values.sum())
        null = -(P["null_const"] + P["null_frame"] * T)
        row = best[l]
        nxt = best[l + 1]
        for i in range(n + 1):
            if row[i] <= NEG / 2:
                continue
            v = row[i] + null
            if v > nxt[i]:
                nxt[i] = v; back[l + 1, i] = (i, 1)
        for (i, j), s in sc.items():
            if row[i] <= NEG / 2:
                continue
            v = row[i] + (s - free_sc) * P["am"]
            if v > nxt[j]:
                nxt[j] = v; back[l + 1, j] = (i, 0)
    # trailing token skips
    for i in range(n):
        v = best[nl, i] - skip_cost[i]
        if v > best[nl, i + 1]:
            best[nl, i + 1] = v; back[nl, i + 1] = (i, 2)
    # backtrack
    out = []
    l, j = nl, n
    while l > 0 or j > 0:
        i, kind = back[l, j]
        if kind == 2:
            j = i
        elif kind == 1:
            out.append((lines[l - 1][0], lines[l - 1][1], None, None, 0.0)); l -= 1
        else:
            T = lps[l - 1].shape[0]
            out.append((lines[l - 1][0], lines[l - 1][1], int(i), int(j), float(best[l, j] - best[l - 1, i]) / max(1, len(text(int(i), int(j))))))
            l -= 1; j = i
    return out[::-1], float(best[nl, n])


DEFAULT_P = dict(am=1.0, null_const=8.0, null_frame=0.25, skip_tok=6.0, band=0.30)


def evaluate(model, pages, P):
    """Token->line accuracy against hand alignments (single-page blocks only)."""
    tot = ok = 0
    lines_ok = lines_tot = 0
    per = {}
    for pg in pages:
        b = block_of(pg)
        if len(b["pages"]) != 1:
            continue
        hand = load_align(pg)
        if hand is None:
            continue
        res, _ = align_block(model, [pg], P)
        pred = {}
        for _, lid, i, j, _s in res:
            if i is not None:
                for k in range(i, j):
                    pred[k] = lid
        gold = {}
        for lid, a in hand.items():
            if isinstance(a["spec"], list):
                for k in a["spec"]:
                    gold[k] = lid
        ks = [k for k in gold if b["tokens"][k]["k"] in ("w", "m")]
        c = sum(1 for k in ks if pred.get(k) == gold[k])
        tot += len(ks); ok += c
        per[pg] = c / max(1, len(ks))
        for lid, a in hand.items():
            if isinstance(a["spec"], list) and not a["approx"]:
                lines_tot += 1
                g = set(k for k in a["spec"] if b["tokens"][k]["k"] in ("w", "m"))
                p = set(k for k, v in pred.items() if v == lid and b["tokens"][k]["k"] in ("w", "m"))
                lines_ok += (g == p)
    return ok / max(1, tot), lines_ok / max(1, lines_tot), per


def write_alignment(pages, res, total, out_dir, model_name):
    os.makedirs(out_dir, exist_ok=True)
    by_page = {}
    for pg, lid, i, j, s in res:
        by_page.setdefault(pg, []).append((lid, i, j, s))
    for pg, rows in by_page.items():
        with open(f"{out_dir}/p{pg:03d}.txt", "w", encoding="utf-8") as f:
            f.write(f"# page {pg} -- automatic alignment (src/autoalign.py, model {model_name})\n")
            for lid, i, j, s in sorted(rows):
                if i is None:
                    f.write(f"{lid} U   # auto: no tokens assigned\n")
                else:
                    f.write(f"{lid} {i}-{j - 1}   # score/char {s:.2f}\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--eval", action="store_true")
    ap.add_argument("--eval-pages", default=None)
    ap.add_argument("--pages", default=None)
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--out", default=f"{ROOT}/annotations/align_auto")
    for k, v in DEFAULT_P.items():
        ap.add_argument(f"--{k}", type=float, default=v)
    args = ap.parse_args()
    P = {k: getattr(args, k) for k in DEFAULT_P}
    model = load_model(args.model)
    if args.eval:
        from htr.data import DEV_PAGES, TEST_PAGES
        pages = [int(x) for x in args.eval_pages.split(",")] if args.eval_pages else DEV_PAGES + TEST_PAGES
        acc, lacc, per = evaluate(model, pages, P)
        print(json.dumps(dict(P=P, token_acc=round(acc, 4), line_exact=round(lacc, 4), per_page={k: round(v, 3) for k, v in per.items()})))
    if args.pages:
        done = set()
        todo = [b["pages"] for b in blocks()] if args.pages == "all" else [block_of(int(x))["pages"] for x in args.pages.split(",")]
        for pages in todo:
            if tuple(pages) in done:
                continue
            done.add(tuple(pages))
            if not any(t["k"] in ("w", "m") for t in block_of(pages[0])["tokens"]):
                continue
            res, total = align_block(model, pages, P)
            n_null = sum(1 for r in res if r[2] is None)
            print(f"pages {pages}: lines {len(res)} null {n_null} total {total:.1f}", flush=True)
            if args.write:
                write_alignment(pages, res, total, args.out, os.path.basename(os.path.dirname(args.model)))


if __name__ == "__main__":
    main()
