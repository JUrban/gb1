"""CTC forced alignment (Viterbi): which frames belong to which character / word."""
from __future__ import annotations

import numpy as np

from htr.charset import encode, encode_tokens

NEG = -1e30


def viterbi(lp: np.ndarray, ids: list[int]):
    """lp (T,V) log-probs, ids target label ids. Returns (score, frame->target index or -1 for blank)."""
    T = lp.shape[0]
    L = len(ids)
    if L == 0:
        return float(lp[:, 0].sum()), np.full(T, -1)
    ext = np.zeros(2 * L + 1, dtype=np.int64)
    ext[1::2] = ids
    S = len(ext)
    skip = np.zeros(S, dtype=bool)
    skip[3::2] = ext[3::2] != ext[1:-2:2]
    dp = np.full(S, NEG)
    dp[0] = lp[0, 0]
    dp[1] = lp[0, ext[1]]
    bp = np.zeros((T, S), dtype=np.int8)
    for t in range(1, T):
        a = dp
        b = np.concatenate(([NEG], dp[:-1]))
        c = np.concatenate(([NEG, NEG], dp[:-2]))
        c = np.where(skip, c, NEG)
        st = np.stack([a, b, c])
        k = st.argmax(0)
        dp = st[k, np.arange(S)] + lp[t, ext]
        bp[t] = k
    s = int(S - 1 if dp[S - 1] >= dp[S - 2] else S - 2)
    score = float(dp[s])
    path = np.zeros(T, dtype=np.int64)
    for t in range(T - 1, -1, -1):
        path[t] = s
        s -= int(bp[t, s])
    out = np.where(path % 2 == 1, path // 2, -1)
    return score, out


def word_spans(lp: np.ndarray, text: str):
    """Align normalised `text` to frames. Returns list of dict(tok, f0, f1, logp) for each
    space-separated token (punctuation stays attached to its word as in the text),
    plus total score. f0/f1 are frame indices (inclusive/exclusive)."""
    toks = encode_tokens(text)
    sp_id = encode(" ")[0]
    ids, bounds = [], []
    for k, (tok, e) in enumerate(toks):
        if k:
            ids.append(sp_id)
        bounds.append((len(ids), len(ids) + len(e)))
        ids += e
    score, fr = viterbi(lp, ids)
    if score <= NEG / 2:
        return None, score
    # symbol -> frames
    T = lp.shape[0]
    first = np.full(len(ids), -1); last = np.full(len(ids), -1)
    for t, k in enumerate(fr):
        if k >= 0:
            if first[k] < 0:
                first[k] = t
            last[k] = t
    spans = []
    for (tok, _), (a, b) in zip(toks, bounds):
        f0, f1 = int(first[a]), int(last[b - 1]) + 1
        # per-token log-prob of the best path through its frames (symbols + blanks inside)
        lpv = 0.0
        for t in range(f0, f1):
            k = fr[t]
            lpv += float(lp[t, ids[k]] if k >= 0 else lp[t, 0])
        spans.append(dict(tok=tok, f0=f0, f1=f1, logp=lpv, c0=a, c1=b))
    return spans, score
