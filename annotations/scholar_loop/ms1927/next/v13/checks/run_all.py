"""Every check of answer.md, one line each."""
import os, sys, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from derive import *
N = [0]


def K(good, says):
    N[0] += 1; print(f"K{N[0]:02d} {'PASS' if good else 'FAIL'} {says}")


def used(p): return {f for f, r, _ in p.lines if r == "hyp"}


def upto(p, i): return p.lines[:i + 1]


p, m = induction(); n = 0
for name, goal, hy in (("r20", R20, [R17]), ("r22", R22, SOL + [R17]), ("r23", R23, SOL + [R17]), ("r24", R24, SOL + [R17]),
                       ("r19", R19, SOL + [R17]), ("step", STEP, SOL + [R17]), ("end", END, SOL + [R17, START])):
    K(check(upto(p, m[name]), goal, hy), f"derivation of {name}, {m[name] + 1} lines, every step by the rules")
K(P(EXI) not in used(p), "the induction needs only the uniqueness half of Sol")

q, k = allrule()
K(check(upto(q, k["r27"]), R27, [R26]), f"r27 with v from r26 alone, {k['r27'] + 1} lines, without Sol")
K(check(upto(q, k["r28"]), R28, SOL + [R26]), f"r26 second formula / r28 from r26, {k['r28'] + 1} lines")
a, b = mean1(), mean2()
K(check(a.lines, ("iff", P(R26), P(MEAN1)), SOL), f"r26 first formula <-> meaning of the premiss, {len(a.lines)} lines")
K(check(b.lines, ("iff", P(R28), P(MEAN2)), SOL), f"r28 <-> meaning of the conclusion, {len(b.lines)} lines")

# the checker refuses what it should: all these must be rejected
t = Proof(); t.add("B(v) -> B(v)", "taut"); t.add("B(v) -> (all v. B(v))", "all", 0)
s = Proof(); s.hyp("ex b. ~(a = b)"); wrong1 = not ok(s.lines + [(P("ex b. ~(b = b)"), "sub", (0, "a", "b"))], 1)
w = Proof(); w.hyp("K(a,o)"); w.hyp("K(a,u) -> K(b,u')"); w.lines.append((P("K(a,u)"), "ind", (0, 1, "u")))
x = Proof(); x.lines.append((P("(ex a. P(a)) -> P(b)"), "taut", ()))
def swapped():
    """B with v in it: the same derivation must break at the generalisation"""
    def r(f):
        if f[0] == "pred" and f[1] == "B": return ("pred", "B", f[2] + ("v",))
        if f[0] in ("var", "pred", "eq"): return f
        if f[0] in ("all", "ex"): return (f[0], f[1], r(f[2]))
        return (f[0],) + tuple(r(g) for g in f[1:])
    L = [(r(f), ru, d) for f, ru, d in q.lines]
    return [i for i in range(len(L)) if not ok(L, i)] == [k["gen"]]
K(not ok(t.lines, 1) and wrong1 and not ok(w.lines, 2) and not ok(x.lines, 0), "the checker refuses four wrong steps")
K(swapped(), "with v in B the derivation breaks exactly at the generalisation over v")

# finite structures: Sol makes D a function f, D(x,z) iff x = f(z)
def struct(n, preds, rnd, f=None):
    d = range(n); f = f or [rnd.randrange(n) for _ in d]
    it = {"D": {(f[z], z) for z in d}}
    for name, ar in preds: 
        w = rnd.random(); it[name] = {t for t in itertools.product(d, repeat=ar) if rnd.random() < w}
    return d, it
rnd = random.Random(96)
def sample(n, cnt):
    for _ in range(cnt):
        d, it = struct(n, (("B", 1), ("C", 3)), rnd)
        first = True
        for u in d:
            fi = [holds(R26, d, it, dict(u=u, v=v)) for v in d]
            if any(fi[v] != holds(MEAN1, d, it, dict(u=u, v=v)) for v in d): return False
            se = holds(R28, d, it, dict(u=u))
            if se != holds(MEAN2, d, it, dict(u=u)) or se != all(fi): return False
    return True
K(sample(3, 250) and sample(4, 60), "r26-r28 in 310 random structures of 3 and 4 things (sample, beside the proof)")

def ind_all():
    """numbers 0..2, three things: all D (functions) and all K"""
    cnt = 0
    for f in itertools.product(range(3), repeat=3):
        for k in range(512):
            Kk = lambda x, u: k >> (3 * u + x) & 1
            G = [any(f[u] == x and Kk(x, u) for x in range(3)) for u in range(3)]
            r17 = all(any(f[u] == a and f[u + 1] == b and (not Kk(a, u) or Kk(b, u + 1)) for a in range(3) for b in range(3)) for u in range(2))
            cnt += 1
            if G[0] and r17 and not all(G): return 0
    return cnt
K(ind_all() == 27 * 512, "start and r17 give the end: all 13824 cases, 3 things, numbers 0-2")

# uniqueness is needed in the step; the last letter of r27; the missing brackets
S = "(ex a. Du(a)) & (ex a. Dw(a)) & (ex a. ex b. (Du(a) & Dw(b) & (Ku(a) -> Kw(b)))) -> (Du(a) & Ku(a) -> (ex b. (Dw(b) & Kw(b))))"
K(valid_upto(S, 2) is not None, "without uniqueness r19 does not follow from r17: countermodel with 2 things")

def last(x):
    """does r27 with last letter x follow from r26 (for every v)?  all structures of 2 things under Sol, b under its sign"""
    g = P(R27.replace("C(a,b,v)", f"C(a,b,{x})")); d = range(2); T3 = list(itertools.product(d, repeat=3))
    for f in itertools.product(d, repeat=2):
        for B in range(4):
            for C in range(256):
                it = {"D": {(f[z], z) for z in d}, "B": {(i,) for i in d if B >> i & 1}, "C": {t for i, t in enumerate(T3) if C >> i & 1}}
                for u in d:
                    if all(holds(R26, d, it, dict(u=u, v=v)) for v in d):
                        for v in d:
                            for c in d:
                                if not holds(g, d, it, dict(u=u, v=v, c=c)): return False
    return True
r = {x: last(x) for x in "vcuab"}
K(r["v"] and not any(r[x] for x in "cuab"), "r27: last letter v holds, each of c, u, a, b has a countermodel with 2 things")

def literal():
    """r26 without the bracket pair: (Ea)(Eb)D(a,u) & D(b,v) & (B(a) -> C(a,b,v)), a and b free in the last two parts"""
    d = range(2); it = {"D": {(0, 0), (0, 1)}, "B": set(), "C": set()}; F = P("(ex a. ex b. D(a,u)) & D(b,v) & (B(a) -> C(a,b,v))")
    return holds(MEAN1, d, it, dict(u=0, v=0)) and holds(R26, d, it, dict(u=0, v=0)) and not holds(F, d, it, dict(u=0, v=0, a=0, b=1))
K(literal(), "r26 taken sign for sign fails in a model where the premiss is true")
