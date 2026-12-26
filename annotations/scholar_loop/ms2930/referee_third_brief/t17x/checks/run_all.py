"""The referee's own checks.  Nothing is imported from proof/.
Formula: 'P(b)' = ('P','b'), 'R(b,x)' = ('R','b','x'), 'S' = ('S',); ('~',F); ('>','&','|' ,F,G); ('A'/'E',v,F).
Capital letters P,R,S are predicates; free letters a-e, bound letters u,w,x,y,z."""
import os, sys, random, itertools
HERE = os.path.dirname(os.path.abspath(__file__))
FR, BD = set("abcde"), set("uwxyz")
res = []
def J(ok, txt):
    res.append(ok); print(f"J{len(res):02d} {'PASS' if ok else 'FAIL'} {txt}")

def lets(F):
    if F[0] in "PRS": return set(F[1:])
    if F[0] == "~": return lets(F[1])
    if F[0] in "AE": return {F[1]} | lets(F[2])
    return lets(F[1]) | lets(F[2])
def sub(F, s, t):
    """every s becomes t, also behind quantifiers"""
    if F[0] in "PRS": return (F[0],) + tuple(t if l == s else l for l in F[1:])
    if F[0] == "~": return ("~", sub(F[1], s, t))
    if F[0] in "AE": return (F[0], t if F[1] == s else F[1], sub(F[2], s, t))
    return (F[0], sub(F[1], s, t), sub(F[2], s, t))
def isf(F):
    """63 r21 literally: Qv G is a formula if G with a new free letter for v is one and does not contain v"""
    if F[0] in "PRS": return set(F[1:]) <= FR | {"#"}
    if F[0] == "~": return isf(F[1])
    if F[0] in "AE":
        if F[1] not in BD: return False
        def free_put(G, v):            # v replaced only where not bound again
            if G[0] in "PRS": return (G[0],) + tuple("#" if l == v else l for l in G[1:])
            if G[0] == "~": return ("~", free_put(G[1], v))
            if G[0] in "AE": return G if G[1] == v else (G[0], G[1], free_put(G[2], v))
            return (G[0], free_put(G[1], v), free_put(G[2], v))
        G = free_put(F[2], F[1]); return F[1] not in lets(G) and isf(G)
    return isf(F[1]) and isf(F[2])
def rens(F, s, t):
    """all results of ONE legal renaming of ONE quantifier Qs to Qt (59 r04-r05), anywhere in F"""
    out = []
    if F[0] in "PRS": return out
    if F[0] == "~": return [("~", G) for G in rens(F[1], s, t)]
    if F[0] in "AE":
        if F[1] == s and t not in lets(F[2]): out.append((F[0], t, sub(F[2], s, t)))
        return out + [(F[0], F[1], G) for G in rens(F[2], s, t)]
    return [(F[0], G, F[2]) for G in rens(F[1], s, t)] + [(F[0], F[1], G) for G in rens(F[2], s, t)]
def exhaust(F, s, t):
    """rename Qs to Qt until none is left; None if an s remains or a non-formula turns up"""
    while True:
        L = rens(F, s, t)
        if not L: return None if s in lets(F) else F
        F = L[-1]
        if not isf(F): return None

def derive(A, B, dual):
    """steps 1-6 for b, y; None as soon as a step is not allowed"""
    mk = lambda A, B: (">", B, A) if dual else (">", A, B)
    if not (isf(A) and isf(B)): return None
    c = None
    if "a" in lets(A) | lets(B):                                              # 1
        c = next(l for l in "cde" if l not in lets(A) | lets(B)); A, B = sub(A, "a", c), sub(B, "a", c)
    A, B = sub(A, "b", "a"), sub(B, "b", "a")                                 # 2
    if "a" in lets(A): return None
    B = exhaust(B, "x", "y")                                                  # 3
    if B is None or "x" in lets(B): return None
    B = ("E" if dual else "A", "x", sub(B, "a", "x"))                         # 4
    if not isf(mk(A, B)): return None
    if c:                                                                     # 5
        if "a" in lets(A) | lets(B): return None
        A, B = sub(A, c, "a"), sub(B, c, "a")
    if "z" in lets(B): return None                                            # 6
    B = (B[0], "z", sub(B[2], "x", "z"))
    if not isf(B): return None
    B = exhaust(B, "y", "x")
    if B is None or "y" in lets(B): return None
    B = (B[0], "y", sub(B[2], "z", "y"))
    return mk(A, B) if isf(mk(A, B)) else None

def val(F, n, P, R, S, e):
    k = F[0]
    if k == "S": return S
    if k == "P": return P[e[F[1]]]
    if k == "R": return R[e[F[1]] * n + e[F[2]]]
    if k == "~": return not val(F[1], n, P, R, S, e)
    if k in "AE": return (all if k == "A" else any)(val(F[2], n, P, R, S, {**e, F[1]: i}) for i in range(n))
    p = val(F[1], n, P, R, S, e); q = val(F[2], n, P, R, S, e)
    return (not p or q) if k == ">" else (p and q) if k == "&" else (p or q)
STR = [(n, P, R, S) for n in (1, 2) for P in itertools.product((0, 1), repeat=n) for R in itertools.product((0, 1), repeat=n * n) for S in (0, 1)]
def holds(F, st):
    L = sorted(lets(F) & FR)
    return all(val(F, *st, dict(zip(L, v))) for v in itertools.product(range(st[0]), repeat=len(L)))
def preserved(F, G, S=STR): return all(holds(G, s) for s in S if holds(F, s))

def small(q, k, inside, free, bd):
    """ALL formulas with exactly q quantifiers and k connectives, both quantifiers at every depth, ~ > & |"""
    if q == k == 0:
        L = free + inside
        yield from (("P", s) for s in L); yield from (("R", s, t) for s in L for t in L)
    if q:
        for v in bd:
            if v not in inside:
                for G in small(q - 1, k, inside + (v,), free, bd):
                    yield ("A", v, G); yield ("E", v, G)
    if k:
        for G in small(q, k - 1, inside, free, bd): yield ("~", G)
        for i in range(q + 1):
            for j in range(k):
                R = list(small(q - i, k - 1 - j, inside, free, bd))
                for G in small(i, j, inside, free, bd):
                    for H in R:
                        for o in ">&|": yield (o, G, H)
def goal(A, B, dual):
    M = sub(B, "b", "y"); return (">", ("E", "y", M), A) if dual else (">", A, ("A", "y", M))

AS = [("S",), ("P", "a"), ("P", "c"), ("A", "x", ("R", "x", "a")), ("E", "y", ("R", "a", "y")), ("A", "z", ("E", "x", ("R", "x", "z")))]
SH = ((0, 0), (1, 0), (2, 0), (0, 1), (1, 1))
Bs = [B for q, k in SH for B in small(q, k, (), ("a", "b"), ("x", "w")) if "b" in lets(B)]
n = 0; ok = True
for B in Bs:
    for A in AS:
        for d in (False, True): ok &= derive(A, B, d) == goal(A, B, d); n += 1
J(ok, f"steps 1-6, own rule engine: all {len(Bs)} B(b) up to (2 quantifiers,0),(1,1) with both quantifiers nested and ~ > & |, six A, both schemata: {n} derivations end in the goal")

rnd = random.Random(1762); ok = True; n = 0
pool = rnd.sample(Bs, 700)
for B in pool:
    A = rnd.choice(AS)
    for d in (False, True):
        ok &= preserved((">", B, A) if d else (">", A, B), goal(A, B, d)); n += 1
J(ok, f"the statement itself by meaning: {n} sampled premises, in each of the {len(STR)} structures with 1-2 things: where the premise holds for all values, the conclusion does")

def rg(d, free, bd, inside=()):
    r = rnd.random()
    if d == 0 or r < .1:
        L = free + inside * 2
        return ("P", rnd.choice(L)) if rnd.random() < .3 else ("R", rnd.choice(L), rnd.choice(L))
    o = [v for v in bd if v not in inside]
    if r < .6 and o:
        v = rnd.choice(o); return (rnd.choice("AE"), v, rg(d - 1, free, bd, inside + (v,)))
    if r < .68: return ("~", rg(d - 1, free, bd, inside))
    return (rnd.choice(">&|"), rg(d - 1, free, bd, inside), rg(d - 1, free, bd, inside))
ok = True; n = hx = 0
for _ in range(4000):
    A, B = rg(4, tuple("acd"), tuple("xyw")), rg(5, tuple("abd"), tuple("xwu"))
    for d in (False, True): ok &= derive(A, B, d) == goal(A, B, d); n += 1
    hx += "x" in lets(B)
J(ok, f"steps 1-6 on {n} random deep cases, x bound in B in {hx} of 4000, x and y allowed in A")

Fs = [F for q, k in SH + ((3, 0), (2, 1)) for F in small(q, k, (), ("a",), ("x", "w"))]
ok = True; mult = 0
for F in Fs:
    todo = {F}; ends = set(); seen = set()
    while todo:
        G = todo.pop(); seen.add(G); L = rens(G, "x", "y")
        ok &= isf(G); todo |= set(L) - seen
        if not L: ends.add(G)
    ok &= ends == {sub(F, "x", "y")}; mult += len(seen) > 2
J(ok, f"Lemma 2 on all {len(Fs)} formulas up to (2,1) with one free letter: EVERY order of legal renamings stays among formulas and ends in F[x->y] ({mult} with two or more x-quantifiers)")

ok = all(isf(sub(F, s, t)) and lets(sub(F, s, t)) & BD == lets(F) & BD for F in Bs for s in "ab" for t in "abc")
J(ok, f"Lemma 1 on {len(Bs)} formulas, six pairs of free letters")

P1 = (">", ("P", "b"), ("P", "b"))
J(preserved(("S",), ("S",)) and holds(P1, STR[-1]) and not preserved(P1, (">", ("P", "b"), ("A", "y", ("P", "y")))),
  "hypothesis on b, antecedent: P(b)->P(b) does not give P(b)->(y)P(y)")
R1 = (">", ("|", ("S",), ("~", ("S",))), ("|", ("P", "b"), ("~", ("P", "b"))))
J(preserved(R1, (">", R1[1], ("A", "y", ("|", ("P", "y"), ("~", ("P", "y")))))) and
  not preserved(R1, (">", R1[1], ("A", "y", ("|", ("P", "y"), ("~", ("P", "b")))))),
  "hypothesis on b, consequent: both places of P(b)|~P(b) marked: right; one place marked, b left at the other: false")

# step 2: 'a stood nowhere before' alone is not the whole reason; the hypothesis on b is used too
A, B = ("P", "b"), ("P", "b")
J("a" not in lets(A) | lets(B) and "a" in lets(sub(A, "b", "a")) and derive(A, B, False) is None and
  all("a" not in lets(sub(sub(X, "a", "e"), "b", "a")) for X in AS),
  "step 2 uses the hypothesis on b besides 'a nowhere': with b also in A, a would stand in A*; with the hypothesis it never does")

# step 6: only x and y available
F = ("A", "x", ("E", "y", ("R", "y", "x"))); reach = {F}; todo = [F]
while todo:
    G = todo.pop()
    for H in rens(G, "x", "y") + rens(G, "y", "x"):
        if H not in reach: reach.add(H); todo.append(H)
J(reach == {F}, "step 6 needs the third letter: from (x)(Ey)R(y,x) no renaming within {x,y} is legal at all")

src = open(os.path.join(HERE, "..", "proof", "checks", "run_all.py"), encoding="utf-8").read()
inner = [B for B in Bs if B[0] in "AE" and B[2][0] == "A"]; conn = [B for B in Bs if B[0] in ">&"]
J('QUANT if len(inside) < 1 else ("ex",)' in src and 'yield ("or", f, g)' in src and len(inner) > 0 and len(conn) > 0,
  f"K03 is not complete as announced: its generator never nests an all-sign and knows only 'not' and 'or'; J01 supplies them ({len(inner)} B with an inner all-sign, {len(conn)} with -> or & outermost)")
print(f"{sum(res)} of {len(res)} pass"); sys.exit(not all(res))
