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


PX_SHORT, PX_LONG = 6.9, 21.1      # width in the line image per character of shorthand / longhand (fit on 10,830 sure pairs of round 3
                                   # with the corrected longhand share; sd of log ratio 0.16.  Until 24 Dec 2026: 8.4 / 17.9)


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


def solve(job):
    """One scan: costs, alignment, posteriors -> records.  Runs in a worker process (CPU only)."""
    s, L, Tx, lps, enc, skip, temp, width = job
    torch.set_num_threads(1)
    C = pair_costs([torch.from_numpy(x) for x in lps], enc)
    if width:                            # a line as wide as the page does not hold three words, and the reverse
        nch = np.array([len(t["text"]) for t in Tx], np.float64)
        lg = np.array([t["longhand"] / max(1, len(t["raw"])) for t in Tx]) * nch
        want = PX_SHORT * (nch - lg) + PX_LONG * lg
        C = C + width * np.maximum(0.0, np.abs(np.log(np.array([l["w"] for l in L], np.float64)[:, None] / want[None, :])) - 0.4).astype(np.float32)
    pairs = nw(C, skip)
    P = posteriors(C, skip, temp)
    recs = []
    for i, j in pairs:
        row, colm = np.delete(C[i], j), np.delete(C[:, j], i)
        recs.append(dict(scan=s, line=L[i]["line"], img=L[i]["img"], w=L[i]["w"], entry=Tx[j]["entry"], k=Tx[j]["k"], text=Tx[j]["text"],
                         clean=bool(Tx[j]["clean"]), longhand=round(Tx[j]["longhand"] / max(1, len(Tx[j]["raw"])), 2),
                         cost=round(float(C[i, j]), 3), m_img=round(float(row.min() - C[i, j]) if row.size and np.isfinite(row.min()) else 9.0, 3),
                         m_txt=round(float(colm.min() - C[i, j]) if colm.size and np.isfinite(colm.min()) else 9.0, 3),
                         post=round(float(P[i, j]), 3), n_img=len(L), n_txt=len(Tx), px_per_char=round(L[i]["w"] / max(1, len(Tx[j]["text"])), 1)))
    return s, recs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default=f"{ROOT}/models/final/best.pt")
    ap.add_argument("--tag", default="r0")
    ap.add_argument("--scans", default=None)
    ap.add_argument("--skip", type=float, default=2.5)
    ap.add_argument("--temp", type=float, default=0.5, help="temperature of the pair posteriors")
    ap.add_argument("--width", type=float, default=6.0, help="weight of the width check (0 = off)")
    ap.add_argument("--lines", default="lines", help="folder under data/fh with the line images (fh_pages.py --sub)")
    ap.add_argument("--reuse", default=None, help="tag of an earlier alignment made with the same model and settings: scans whose "
                                                  "line images and text lines are unchanged are copied, only the others are aligned")
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--shard", default=None, metavar="K/N", help="align every N-th scan starting with the K-th (0-based) and write "
                                                                  "align_TAG.partK.jsonl: run N such processes side by side, then --merge N")
    ap.add_argument("--merge", type=int, default=0, help="join the N part files of a sharded run into align_TAG.jsonl and stop")
    a = ap.parse_args()
    if a.merge:
        rows = []
        for k in range(a.merge):
            rows += [json.loads(l) for l in open(f"{ROOT}/data/fh/align_{a.tag}.part{k}.jsonl", encoding="utf-8")]
        rows.sort(key=lambda r: (r["scan"], r["line"]))
        with open(f"{ROOT}/data/fh/align_{a.tag}.jsonl", "w", encoding="utf-8") as out:
            for r in rows:
                out.write(json.dumps(r, ensure_ascii=False) + "\n")
        json.dump(dict(model=a.model, skip=a.skip, temp=a.temp, width=a.width, lines=a.lines, px=[PX_SHORT, PX_LONG]), open(f"{ROOT}/data/fh/align_{a.tag}.meta.json", "w"))
        print(f"merged {a.merge} parts: {len(rows)} pairs from {len({r['scan'] for r in rows})} scans")
        return
    from multiprocessing import get_context
    pool = get_context("fork").Pool(a.workers)       # before the model is loaded: the workers need no model
    from autoalign import line_logprobs, load_model
    from htr.charset import encode
    texts = texts_by_scan()
    scans = a.scans.split(",") if a.scans else sorted(texts)
    part = ""
    if a.shard:
        k, n = map(int, a.shard.split("/"))
        scans, part = scans[k::n], f".part{k}"
    old = {}
    if a.reuse:
        meta = json.load(open(f"{ROOT}/data/fh/align_{a.reuse}.meta.json"))
        assert os.path.realpath(meta["model"]) == os.path.realpath(a.model) and (meta["skip"], meta["temp"], meta["width"]) == (a.skip, a.temp, a.width) \
            and meta.get("px", [8.4, 17.9]) == [PX_SHORT, PX_LONG], "the earlier alignment was made with another model or other settings"
        for ln in open(f"{ROOT}/data/fh/align_{a.reuse}.jsonl", encoding="utf-8"):
            r = json.loads(ln)
            old.setdefault(r["scan"], []).append(r)
    todo, kept = [], []
    for s in scans:
        f = f"{ROOT}/data/fh/{a.lines}/{s}/index.json"
        if s not in texts or not os.path.exists(f):
            continue
        L, Tx = json.load(open(f))["lines"], [t for t in texts[s] if len(t["text"]) >= 1]
        if not L or not Tx:
            continue
        o = old.get(s)
        if o and o[0]["n_img"] == len(L) and o[0]["n_txt"] == len(Tx):
            kept += o
        else:
            todo.append((s, L, Tx))
    model = load_model(a.model) if todo else None
    t0 = time.time()

    def jobs():
        for s, L, Tx in todo:
            lps = [x.float().cpu().numpy() for x in line_logprobs(model, [l["img"] for l in L])]
            yield (s, [dict(line=l["line"], img=l["img"], w=l["w"]) for l in L], Tx, lps, [encode(t["text"]) for t in Tx], a.skip, a.temp, a.width)

    new = []
    for k, (s, recs) in enumerate(pool.imap_unordered(solve, jobs(), chunksize=1)):
        new += recs
        if (k + 1) % 200 == 0:
            print(f"  {k + 1} of {len(todo)} scans ({time.time() - t0:.0f} s)", flush=True)
    pool.close()
    allr = sorted(kept + new, key=lambda r: (r["scan"], r["line"]))
    with open(f"{ROOT}/data/fh/align_{a.tag}{part}.jsonl", "w", encoding="utf-8") as out:
        for r in allr:
            out.write(json.dumps(r, ensure_ascii=False) + "\n")
    if not part:
        json.dump(dict(model=a.model, skip=a.skip, temp=a.temp, width=a.width, lines=a.lines, px=[PX_SHORT, PX_LONG]), open(f"{ROOT}/data/fh/align_{a.tag}.meta.json", "w"))
    print(f"{len(scans)} scans: {len(todo)} aligned, {len({r['scan'] for r in kept})} copied from {a.reuse}; {len(allr)} pairs ({time.time() - t0:.0f} s)")


if __name__ == "__main__":
    main()
