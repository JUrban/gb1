"""Referee's own checks. Formulas are flat token tuples in prefix notation, not trees:
'~' F | '&' F G | 'v' F G | '>' F G | ('A',x) F | ('E',x) F | ('S',) | ('P',s) | ('R',s,t).
Nothing is imported from the first reader's programs."""
import sys, random, itertools
FREE = set("abcde"); BD = set("xyzw") | {"n"}          # 'n' = a new bound letter
bad = 0
def J(n, ok, txt):
    global bad; bad += not ok
    print(f"J{n:02d} {'PASS' if ok else 'FAIL'} {txt}")
def end(F, i):
    """index after the formula starting at i"""
    need = 1
    while need:
        t = F[i]; need += (1 if t in ("&", "v", ">") else 0 if t == "~" or t[0] in "AE" else -1); i += 1
    return i
def isq(t): return t[0] in "AE"
def formula(F):
    """63 r21: every bound letter stands in the scope of exactly one quantifier with that letter"""
    if end(F, 0) != len(F): return False
    cover = [[] for _ in F]
    for i, t in enumerate(F):
        if isq(t):
            for j in range(i + 1, end(F, i)): cover[j].append(t[1])
    for t, c in zip(F, cover):
        if len(set(c)) != len(c): return False
        if isq(t):
            if t[1] in c: return False
        elif any(s in BD and s not in c for s in t[1:]): return False
    return True
def sub(F, s, t): return tuple(k if len(k) == 1 else (k[0],) + tuple(t if l == s else l for l in k[1:]) for k in F)
def lets(F): return {l for k in F for l in k[1:]}
class No(Exception): pass
def ck(c):
    if not c: raise No
def r_sub(F, s, t): ck(s in FREE and t in FREE); G = sub(F, s, t); ck(formula(G)); return G
def r_ren(F, i, w):
    ck(isq(F[i]) and w in BD); e = end(F, i); v = F[i][1]; ck(w not in lets(F[i+1:e]))
    G = F[:i] + ((F[i][0], w),) + sub(F[i+1:e], v, w) + F[e:]; ck(formula(G)); return G
def split(F): ck(F[0] == ">"); m = end(F, 1); return F[1:m], F[m:]
def r_sch(F, dual):
    L, R = split(F); B, A = (L, R) if dual else (R, L)
    ck("a" not in lets(A) and "x" not in lets(B)); Q = (("E" if dual else "A", "x"),) + sub(B, "a", "x")
    G = (">",) + (Q + A if dual else A + Q); ck(formula(G)); return G
def side(F, dual):
    m = end(F, 1); return (1, m) if dual else (m, len(F))
def ren_all(F, dual, s, t, rnd=None):
    """rename every quantifier with s in the B-side, one at a time, in random order"""
    while True:
        lo, hi = side(F, dual); q = [i for i in range(lo, hi) if isq(F[i]) and F[i][1] == s]
        if not q: return F
        F = r_ren(F, rnd.choice(q) if rnd else q[0], t)
def theorem(A, B, u, v, dual, rnd=None):
    """steps 1-6 of answer.md; asserts at every step what the text says there"""
    mk = lambda X, Y: (">",) + (Y + X if dual else X + Y)
    F = mk(A, B); c = None
    if u != "a":
        if "a" in lets(F):
            c = min(FREE - lets(F) - {"a", u}); F = r_sub(F, "a", c)
        ck("a" not in lets(F))                                            # 1: a occurs nowhere
        F = r_sub(F, u, "a")
    L, R = split(F); As = R if dual else L; Bs = L if dual else R
    ck("a" not in lets(As))                                               # 2
    mark = [(i, j) for i, k in enumerate(B) for j, l in enumerate(k) if j and l == u]
    ck(mark == [(i, j) for i, k in enumerate(Bs) for j, l in enumerate(k) if j and l == "a"])
    if v != "x":
        ck(v not in lets(Bs)); F = ren_all(F, dual, "x", v, rnd)          # 3
        L, R = split(F); ck((R if dual else L) == As); ck("x" not in lets(L if dual else R))
    F = r_sch(F, dual)                                                    # 4
    if c: F = r_sub(F, c, "a")                                            # 5
    Q = (("E" if dual else "A", "x"),)
    ck(F == mk(A, Q + sub(sub(B, "x", v) if v != "x" else B, u, "x")))
    if v != "x":                                                          # 6
        F = r_ren(F, side(F, dual)[0], "n"); F = ren_all(F, dual, v, "x", rnd); F = r_ren(F, side(F, dual)[0], v)
    return F == mk(A, ((Q[0][0], v),) + sub(B, u, v))
def forms(q, k, ins, fr, bd):
    """ALL formulas with q quantifiers and k connectives from ~ & v >, atoms P(s), R(s,t)"""
    if q == k == 0:
        L = tuple(fr) + ins
        yield from ((("P", s),) for s in L); yield from ((("R", s, t),) for s in L for t in L)
    if q:
        for v in bd:
            if v not in ins:
                for f in forms(q-1, k, ins+(v,), fr, bd): yield (("A", v),)+f; yield (("E", v),)+f
    if k:
        for f in forms(q, k-1, ins, fr, bd): yield ("~",)+f
        for i in range(q+1):
            for j in range(k):
                R = list(forms(q-i, k-1-j, ins, fr, bd))
                for f in forms(i, j, ins, fr, bd):
                    for g in R:
                        for o in "&v>": yield (o,)+f+g
def run(*a):
    try: return theorem(*a)
    except No: return False
As = [(("S",),), (("P", "a"),), (("E", "y"), ("R", "c", "y")), (("A", "x"), ("E", "y"), ("R", "x", "y"))]
n = 0; ok = True
for q, k in ((0,0),(1,0),(2,0),(0,1),(1,1)):
    for B in forms(q, k, (), "ab", "xz"):
        if "b" in lets(B):
            for A in As:
                for d in (0, 1): ok &= run(A, B, "b", "y", d); n += 1
J(1, ok, f"statement, exhaustive: all B over a,b,x,z with up to 2 quantifiers or 1+1 (both quantifiers, ~ & v ->), 4 A, both schemata: {n} derivations, every intermediate claim asserted")
r = random.Random(17)
def rf(d, fr, bd, ins=()):
    x = r.random()
    if d == 0 or x < .15:
        L = list(fr) + 2*list(ins); return (("R", r.choice(L), r.choice(L)),) if x < .5 or d == 0 else (("P", r.choice(L)),)
    o = [v for v in bd if v not in ins]
    if x < .6 and o: v = r.choice(o); return ((r.choice("AE"), v),) + rf(d-1, fr, bd, ins+(v,))
    if x < .67: return ("~",) + rf(d-1, fr, bd, ins)
    return (r.choice("&v>"),) + rf(d-1, fr, bd, ins) + rf(d-1, fr, bd, ins)
ok = True; n = 0
for u in "abcd":
    for v in "xyzw":
        for _ in range(250):
            A = rf(4, [t for t in "abcd" if t != u], "xyzw"); B = rf(5, "abcd", [t for t in "xyzw" if t != v])
            ok &= formula(A) and formula(B) and run(A, B, u, v, r.randrange(2), r); n += 1
J(2, ok, f"other letters: u in a,b,c,d and v in x,y,z,w (16 cases), {n} random pairs, renamings in random order")
ok = True; n = 0
for q, k in ((0,0),(1,0),(2,0),(3,0),(1,1),(2,1)):
    for F in forms(q, k, (), "a", "xzw" if k == 0 else "xz"):
        G = F; n += 1
        try:
            while True:
                p = [i for i, t in enumerate(G) if isq(t) and t[1] == "x"]
                if not p: break
                G = r_ren(G, r.choice(p), "y")
        except No: ok = False
        ok &= G == sub(F, "x", "y")
J(3, ok, f"Lemma 2, exhaustive on {n} formulas (up to 3 quantifiers, or 2 and one connective): legal, through formulas, ends at F[x->y]")
ok = True; n = 0
for q, k in ((0,0),(1,0),(2,0),(1,1)):
    for F in forms(q, k, (), "abc", "xz"):
        G = sub(F, "a", "b"); n += 1; ok &= formula(F) and formula(G) and [t[1] for t in F if isq(t)] == [t[1] for t in G if isq(t)]
J(4, ok, f"Lemma 1 on {n} formulas, t also already present in F")
# semantics
def ev(F, M, e, i=0):
    t = F[i]
    if t == "~": x, j = ev(F, M, e, i+1); return (not x), j
    if t in ("&", "v", ">"):
        x, j = ev(F, M, e, i+1); y, j = ev(F, M, e, j)
        return ((x and y) if t == "&" else (x or y) if t == "v" else (not x or y)), j
    if isq(t):
        vs = [ev(F, M, {**e, t[1]: d}, i+1) for d in range(M[0])]
        return (all if t[0] == "A" else any)(x for x, _ in vs), vs[0][1]
    return (tuple(e[s] for s in t[1:]) in M[1][t[0]]), i+1
def models(m):
    for p in range(2**m):
        for q in range(2**(m*m)):
            for s in ([], [()]):
                yield m, {"S": s, "P": [(i,) for i in range(m) if p >> i & 1], "R": [(i, j) for i in range(m) for j in range(m) if q >> (i*m+j) & 1]}
MS = list(models(1)) + list(models(2))
def true(F, M):
    fr = sorted(lets(F) & FREE); return all(ev(F, M, dict(zip(fr, a)))[0] for a in itertools.product(range(M[0]), repeat=len(fr)))
ok = True; n = used = 0
for _ in range(700):
    A = rf(2, "ac", "xyz"); B = rf(3, "abc", "xz"); d = r.randrange(2)
    F = (">",) + (B+A if d else A+B); Q = (("E" if d else "A", "y"),) + sub(B, "b", "y"); G = (">",) + (Q+A if d else A+Q)
    for M in MS:
        n += 1
        if true(F, M): used += 1; ok &= true(G, M)
J(5, ok, f"meaning: 700 random pairs in all {len(MS)} structures of 1 and 2 things: premise true in {used} of {n} cases, conclusion true in each of these")
def valid(F): return all(true(F, M) for M in MS)
P = lambda s: (("P", s),)
c1 = (">",)+P("b")+P("b"); g1 = (">",)+P("b")+(("A", "y"),)+P("y")
E = (">",)+(("R", "b", "b"),)+(("R", "b", "b"),); g2 = (("A", "y"), ">", ("R", "b", "b"), ("R", "y", "b"))
J(6, valid(c1) and not valid(g1) and valid(E) and not valid(g2), "hypothesis on b needed on both counts: premise valid, conclusion refuted")
J(7, not formula((("A", "y"), ("E", "y"), ("R", "y", "y"))), "hypothesis on y needed: y in B(b) gives a doubly bound y, no formula")
F = (">",) + P("a") + ("v",) + P("a") + P("b"); G = r_sub(F, "b", "a")
J(8, valid(F) and "a" in lets(split(G)[0]) and not valid((">",)+P("a")+(("A", "x"), "v")+P("x")+P("x")),
  "step 2, 'as b stood only at the argument place, so does a', needs step 1 (a occurs nowhere) as well: without it P(a)->P(a)vP(b) breaks it")
full = [B for q, k in ((0,0),(1,0),(2,0),(0,1),(1,1)) for B in forms(q, k, (), "ab", "xz") if "b" in lets(B)]
small = [B for B in full if "&" not in B and ">" not in B and not (len(B) > 2 and isq(B[0]) and isq(B[1]) and B[1][0] == "A")]
J(9, len(small)*6 == 6336 and len(full) > len(small),
  f"K03's 6336 = 6 x {len(small)} counts only ~, v and inner (Ex); within its bounds there are {len(full)} such B, all covered by J01")
sys.exit(bad > 0)
