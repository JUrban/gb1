"""Tables from scored/ and decoded/: python analyse.py -> tables.tsv, tables.json, printed summary.
Pooled over both folds and all subsets of a size; differences to r0 paired: the same lines are resampled for both schemes (4,000 resamples, a line carries all its subsets)."""
import json, os, sys, glob
sys.path.insert(0, "/project/data/agents/probe")
import numpy as np
from score import score, BINS, OUT
from runs import PH, SCH
MU = {"look-up": 5, "look-up+prior": 9}          # columns of a word record (prior: mu = 0.2 edits per nat)
rng = np.random.RandomState(0)
def load(phase, folds):
    R = {}
    for r in PH[phase]():
        if r["fold"] in folds and os.path.exists(f"{OUT}/runs/{r['name']}.json"): R.setdefault((r["scheme"], r["size"]), {})[r["fold"], r["subset"]] = r["name"]
    return R
from schemes import reduce_token, _TOK
from items import bernays
FULLSEEN = {f: {m.group(2) for i in bernays() if i["fold"] != f for t in i["text"].split() for m in [_TOK.match(t)] if m} for f in (0, 1)}
def skel(h, s):
    """a reading of any scheme brought down to the consonant key r3, so that all schemes answer the same question"""
    if s in ("r2", "r4") and "V" in h: return ("V" if h[0] == "V" else "") + h.replace("V", "")
    return h if s == "r3" else reduce_token(h, "r3")
def cells(names):
    """{measure: {bin: {line: [right, n]}}}"""
    M = {}
    def add(m, b, l, x, n): d = M.setdefault((m, b), {}).setdefault(l, [0, 0]); d[0] += x; d[1] += n
    for n in names:
        o = score(n)
        for l, e, c in o["lines"]: add("symbol error", "all", l, e, c)
        dd = f"{OUT}/decoded/{n}.json"; dec = json.load(open(dd)) if os.path.exists(dd) else None
        for k, w in enumerate(o["words"]):
            v = {"key right": w[3], "consonants": int(bool(w[4]) and skel(w[4], o["scheme"]) == reduce_token(w[1], "r3")), **{m: w[j] for m, j in MU.items()}}
            if dec: assert dec["words"][k][:2] == w[:2]; v["decoder"] = dec["words"][k][3]
            if w[1] not in FULLSEEN[o["fold"]]:        # the same words at every size
                for m, x in v.items(): add(m, "new*", w[0], x, 1)
            for b, lo, hi in BINS:
                if lo <= w[2] <= hi:
                    for m, x in v.items(): add(m, b, w[0], x, 1)
    return M
def table(phase, folds=(0, 1)):
    R = load(phase, folds); rows = []
    for size in sorted({z for _, z in R}):
        S = {s: R[s, size] for s in SCH if (s, size) in R}; common = set.intersection(*(set(v) for v in S.values()))
        C = {s: cells([v[k] for k in sorted(common)]) for s, v in S.items()}
        for mb in C["r0"]:
            L = sorted(C["r0"][mb]); ix = rng.randint(0, len(L), (4000, len(L))); a0 = np.array([C["r0"][mb][l] for l in L], float)
            for s in C:
                if mb not in C[s]: continue
                a = np.array([C[s][mb][l] for l in L], float); f = lambda z: z[..., 0].sum(-1) / z[..., 1].sum(-1)
                d = np.array([f(a[i]) - f(a0[i]) for i in ix])
                rows.append(dict(phase=phase, folds="+".join(map(str, folds)), size=size, runs=len(common), measure=mb[0], bin=mb[1], scheme=s, value=round(100 * f(a), 1), n=int(a[:, 1].sum()),
                                 diff=round(100 * (f(a) - f(a0)), 1), lo=round(100 * np.percentile(d, 2.5), 1), hi=round(100 * np.percentile(d, 97.5), 1)))
    return rows
def show(rows, measures, bins=("new*", "never", "1-2", "3-9", "10+", "all")):
    for m in measures:
        for b in (["all"] if m == "symbol error" else bins):
            for z in sorted({r["size"] for r in rows}):
                X = {r["scheme"]: r for r in rows if (r["measure"], r["bin"], r["size"]) == (m, b, z)}
                if X: print(f"{rows[0]['phase']:7s} f{rows[0]['folds']:3s} {m:13s} {b:5s} {z:<5} n={X['r0']['n']:<5} r0 {X['r0']['value']:5.1f} | " + " | ".join(f"{s} {X[s]['value']:5.1f} ({X[s]['diff']:+.1f} [{X[s]['lo']:+.1f},{X[s]['hi']:+.1f}])" for s in ("r1", "r2", "r3", "r4") if s in X))
if __name__ == "__main__":
    A = []
    for p in sys.argv[1:] or PH:
        if not load(p, (0, 1)): continue
        r = table(p); A += r; show(r, ("symbol error", "key right", "consonants", "look-up", "look-up+prior", "decoder"))
        for f in (0, 1):
            q = table(p, (f,)); A += q; show(q, ("look-up", "decoder"), ("new*", "all"))
    if len(sys.argv) == 1:
        json.dump(A, open(f"{OUT}/tables.json", "w"), indent=0); K = list(A[0])
        open(f"{OUT}/tables.tsv", "w").write("\n".join(["\t".join(K)] + ["\t".join(str(r[k]) for k in K) for r in A]) + "\n")
