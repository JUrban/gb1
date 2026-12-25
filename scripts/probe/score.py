"""Scores of runs.  score(name) -> dict with symbol errors per line and one record per letter word; cached in scored/<name>.json"""
import json, os, sys, glob
sys.path.insert(0, "/project/data/agents/probe")
import editdistance, numpy as np
from collections import Counter
from items import bernays, OUT
from schemes import reduce_token, reduce_text, _TOK
from lookup import Lookup
I = bernays(); LK = {}
def core(t):
    a = 0; b = len(t); L = lambda c: c.isalpha()
    while a < b and not L(t[a]): a += 1
    while b > a and not L(t[b - 1]): b -= 1
    return t[a:b]
def words_of(text):
    """[(token index, word)] letter words of two or more letters"""
    return [(j, m.group(2)) for j, t in enumerate(text.split()) for m in [_TOK.match(t)] if m and len(m.group(2)) > 1]
def align(R, H):
    """token alignment; substitution costs the normalised edit distance, a missing or extra token 0.5; -> hyp index or None per ref token"""
    n, m = len(R), len(H); D = np.zeros((n + 1, m + 1)); D[:, 0] = np.arange(n + 1) * .5; D[0] = np.arange(m + 1) * .5
    C = [[editdistance.eval(r, h) / max(len(r), len(h)) for h in H] for r in R]
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            D[i, j] = min(D[i - 1, j - 1] + C[i - 1][j - 1], D[i - 1, j] + .5, D[i, j - 1] + .5)
    out = [None] * n; i, j = n, m
    while i and j:
        if abs(D[i, j] - D[i - 1, j - 1] - C[i - 1][j - 1]) < 1e-9: out[i - 1] = j - 1; i -= 1; j -= 1
        elif abs(D[i, j] - D[i - 1, j] - .5) < 1e-9: i -= 1
        else: j -= 1
    return out
def score(name):
    f = f"{OUT}/scored/{name}.json"
    if os.path.exists(f):
        return json.load(open(f))
    r = json.load(open(f"{OUT}/runs/{name}.json")); s, k = r["scheme"], r["fold"]
    if (k, s) not in LK: LK[k, s] = Lookup(k, s)
    lk = LK[k, s]; cnt = Counter(w for i in r["train_items"] for t in I[i]["text"].split() for m in [_TOK.match(t)] if m for w in [m.group(2)])
    lines, W = [], []
    for i, g in r["read"].items():
        ref = I[int(i)]["text"]; rs = reduce_text(ref, s)
        lines.append([int(i), editdistance.eval(g, rs), len(rs)])
        R, H = rs.split(), g.split(); al = align(R, H)
        for j, w in words_of(ref):
            h = core(H[al[j]]) if al[j] is not None else ""
            c = lk(h) if h else [""] * 7
            W.append([int(i), w, cnt[w], int(h == reduce_token(w, s)), h] + [int(x == w) for x in c])
    out = dict({x: r[x] for x in r if x not in ("read", "train_items")}, lines=lines, words=W)
    os.makedirs(f"{OUT}/scored", exist_ok=True); json.dump(out, open(f, "w"), ensure_ascii=False); return out
BINS = [("never", 0, 0), ("1-2", 1, 2), ("3-9", 3, 9), ("10+", 10, 10 ** 9), ("all", 0, 10 ** 9)]
def line_summary(o, mu=0):
    ser = sum(l[1] for l in o["lines"]) / sum(l[2] for l in o["lines"])
    p = lambda j, a, b: (lambda X: f"{100 * np.mean(X):5.1f}" if X else "  -  ")([w[j] for w in o["words"] if a <= w[2] <= b])
    return f"ser {ser:.3f} | key " + " ".join(p(3, a, b) for _, a, b in BINS) + " | look-up " + " ".join(p(5 + mu, a, b) for _, a, b in BINS) + " | n " + " ".join(str(sum(a <= w[2] <= b for w in o["words"])) for _, a, b in BINS)
if __name__ == "__main__":
    for n in sys.argv[1:]:
        for f in sorted(glob.glob(f"{OUT}/runs/{n}.json")):
            q = os.path.basename(f)[:-5]; print(f"{q:34s}", line_summary(score(q)))
