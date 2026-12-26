"""Referee's own checks.  Uses neither the first reader's code nor tools/logic.py.
Formulas are tuples: ('P', name, args) | ('~',f) | (op,f,g) with op in & v > = | ('A',x,f) | ('E',x,f).
Free letters start with a..e or n; bound letters with x..z."""
import itertools as I, random
N = 0
def J(ok, t):
    global N; N += 1; print(f"J{N:02d} {'PASS' if ok else 'FAIL'} {t}")
OPS = "&v>="; bd = lambda t: t[0] in "xyz"
def P(n, *a): return ("P", n, a)
def sub(f, m):
    if f[0] == "P": return ("P", f[1], tuple(m.get(t, t) for t in f[2]))
    if f[0] in "AE": return (f[0], f[1], sub(f[2], {k: v for k, v in m.items() if k != f[1]}))
    return (f[0],) + tuple(sub(g, m) for g in f[1:])
def free(f):
    if f[0] == "P": return set(f[2])
    if f[0] in "AE": return free(f[2]) - {f[1]}
    return set().union(*map(free, f[1:]))
def bounds(f):
    if f[0] == "P": return set()
    if f[0] in "AE": return {f[1]} | bounds(f[2])
    return set().union(*map(bounds, f[1:]))
def wf(f):          # p. 63 r21: (x)F(x) only if x is not in F(a); no loose bound letter
    def g(f):
        if f[0] == "P": return True
        if f[0] in "AE": return bd(f[1]) and f[1] not in bounds(f[2]) and g(f[2])
        return all(map(g, f[1:]))
    return g(f) and not any(map(bd, free(f)))
def bop(o, a, b): return {"&": a and b, "v": a or b, ">": (not a) or b, "=": a == b}[o]
def taut(f):        # identical in the propositional calculus: parts with outer quantifier or predicate are letters
    at = []
    def col(f):
        if f[0] in "PAE": at.append(f) if f not in at else None
        else: [col(g) for g in f[1:]]
    col(f)
    def v(f, e):
        if f in e: return e[f]
        return (not v(f[1], e)) if f[0] == "~" else bop(f[0], v(f[1], e), v(f[2], e))
    return all(v(f, dict(zip(at, w))) for w in I.product((False, True), repeat=len(at)))

# ---- a small kernel: only these functions make theorems --------------------------------------------------------
class No(Exception): pass
class Th:
    def __init__(s, f, key):
        if key != "k" or not wf(f): raise No("no formula")
        s.f = f
def given(f): return Th(f, "k")
def ident(f):
    if not taut(f): raise No("not identical")
    return Th(f, "k")
def mp(a, i):
    if i.f[0] != ">" or i.f[1] != a.f: raise No("mp")
    return Th(i.f[2], "k")
def ins(t, m):
    if any(bd(k) or bd(v) for k, v in m.items()): raise No("ins")
    return Th(sub(t.f, m), "k")
def ax(q, x, body, a):          # (x)F(x) > F(a);  F(a) > (Ex)F(x)
    Q = (q, x, body); b = sub(body, {x: a})
    return Th((">", Q, b) if q == "A" else (">", b, Q), "k")
def gen(q, t, a, x):            # the two schemata
    if t.f[0] != ">": raise No("form")
    l, r = t.f[1:]; side, body = (l, r) if q == "A" else (r, l)
    if a in free(side): raise No("a in the side member")
    if x in free(body) | bounds(body): raise No("x in the body")
    c = (q, x, sub(body, {a: x})); return Th((">", side, c) if q == "A" else (">", c, side), "k")
def by(goal, *th):              # goal from theorems by one identical formula and detachment
    f = goal
    for t in reversed(th): f = (">", t.f, f)
    r = ident(f)
    for t in th: r = mp(t, r)
    return r
def put(K, X, ar):
    if K[0] == "P": return sub(X, dict(zip(ar, K[2]))) if K[1] == "H" else K
    if K[0] in "AE": return (K[0], K[1], put(K[2], X, ar))
    return (K[0],) + tuple(put(g, X, ar) for g in K[1:])
def has(K): return K[1] == "H" if K[0] == "P" else has(K[2]) if K[0] in "AE" else any(map(has, K[1:]))
cnt = [0]
def repl(K, A, B, ar, prem):
    """answer.md, cases 0-8, as a recursive derivation in the kernel"""
    F, G = put(K, A, ar), put(K, B, ar)
    if not has(K): return ident(("=", F, F))
    if K[0] == "P": return ins(prem, dict(zip(ar, K[2])))
    if K[0] in "AE":
        cnt[0] += 1; a = f"n{cnt[0]}"; q, x = K[0], K[1]
        t = repl(sub(K[2], {x: a}), A, B, ar, prem); f, g = t.f[1:]; h = []
        for l, r, L, R in ((f, g, F, G), (g, f, G, F)):
            s = by((">", l, r), t)
            c = by((">", L, r), ax(q, x, L[2], a), s) if q == "A" else by((">", l, R), s, ax(q, x, R[2], a))
            h.append(gen(q, c, a, x))
        return by(("=", F, G), *h)
    return by(("=", F, G), *[repl(k, A, B, ar, prem) for k in K[1:]])

def sgn(at, n):    # all contexts with exactly n signs; a quantifier binds free letter a or b by the next unused letter
    lev = [list(at)]
    for k in range(1, n + 1):
        L = [("~", f) for f in lev[k-1]]
        L += [(o, f, g) for i in range(k) for f in lev[i] for g in lev[k-1-i] for o in OPS]
        for f in lev[k-1]:
            x = next(x for x in "xyz" if x not in bounds(f))
            L += [(q, x, sub(f, {a: x})) for q in "AE" for a in "ab" if a in free(f)]
        lev.append(L)
    return [f for l in lev for f in l]

# 1-2 propositional statement
A, B, C, D = P("A"), P("B"), P("C"), P("D")
cs = [c for c in dict.fromkeys(sgn([P("H"), C, D], 3)) if has(c)]
J(all(taut((">", ("=", A, B), ("=", put(c, A, ()), put(c, B, ())))) for c in cs),
  f"(A~B)->(K[A]~K[B]) identical for all {len(cs)} propositional contexts in H, C, D with at most 3 signs")
def lay(fs): return list(dict.fromkeys(fs + [("~", f) for f in fs] + [(o, f, g) for o in OPS for f in fs for g in fs]))
J(sum(map(has, lay(lay([P("H"), C])))) == 1471, "own count: 1471 contexts in H, C up to depth 2 contain H, so K04 is a complete run")
# 3 the chains of cases 2-6, each link from what is cited
f1, g1, f2, g2 = (P(s) for s in ("F1", "G1", "F2", "G2")); E = lambda *p: ("=",) + p; T = lambda p, q: taut((">", p, q))
ok = T(E(f1, g1), E(("~", f1), ("~", g1)))
for o in "&v":
    ok &= T(E(f1, g1), E((o, f1, f2), (o, g1, f2))) and taut(E((o, g1, f2), (o, f2, g1))) and T(E(f2, g2), E((o, f2, g1), (o, g2, g1))) and taut(E((o, g2, g1), (o, g1, g2)))
ok &= taut(E((">", f1, f2), ("v", ("~", f1), f2))) and taut(E(E(f1, f2), ("&", (">", f1, f2), (">", f2, f1))))
J(ok, "cases 2-6: every single link follows from the one equivalence it cites, or is identical")
# 4-6 kernel derivations with quantifiers
pr1 = (P("A", "a"), P("B", "a"), ("a",))
def run(c, p):
    A, B, ar = p; t = repl(c, A, B, ar, given(E(A, B))); return t.f == E(put(c, A, ar), put(c, B, ar))
cs = [c for c in dict.fromkeys(sgn([P("H", "a"), P("Q", "a", "b"), P("H", "b")], 3)) if has(c) and bounds(c)]
J(all(run(c, pr1) for c in cs), f"kernel derivation of K[A]~K[B] for all {len(cs)} contexts with quantifiers, at most 3 signs, H(a), H(b), Q(a,b)")
R = random.Random(16); pr2 = (P("A", "a", "b"), P("B", "a", "b"), ("a", "b")); n = 0; ok = True
def rnd(d, fr, bs):
    if d == 0: return P(R.choice("HHQ"), R.choice(fr), R.choice(fr))
    k = R.choice("~&v>=AEAE" if bs else "~&v>=")
    if k in "AE": return (k, bs[0], rnd(d-1, fr + [bs[0]]*2, bs[1:]))
    return (k, rnd(d-1, fr, bs)) if k == "~" else (k, rnd(d-1, fr, bs), rnd(max(0, d-3), fr, bs))
while n < 200:
    c = rnd(6, ["a", "b", "c"], ["x", "y", "z"])
    if has(c): n += 1; ok &= run(c, pr2)
J(ok, "the same for 200 random contexts of depth 6, two-place H, places exchanged and side letters free")
# 6 semantics, whole statement, domain 1 and 2
def ev(f, dom, S, e):
    if f[0] == "P": return tuple(e[t] for t in f[2]) in S[f[1]]
    if f[0] in "AE": return (all if f[0] == "A" else any)(ev(f[2], dom, S, {**e, f[1]: d}) for d in dom)
    if f[0] == "~": return not ev(f[1], dom, S, e)
    return bop(f[0], ev(f[1], dom, S, e), ev(f[2], dom, S, e))
def rel(d, k):
    t = list(I.product(d, repeat=k)); return [{x for x, b in zip(t, w) if b} for w in I.product((0, 1), repeat=len(t))]
def models(sig, n):
    for k in range(1, n + 1):
        d = range(k)
        for w in I.product(*[rel(d, a) for a in sig.values()]): yield d, dict(zip(sig, w))
def valid(f, sig, n):
    fr = sorted(free(f)); return all(ev(f, d, S, dict(zip(fr, v))) for d, S in models(sig, n) for v in I.product(d, repeat=len(fr)))
Ra = P("R", "z", "a"); A3, B3 = ("~", ("A", "z", ("~", Ra))), ("E", "z", Ra)
c3 = [c for c in dict.fromkeys(sgn([P("H", "a"), P("H", "b"), P("Q", "a")], 2)) if has(c)]
J(valid(E(A3, B3), {"R": 2}, 2) and all(valid(E(put(c, A3, ("a",)), put(c, B3, ("a",))), {"R": 2, "Q": 1}, 2) for c in c3),
  f"semantics: not-(z)not-R(z,a) for (Ez)R(z,a) in {len(c3)} contexts, no countermodel in domains of 1 and 2")
# 7 kernel refuses
def no(f):
    try: f(); return False
    except No: return True
Aa, Ba = pr1[:2]; g = given(E(Aa, Ba)); i = by((">", Aa, Ba), g); Ab = P("A", "a", "b")
J(no(lambda: gen("A", i, "a", "x")) and no(lambda: gen("E", i, "a", "x"))
  and no(lambda: gen("A", given((">", C, ("E", "x", P("R", "x", "a")))), "a", "x")) and no(lambda: ident(i.f)) and no(lambda: mp(i, i))
  and no(lambda: ins(g, {"a": "x"})), "the kernel refuses: a in the side member (both schemata), x in the body, a formula not identical, a false detachment, x put for a")
# 8 the letter of case 7 must be new
c = ("A", "x", P("H", "x", "b")); body = by((">", ("A", "x", P("A", "x", "b")), P("B", "b", "b")), ax("A", "x", P("A", "x", "b"), "b"), ins(given(E(*pr2[:2])), {"a": "b"}))
J(no(lambda: gen("A", body, "b", "x")) and run(c, pr2), "case 7: with a letter that K already holds the schema is refused, with a new one it goes through")
# 9 the special letter a: schemata for a alone and p. 63 r13 suffice for a new letter
W = given((">", C, ("&", P("B", "n"), P("Q", "a"))))          # n new, a held by the side part
t = ins(ins(W, {"a": "e"}), {"n": "a"}); t = ins(gen("A", t, "a", "x"), {"e": "a"})
J(t.f == gen("A", W, "n", "x").f, "if the schema is allowed for the letter a only, insertions (a to e, n to a, back) give case 7 for a new letter")
# 10-12 conditions
J(not taut(E(A, B)), "condition 1: without A ~ B false for S = A, T = B")
Ry, Rx = ("E", "y", P("R", "y", "a")), ("E", "x", P("R", "x", "a")); K = ("A", "x", P("H", "x"))
bad = ("A", "x", ("E", "x", P("R", "x", "x")))
J(valid(E(Ry, Rx), {"R": 2}, 2) and not wf(bad) and not valid(E(put(K, Ry, ("a",)), bad), {"R": 2}, 2), "condition 2: x in B(a): the result is no formula, and false in 2 things")
u = (">", E(Aa, Ba), E(("A", "x", P("A", "x")), ("A", "x", P("B", "x"))))
J(valid(u, {"A": 1, "B": 1}, 1) and not valid(u, {"A": 1, "B": 1}, 2), "condition 3: behind (x) the implication itself fails in 2 things")
