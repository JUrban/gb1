"""Search (condensed detachment, given-clause) used once to find the derivations from S I."""
import sys, time, heapq, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kernel import *
AX = {"s1": "((A->B)->C)->(~A->C)", "s2": "((A->B)->C)->(B->C)", "s3": "(~A->C)->((B->C)->((A->B)->C))"}
GO = {"I": "A->A", "Kk": "A->(B->A)", "W": "(A->(A->B))->(A->B)", "syl": "(A->B)->((B->C)->(A->C))", "pre": "(B->C)->((A->B)->(A->C))",
      "dn": "A->~~A", "cm": "(~A->A)->A", "efq": "A->(~A->B)", "mpp": "A->((A->B)->B)", "ex": "(A->(B->C))->(B->(A->C))",
      "a": "(A->B)->(A->(C->B))", "b": "(A->(B->C))->((B->A)->(B->C))", "c": "~~A->((A->B)->B)", "dne": "~~A->A", "pe":"((A->B)->A)->A"}
def size(t): return 1 if t[0] == "var" else 1 + sum(map(size, t[1:]))
def canon(t):
    m = {}
    def go(t):
        if t[0] == "var": return ("var", m.setdefault(t[1], len(m)))
        return (t[0],) + tuple(go(x) for x in t[1:])
    return go(t)
def run(ax, goals, limit, secs, extra=()):
    goals = dict(goals); seen = {}; kept = []; heap = []; c = 0
    for k, v in ax.items():
        f = canon(parse(v)); heapq.heappush(heap, (size(f), c, f, k)); c += 1; seen[f] = 1
    t0 = time.time(); found = {}
    def inst(gen, sp):
        b = {}
        def go(p, f):
            if p[0] == "var":
                if p[1] in b: return b[p[1]] == f
                b[p[1]] = f; return True
            return p[0] == f[0] and all(go(x, y) for x, y in zip(p[1:], f[1:]))
        return go(gen, sp)
    while heap and time.time() - t0 < secs and goals:
        w, _, f, src = heapq.heappop(heap)
        if any(size(g) <= size(f) and inst(g, f) for g, _ in kept): continue
        for k in list(goals):
            if inst(f, parse(goals[k])): found[k] = src; print(k, round(time.time() - t0, 1), src, flush=True); del goals[k]
        kept.append((f, src))
        for g, sg in list(kept):
            for (x, sx), (y, sy) in (((f, src), (g, sg)), ((g, sg), (f, src))):
                if x[0] != "imp": continue
                s = {}; X = rename(x, {}); Y = rename(y, {})
                if unify(X[1], Y, s):
                    try: r = canon(res(X[2], s))
                    except RecursionError: continue
                    if size(r) <= limit and r not in seen:
                        seen[r] = 1; c += 1
                        heapq.heappush(heap, (size(r), c, r, "(%s %s)" % (sx, sy)))
    print("kept", len(kept), "seen", len(seen), "open", list(goals)); return found
if __name__ == "__main__":
    run(AX, GO, int(sys.argv[1]), int(sys.argv[2]))
