"""Which text line of the edition belongs to which line image of a Faulhaber scan.

    python src/fh_align.py --model models/final/best.pt --tag r0 [--scans 10003/00007,...]

Per scan: the text lines of all entries on it, in order (entries not downloaded yet leave holes),
against the line images found by the segmenter (which merges and splits lines now and then).  The
recogniser scores every pair: cost = (best-path log-probability - CTC log-probability of the text)
per character of text, i.e. how much worse the text explains the image than the recogniser's own
free reading.  A monotone alignment (Needleman-Wunsch; an unmatched line costs `--skip`) picks
the pairs; the share of all alignments that contain a pair (forward-backward, --temp) says how
sure it is given its neighbours.  A pair whose image is much wider or narrower than its text needs pays extra (--width).
Written per pair: the cost and the margin to the next-best text line for that image
and to the next-best image for that text line.  Output: data/fh/align_TAG.jsonl.
"""
import argparse, glob, json, os, sys, time

import numpy as np
import torch
import torch.nn.functional as F

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ROOT = "/project"


PX_SHORT, PX_LONG = 8.4, 17.9      # width in the line image per character of shorthand / longhand (fit on 231 sure pairs; sd of log ratio 0.25)


def texts_by_scan():
    by = {}
    for e in json.load(open(f"{ROOT}/data/fh/entries.json", encoding="utf-8")):
        for s, p in zip(e["scans"], e["pages"]):
            by.setdefault(s[len("scans/"):-4], []).append((e["id"], p))
    return {k: [dict(l, entry=eid, k=i) for eid, p in sorted(v) for i, l in enumerate(p)] for k, v in by.items()}


def pair_costs(lps, enc):
    """cost[i, j] = (free path - CTC(text j | image i)) / len(text j); inf where the text cannot fit."""
    N, M = len(lps), len(enc)
    C = np.full((N, M), np.inf, np.float32)
    free = [float(lp.max(-1).values.sum()) for lp in lps]
    for i, lp in enumerate(lps):
        T = lp.shape[0]
        js = [j for j in range(M) if 0 < len(enc[j]) <= T]
        if not js:
            continue
        L = max(len(enc[j]) for j in js)
        tg = torch.zeros(len(js), L, dtype=torch.long)
        for a, j in enumerate(js):
            tg[a, : len(enc[j])] = torch.tensor(enc[j])
        nll = F.ctc_loss(lp[:, None, :].expand(T, len(js), lp.shape[1]), tg, torch.full((len(js),), T, dtype=torch.long),
                         torch.tensor([len(enc[j]) for j in js]), blank=0, reduction="none", zero_infinity=False)
        for a, j in enumerate(js):
            v = float(nll[a])
            if np.isfinite(v):
                C[i, j] = (free[i] + v) / len(enc[j])
    return C


def nw(C, skip):
    N, M = C.shape
    D = np.zeros((N + 1, M + 1), np.float32)
    D[1:, 0] = skip * np.arange(1, N + 1); D[0, 1:] = skip * np.arange(1, M + 1)
    B = np.zeros((N + 1, M + 1), np.int8)
    B[1:, 0] = 1; B[0, 1:] = 2
    for i in range(1, N + 1):
        for j in range(1, M + 1):
            c = (D[i - 1, j - 1] + C[i - 1, j - 1], D[i - 1, j] + skip, D[i, j - 1] + skip)
            k = int(np.argmin(c)); D[i, j] = c[k]; B[i, j] = k
    pairs = []
    i, j = N, M
    while i > 0 or j > 0:
        b = B[i, j]
        if b == 0:
            pairs.append((i - 1, j - 1)); i -= 1; j -= 1
        elif b == 1:
            i -= 1
        else:
            j -= 1
    return pairs[::-1]


def posteriors(C, skip, T):
    """P[i, j] = share of all monotone alignments (weighted exp(-cost / T)) that pair image i with text j.
    A pair inside a run of well-fitting neighbours is sure even when its own cost is middling."""
    N, M = C.shape
    c = np.where(np.isfinite(C), C, 1e3) / T
    sk = skip / T
    F_ = np.full((N + 1, M + 1), -np.inf); B_ = np.full((N + 2, M + 2), -np.inf)
    F_[0, 0] = 0.0
    for i in range(N + 1):
        for j in range(M + 1):
            if i == 0 and j == 0:
                continue
            v = []
            if i and j:
                v.append(F_[i - 1, j - 1] - c[i - 1, j - 1])
            if i:
                v.append(F_[i - 1, j] - sk)
            if j:
                v.append(F_[i, j - 1] - sk)
            F_[i, j] = np.logaddexp.reduce(v)
    B_[N, M] = 0.0
    for i in range(N, -1, -1):
        for j in range(M, -1, -1):
            if i == N and j == M:
                continue
            v = []
            if i < N and j < M:
                v.append(B_[i + 1, j + 1] - c[i, j])
            if i < N:
                v.append(B_[i + 1, j] - sk)
            if j < M:
                v.append(B_[i, j + 1] - sk)
            B_[i, j] = np.logaddexp.reduce(v)
    return np.exp(F_[:N, :M] - c + B_[1:N + 1, 1:M + 1] - F_[N, M])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default=f"{ROOT}/models/final/best.pt")
    ap.add_argument("--tag", default="r0")
    ap.add_argument("--scans", default=None)
    ap.add_argument("--skip", type=float, default=2.5)
    ap.add_argument("--temp", type=float, default=0.5, help="temperature of the pair posteriors")
    ap.add_argument("--width", type=float, default=6.0, help="weight of the width check (0 = off)")
    ap.add_argument("--show", type=int, default=0)
    ap.add_argument("--lines", default="lines", help="folder under data/fh with the line images (fh_pages.py --sub)")
    a = ap.parse_args()
    from autoalign import line_logprobs, load_model
    from htr.charset import encode
    model = load_model(a.model)
    texts = texts_by_scan()
    scans = a.scans.split(",") if a.scans else sorted(texts)
    out = open(f"{ROOT}/data/fh/align_{a.tag}.jsonl", "w", encoding="utf-8")
    t0 = time.time(); n_pairs = 0
    for s in scans:
        f = f"{ROOT}/data/fh/{a.lines}/{s}/index.json"
        if s not in texts or not os.path.exists(f):
            continue
        I = json.load(open(f))
        L, Tx = I["lines"], [t for t in texts[s] if len(t["text"]) >= 1]
        if not L or not Tx:
            continue
        lps = [x.float().cpu() for x in line_logprobs(model, [l["img"] for l in L])]
        enc = [encode(t["text"]) for t in Tx]
        C = pair_costs(lps, enc)
        if a.width:                      # a line as wide as the page does not hold three words, and the reverse
            nch = np.array([len(t["text"]) for t in Tx], np.float64)
            lg = np.array([t["longhand"] / max(1, len(t["raw"])) for t in Tx]) * nch
            want = PX_SHORT * (nch - lg) + PX_LONG * lg
            C = C + a.width * np.maximum(0.0, np.abs(np.log(np.array([l["w"] for l in L], np.float64)[:, None] / want[None, :])) - 0.4).astype(np.float32)
        pairs = nw(C, a.skip)
        P = posteriors(C, a.skip, a.temp)
        for i, j in pairs:
            row, colm = np.delete(C[i], j), np.delete(C[:, j], i)
            rec = dict(scan=s, line=L[i]["line"], img=L[i]["img"], w=L[i]["w"], entry=Tx[j]["entry"], k=Tx[j]["k"], text=Tx[j]["text"],
                       clean=bool(Tx[j]["clean"]), longhand=round(Tx[j]["longhand"] / max(1, len(Tx[j]["raw"])), 2),
                       cost=round(float(C[i, j]), 3), m_img=round(float(row.min() - C[i, j]) if row.size and np.isfinite(row.min()) else 9.0, 3),
                       m_txt=round(float(colm.min() - C[i, j]) if colm.size and np.isfinite(colm.min()) else 9.0, 3),
                       post=round(float(P[i, j]), 3), n_img=len(L), n_txt=len(Tx), px_per_char=round(L[i]["w"] / max(1, len(Tx[j]["text"])), 1))
            out.write(json.dumps(rec, ensure_ascii=False) + "\n"); n_pairs += 1
        if a.show:
            a.show -= 1
            print(f"== {s}: {len(L)} image lines, {len(Tx)} text lines, {len(pairs)} pairs")
            for i, j in pairs:
                print(f"  img {i:2d} <- txt {j:2d}  cost {C[i, j]:5.2f}  w={L[i]['w']:4d}  {Tx[j]['text'][:70]}")
    out.close()
    print(f"{len(scans)} scans, {n_pairs} pairs ({time.time() - t0:.0f} s)")


if __name__ == "__main__":
    main()
