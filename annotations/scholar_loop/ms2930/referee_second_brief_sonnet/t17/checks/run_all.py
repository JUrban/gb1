"""Referee's own checks of 'the letters a and x are not special'. No code of the first reader is used
(J08 only reads the source of his enumerator, to see what it enumerates)."""
import ast, itertools, os, time
HERE = os.path.dirname(os.path.abspath(__file__))
FREE, BOUND = "abcde", "xyzwq"
Q, BIN = ("A", "E"), ("or", "and", "imp")
def J(n, ok, txt): print(f"J{n:02d} {'PASS' if ok else 'FAIL'} {txt}", flush=True)
def at(n, *t): return ("p", n, t)

def wf(F, s=()):
    if F[0] == "p": return all(t in FREE or t in s for t in F[2])
    if F[0] == "not": return wf(F[1], s)
    if F[0] in BIN: return wf(F[1], s) and wf(F[2], s)
    return F[1] in BOUND and F[1] not in s and wf(F[2], s + (F[1],))
def lets(F):
    if F[0] == "p": return set(F[2])
    if F[0] == "not": return lets(F[1])
    if F[0] in BIN: return lets(F[1]) | lets(F[2])
    return {F[1]} | lets(F[2])
def sub(F, s, t):
    if F[0] == "p": return ("p", F[1], tuple(t if q == s else q for q in F[2]))
    if F[0] == "not": return ("not", sub(F[1], s, t))
    if F[0] in BIN: return (F[0], sub(F[1], s, t), sub(F[2], s, t))
    return (F[0], t if F[1] == s else F[1], sub(F[2], s, t))

def forms(n, free, bnd, s=()):
    """all formulas with exactly n nodes"""
    if n == 1:
        L = free + s
        yield at("S")
        for t in L: yield at("P", t)
        for t in L:
            for u in L: yield at("R", t, u)
        return
    for G in forms(n - 1, free, bnd, s): yield ("not", G)
    for v in bnd:
        if v not in s:
            for q in Q:
                for G in forms(n - 1, free, bnd, s + (v,)): yield (q, v, G)
    for i in range(1, n - 1):
        R = list(forms(n - 1 - i, free, bnd, s))
        for G in forms(i, free, bnd, s):
            for H in R:
                for o in BIN: yield (o, G, H)

# ---------- semantics: all structures with 2 things, one bit per (structure, values of a b x z y)
DIM = "abxzy"; NE = 2 ** len(DIM); MODELS = list(itertools.product(range(16), range(4), range(2))); N = NE * len(MODELS)
FULL = (1 << N) - 1
def mask(pred):
    out = 0
    for m, (r, p, s) in enumerate(MODELS):
        for e in range(NE):
            if pred(r, p, s, {d: e >> i & 1 for i, d in enumerate(DIM)}): out |= 1 << (m * NE + e)
    return out
LOW = {d: mask(lambda r, p, s, e, d=d: e[d] == 0) for d in DIM}
AM = {}
def ev(F):
    k = F[0]
    if k == "p":
        if F not in AM:
            AM[F] = mask(lambda r, p, s, e: (s if F[1] == "S" else p >> e[F[2][0]] & 1 if F[1] == "P"
                                             else r >> (2 * e[F[2][0]] + e[F[2][1]]) & 1))
        return AM[F]
    if k == "not": return FULL ^ ev(F[1])
    if k in BIN:
        g, h = ev(F[1]), ev(F[2])
        return g | h if k == "or" else g & h if k == "and" else (FULL ^ g) | h
    g = ev(F[2]); d = 1 << DIM.index(F[1]); lo = LOW[F[1]]
    a, b = g & lo, (g >> d) & lo
    t = a & b if k == "A" else a | b
    return t | (t << d)
BASE = sum(1 << (m * NE) for m in range(len(MODELS)))
def holds(F):
    """bit m*NE set iff F is true in structure m under all values"""
    g = ev(F)
    for i in range(len(DIM)): g &= g >> (1 << i)
    return g & BASE

As = [at("S"), at("P", "a"), ("not", at("R", "a", "a")), ("A", "x", at("R", "x", "a")), ("E", "y", at("R", "a", "y")),
      ("A", "y", ("E", "x", at("R", "x", "y")))]
Bs = [B for n in (1, 2, 3, 4) for B in forms(n, ("a", "b"), ("x", "z")) if "b" in lets(B)]

t0 = time.time()
ok, cnt, used = True, 0, 0
for B in Bs:
    M = ("A", "y", sub(B, "b", "y")); E = ("E", "y", sub(B, "b", "y"))
    assert wf(M)
    for A in As:
        for prem, concl in ((("imp", A, B), ("imp", A, M)), (("imp", B, A), ("imp", E, A))):
            p = holds(prem); ok &= p & ~holds(concl) == 0; cnt += 1; used += bool(p)
J(1, ok, f"statement, both signs: all {len(Bs)} B(b) of up to 4 nodes x 6 A x all 2-element structures ({cnt} cases, {used} with premise true somewhere): premise true implies conclusion true")
bad1 = holds(("imp", at("P", "b"), at("P", "b"))) & ~holds(("imp", at("P", "b"), ("A", "y", at("P", "y"))))
bad2 = holds(("imp", at("S"), ("imp", at("R", "b", "b"), at("R", "b", "b")))) & ~holds(("imp", at("S"), ("A", "y", ("imp", at("R", "b", "b"), at("R", "y", "b")))))
J(2, bool(bad1) and bool(bad2), "the same test does fail when b also stands in A, or elsewhere in B (so J01 can fail)")

# ---------- the derivation, rules as answer.md states them
class No(Exception): pass
def need(c):
    if not c: raise No()
def ren(F, path, v, w):
    """rename the quantifier at path (a tuple of indices) from v to w"""
    if not path:
        need(F[0] in Q and F[1] == v and w in BOUND and w not in lets(F[2]))
        return (F[0], w, sub(F[2], v, w))
    i = path[0]
    return F[:i] + (ren(F[i], path[1:], v, w),) + F[i + 1:]
def post(F, v, p=()):
    """quantifiers binding v, inner before outer (the order of Lemma 2)"""
    if F[0] == "p": return
    if F[0] == "not": yield from post(F[1], v, p + (1,)); return
    for i in (1, 2) if F[0] in BIN else (2,): yield from post(F[i], v, p + (i,))
    if F[0] in Q and F[1] == v: yield p
def lemma2(F, p, s, t):
    """rename s into t everywhere in the part of F at path p"""
    part = F
    for i in p: part = part[i]
    for q in list(post(part, s)):
        F = ren(F, p + q, s, t); need(wf(F))
    return F
def derive(A, B, u, v, dual):
    F = ("imp", B, A) if dual else ("imp", A, B); side = 1 if dual else 2
    def putf(s, t):
        nonlocal F
        F = sub(F, s, t); need(wf(F))
    c = None
    if u != "a" and "a" in lets(F):
        c = next(t for t in FREE if t not in lets(F) | {u, "a"}); putf("a", c)          # step 1
    if u != "a": putf(u, "a")                                                           # step 2
    if v != "x": F = lemma2(F, (side,), "x", v)                                         # step 3
    X, Y = (F[2], F[1]) if dual else (F[1], F[2])
    need("a" not in lets(X) and "x" not in lets(Y))                                     # step 4
    new = ("E" if dual else "A", "x", sub(Y, "a", "x"))
    F = ("imp", new, X) if dual else ("imp", X, new); need(wf(F))
    if c: putf(c, "a")                                                                  # step 5
    if v != "x":                                                                        # step 6
        z = next(t for t in BOUND if t not in lets(F[side]) | {v, "x"})
        F = ren(F, (side,), "x", z); need(wf(F))
        F = lemma2(F, (side,), v, "x")
        F = ren(F, (side,), z, v); need(wf(F))
    return F
def goal(A, B, u, v, dual):
    M = sub(B, u, v)
    return ("imp", ("E", v, M), A) if dual else ("imp", A, ("A", v, M))
ok, cnt, nested = True, 0, 0
A2 = [at("S"), at("R", "a", "a"), ("A", "x", at("R", "x", "a")), ("E", "y", ("A", "x", at("R", "x", "y"))), at("R", "c", "d")]
for k, B0 in enumerate(Bs):
    nested += B0[0] in Q and B0[2][0] == "A"
    for u, v in (("b", "y"), ("b", "x"), ("a", "y"), ("c", "w"), ("e", "z")):
        B = B0 if u == "b" else sub(sub(B0, "b", "k"), "k", u) if u != "a" else sub(B0, "b", "a")
        if v in lets(B): continue
        A = A2[(k + ord(u)) % len(A2)]
        if u in lets(A): A = at("S")
        for dual in (False, True):
            if not (wf(goal(A, B, u, v, dual)) and wf(("imp", A, B))): continue
            cnt += 1
            try: ok &= derive(A, B, u, v, dual) == goal(A, B, u, v, dual)
            except No: ok = False
J(3, ok, f"steps 1-6 reach exactly the goal with every line legal: {cnt} cases, five pairs (u,v), both signs, inner all-quantifiers included ({nested} B of the shape Q(all ...))")

# ---------- Lemma 2 on every small formula without y, both directions
Fs = [F for n in (1, 2, 3, 4) for F in forms(n, ("a",), ("x", "z"))]
ok = True
for F in Fs:
    try:
        G = lemma2(("not", F), (1,), "x", "y")
        ok &= G == ("not", sub(F, "x", "y")) and lemma2(G, (1,), "y", "x") == ("not", F)
    except No: ok = False
J(4, ok, f"Lemma 2 (inner first) on all {len(Fs)} formulas of up to 4 nodes without y, x to y and back: every intermediate line is a formula")

# ---------- Lemma 1, strengthened to single places, which its proof needs for G(e)
def places(F, s=()):
    if F[0] == "p":
        for i, t in enumerate(F[2]):
            if t in FREE:
                for w in FREE[:3]: yield ("p", F[1], F[2][:i] + (w,) + F[2][i + 1:])
    elif F[0] in BIN:
        for G in places(F[1]): yield (F[0], G, F[2])
        for G in places(F[2]): yield (F[0], F[1], G)
    else:
        for G in places(F[-1]): yield F[:-1] + (G,)
J(5, all(wf(G) for F in Fs for G in places(F)), "a single free occurrence replaced by another free letter keeps a formula (all formulas of J04)")

# ---------- hypothesis 'y not in B' and the degenerate choice c = b
B = ("E", "y", at("R", "y", "b"))
J(6, not wf(goal(at("S"), B, "b", "y", False)), "with y in B(b) the conclusion is no formula")
F = ("imp", at("P", "a"), at("S"))                       # b does not occur at all
G = sub(sub(F, "a", "b"), "b", "a")
J(7, "a" in lets(G[1]), "c must be chosen different from b: if b does not occur and c := b is taken, step 2 brings a back into A (answer.md only says 'new')")

# ---------- what the first reader's K03 enumerates
src = open(os.path.join(HERE, "..", "proof", "checks", "run_all.py")).read()
fn = next(n for n in ast.parse(src).body if isinstance(n, ast.FunctionDef) and n.name == "forms")
ns = {"QUANT": ("all", "ex"), "AT": lambda P, *t: ("at", P, t)}
exec(compile(ast.Module([fn], []), "k03", "exec"), ns)
K = list(ns["forms"](2, 0, (), ("a", "b"), ("x", "z")))
inner = {f[2][0] for f in K}
J(8, inner == {"ex"}, f"K03 is not 'every B(b)': of its {len(K)} two-quantifier formulas the inner sign is always {sorted(inner)}, never 'all'; connectives only or, not")

# ---------- the unproved half of K12: the quantifier axioms stay true when every (y)F is read as false
def N_(F):
    if F[0] == "p": return F
    if F[0] == "not": return ("not", N_(F[1]))
    if F[0] in BIN: return (F[0], N_(F[1]), N_(F[2]))
    if F[:2] == ("A", "y"): return ("and", at("S"), ("not", at("S")))
    return (F[0], F[1], N_(F[2]))
ok, cnt = True, 0
for G in forms(3, ("a", "b"), ("y", "z")):
    for ax in (("imp", ("A", "x", sub(G, "b", "x")), sub(G, "b", "a")), ("imp", sub(G, "b", "a"), ("E", "x", sub(G, "b", "x")))):
        if wf(ax): ok &= holds(N_(ax)) == BASE; cnt += 1
J(9, ok and holds(N_(("imp", at("S"), ("A", "y", ("or", at("P", "y"), ("not", at("P", "y"))))))) != BASE,
  f"{cnt} instances of the two quantifier axioms stay valid under that reading, the conclusion S -> (y)(P(y) or not P(y)) does not")
print(f"time {time.time() - t0:.0f}s")
