"""Computations for cross.tsv.  Written for this folder; where a function of a unit is used this is said (X03, X06)."""
import sys, itertools as it
sys.path.insert(0, "tools"); sys.path.insert(1, "units/c06/checks")
import logic
from logic import *
X = {}
def x(n):
    def d(f): X[n] = f; return f
    return d
pr = it.product
AX = {"I1": "A->(B->A)", "I2": "(A->(A->B))->(A->B)", "I3": "(A->(B->C))->(B->(A->C))", "I4": "(B->C)->((A->B)->(A->C))",
 "II1": "A&B->A", "II2": "A&B->B", "II3": "(A->B)->((A->C)->(A->B&C))", "III1": "A->(A|B)", "III2": "B->(A|B)",
 "III3": "(B->A)->((C->A)->((B|C)->A))", "IV1": "(A<->B)->(A->B)", "IV2": "(A<->B)->(B->A)", "IV3": "(A->B)->((B->A)->(A<->B))",
 "V1": "(A->B)->(~B->~A)", "V2": "(A->~A)->~A", "V2b": "A->~~A", "V3": "~~A->A"}
# ---- condensed detachment, my own (independent of c06's kernel)
cnt = [0]
def ren(t, m):
    if t[0] == "var":
        if t[1] not in m: cnt[0] += 1; m[t[1]] = ("var", f"v{cnt[0]}")
        return m[t[1]]
    return (t[0],) + tuple(ren(u, m) for u in t[1:])
def wk(t, s):
    while t[0] == "var" and t[1] in s: t = s[t[1]]
    return t
def res(t, s):
    t = wk(t, s); return t if t[0] == "var" else (t[0],) + tuple(res(u, s) for u in t[1:])
def uni(a, b, s):
    a, b = wk(a, s), wk(b, s)
    if a == b: return True
    if a[0] == "var":
        def occ(t):
            t = wk(t, s); return t == a if t[0] == "var" else any(map(occ, t[1:]))
        if occ(b): return False
        s[a[1]] = b; return True
    if b[0] == "var": return uni(b, a, s)
    return a[0] == b[0] and all(uni(p, q, s) for p, q in zip(a[1:], b[1:]))
def D(f, a):
    f, a = ren(f, {}), ren(a, {}); s = {}; cnt[0] += 1; r = ("var", f"v{cnt[0]}")
    if not uni(f, ("imp", a, r), s): raise ValueError("no detachment")
    return res(r, s)
def term(src, th):
    """application term 'I4 (I4 V3) x': one condensed detachment for each application"""
    t = src.replace("(", " ( ").replace(")", " ) ").split(); p = [0]
    def e():
        f = None
        while p[0] < len(t) and t[p[0]] != ")":
            if t[p[0]] == "(": p[0] += 1; a = e(); p[0] += 1
            else: a = th[t[p[0]]]; p[0] += 1
            f = a if f is None else D(f, a)
        return f
    return e()
def derive(base, steps):
    th = {k: parse(AX.get(k, k)) for k in base} if not isinstance(base, dict) else {k: parse(v) for k, v in base.items()}
    for n, f, src in steps:
        if instance_of(parse(f), term(src, th)) is None: return False, n
        th[n] = parse(f)
    return True, len(steps)
def sound(tab, des, vals, fs): return all(matrix_taut(f, tab, des, vals) is None for f in fs)

@x("X01")
def _():
    typed = "(B->C)->((A->C)->(B->C))"; inst = instance_of(parse(typed), parse(AX["I1"])) is not None
    typ = parse(typed); found = None; F = {k: parse(AX[k]) for k in ("I1", "I2", "I3", "I4")}
    for n in (3, 4):                                # value n-1 distinguished; x->x = x->top = top, top->y = y
        V = range(n); t_ = n - 1; free = [(p, q) for p in V for q in V if p != t_ and q != t_ and p != q]
        for t in pr(V, repeat=len(free)) if n == 3 else pr((0, 1, 3), repeat=len(free)):
            m = {(p, p): t_ for p in V}; m.update({(p, t_): t_ for p in V}); m.update({(t_, q): q for q in V if q != t_}); m.update(zip(free, t))
            i = lambda p, q: m[p, q]
            if any(i(p, i(p, q)) != i(p, q) and i(i(p, i(p, q)), i(p, q)) != t_ for p in V for q in V): continue
            if any(i(p, i(q, p)) != t_ for p in V for q in V): continue
            if any(i(i(p, i(q, r)), i(q, i(p, r))) != t_ for p in V for q in V for r in V): continue
            if any(i(i(q, r), i(i(p, q), i(p, r))) != t_ for p in V for q in V for r in V): found = (n, m); break
        if found: break
    return inst and found is not None, f"typed I 4 is an instance of I 1: {inst}; a table with 3 or 4 values keeps I 1, I 2, I 3 and the typed I 4 but not the chain formula: {found is not None}"
@x("X02")
def _():
    c = counter("(A->B)->((B->A)->(A<->C))"); return c is not None and taut(AX["IV3"]), f"typed IV 3 refuted by {c}; with B for C identical"
@x("X03")
def _():
    d3 = [("d", "A->~~A", "I4 V2 (I4 V1 I1)"), ("cm", "(~A->A)->A", "I4 V3 (I4 V2 V1)"), ("e", "A->(~A->B)", "I4 (I4 V3) (I4 V1 I1)"),
     ("r", "(~~A->B)->(A->B)", "I4 cm (I4 (I4 (e d)) (I4 V1 I4))"), ("m1", "A->((~B->~A)->(~B->B))", "I4 I4 e"),
     ("m2", "A->((~B->~A)->B)", "I4 (I4 cm) m1"), ("m3", "((~B->~A)->B)->((A->B)->B)", "I4 cm (I4 (I4 (e V1)) (I4 V1 I4))"),
     ("mpp", "A->((A->B)->B)", "I4 m3 m2"), ("h", "B->((A->(B->C))->(A->C))", "I4 I4 mpp"),
     ("q", "(A->(B->C))->((B->((A->(B->C))->(A->C)))->(B->(A->C)))", "I4 I4 mpp"), ("I3x", AX["I3"], "I4 (mpp h) q"),
     # then I 2 with the derived I 3
     ("t1", "(A->B)->(A->(~B->~A))" if 0 else "(A->B)->(~B->~A)", "V1"), ("t2", "(A->(A->B))->(~B->(A->~A))", "I4 I3x (I4 V1)"),
     ("t3", "(A->(A->B))->(~B->~A)", "I4 (I4 V2) t2"), ("con", "(~B->~A)->(A->B)", "I4 (I4 V3) (I4 r V1)"), ("I2x", AX["I2"], "I4 con t3")]
    ok, n = derive(["I1", "I4", "V1", "V2", "V3"], d3); return ok, f"I 3 and then I 2 derived from I 1, I 4, V 1, V 2, V 3 by condensed detachment ({n}); so two axioms are dependent, not one"
H = (0, .5, 1)
def T29(neg=lambda a: 1 - a, second=0):
    return {"imp": {(a, b): max(b - a, second if second == 0 else b) for a in H for b in H}, "and": {(a, b): max(a, b) for a in H for b in H},
            "or": {(a, b): min(a, b) for a in H for b in H}, "iff": {(a, b): abs(a - b) for a in H for b in H}, "not": {a: neg(a) for a in H}}
@x("X04")
def _():
    T = T29(); bad = [k for k, f in AX.items() if matrix_taut(f, T, {0}, H) is not None]
    mp0 = all(b == 0 for a in H for b in H if a == 0 and T["imp"][a, b] == 0)
    return bad == ["I2", "V2"] and mp0, f"values 0, 1/2, 1 with not-A = 1-A: only {bad} are not always 0; so with A->~~A for V 2 the formula I 2 is independent, with (A->~A)->~A the table is no model"
@x("X05")
def _():
    good = [k for k in list(AX)[:13] if matrix_taut(AX[k], T29(), {0}, H) is not None]
    typ = matrix_taut("A->A", T29(second=1), {0}, H); return good == ["I2"] and typ is not None, f"max(B-A,0): of I-IV only {good} fails (p. 29 and p. 30 agree); typed max(B-A,B): A->A has the value of {typ}"
@x("X06")
def _():
    import deriv
    T = deriv.kalmar(deriv.classical_neg(deriv.ks_from_I(deriv.ax(*[k for k in deriv.AX if k != "V2b"])), "V"), "~&|<")
    tests = [AX["V2b"], "((A->B)->A)->A", "A|~A", "(A|B)&(A|C)<->(A|(B&C))", "(A<->B)<->(~A<->~B)", "~(A&B)<->(~A|~B)"]; ok = []
    for s in tests: ok.append(bool(deriv.prove_taut(T, s)))
    return all(ok), f"c06's step lemmas for all five signs derived again from I-V (its functions run here); {len(ok)} further identical formulas derived"
def orfirst(s, on):
    old = logic.OR_FIRST; logic.OR_FIRST = on
    try: return parse(s)
    finally: logic.OR_FIRST = old
@x("X07")
def _():
    a = "(A1&B1) | (A2&B2) & (A1&~B1) | (A2&~B2) -> A1&A2"
    tr = parse("(((A1&B1)|(A2&B2)) & ((A1&~B1)|(A2&~B2))) -> (A1&A2)")
    b = "~A | D & ~B | D & A | B -> D"
    c = "A(x) | B(x) & A(y) | B(y) -> ex z. F(x,y,z)"; so = "~(A(u) & B(u))"
    r = [orfirst(a, m) == tr for m in (0, 1)]; s = [taut(orfirst(b, m)) for m in (0, 1)]
    fa = lambda m: satisfiable_upto(("and", ("and", ("all", "x", ("all", "y", orfirst(c, m))), parse("all x. all y. all z. (F(x,y,z) -> (A(x)|B(x)) & (A(y)|B(y)))")), parse("ex x. (A(x) & ~B(x)) & ex y. (~A(y) & ~B(y))")), 2)
    t = [fa(m) is not None for m in (0, 1)]
    return r == [False, True] and s == [False, True] and not t[0], f"p. 84 r15 is the transform with 'and' first / 'or' first: {r}; p. 14 kind of row identical: {s}; p. 109 r18 compatible with r17 where a thing is of neither sort: {t}"
F86 = "((all x. ~A(x,x)) & all x. all y. all z. (A(x,y) & A(y,z) -> A(x,z))) -> ex x. all y. ~A(x,y)"
@x("X08")
def _():
    # derivable formulas hold in every finite domain; used on p. 71 for the two underivabilities
    a = counter_n("A(a) -> all x. A(x)", 2); b = counter_n("(all x. A(x)) <-> A(a)", 2)
    ok = all(valid_upto(f, 3) is None for f in ("(all x. A(x)) -> A(a)", "A(a) -> ex x. A(x)"))
    s1 = "(P -> B(a))"; schema = valid_rule()
    return a and b and ok and schema, "both axioms hold on 1-3 things, both schemata keep truth on 1-3 things (all interpretations of one-place letters); A(a)->(x)A(x) and (x)A(x)~A(a) fail on two things"
def counter_n(f, n): return valid_upto(f, n) is not None
def valid_rule():
    for n in (1, 2, 3):
        for P in (0, 1):
            for B in pr((0, 1), repeat=n):
                if all((not P) or b for b in B) and not ((not P) or all(B)): return False
                if all((not b) or P for b in B) and not ((not any(B)) or P): return False
    return True
@x("X09")
def _():
    v = valid_upto(F86, 3); return v is None, "formula of pp. 86-88 (p. 85 is held back) has no countermodel up to 3 things; its negation with bound relation is D1 of p. 120 r09-r11 and p. 124 r10, member by member (irreflexive, transitive, (x)(Ey))"
def rels(n):
    P = list(pr(range(n), repeat=2))
    for bits in range(1 << (n * n)): yield {p for i, p in enumerate(P) if bits >> i & 1}
def tot(Y, n): return all(any((a, b) in Y for b in range(n)) for a in range(n))
def first(Y, n): return any(all((b, a) not in Y for b in range(n)) for a in range(n))
def trans(Y): return all((a, d) in Y for a, b in Y for c, d in Y if b == c)
def W(Y): return all((v, y) in Y for x_, u in Y for y, u2 in Y if u2 == u for v, x2 in Y if x2 == x_)
def inj(Y): return all(a == c for a, b in Y for c, d in Y if b == d)
def fun(Y): return all(b == d for a, b in Y for c, d in Y if a == c)
@x("X10")
def _():
    r = {}
    for n in (1, 2, 3, 4):
        T = w = 0
        for Y in rels(n):
            if len(Y) < n or not tot(Y, n) or not first(Y, n): continue
            T += trans(Y); w += W(Y)
        r[n] = (T, w)
    imp = all(W(Y) for Y in rels(3) if inj(Y)); weak = sum(1 for Y in rels(3) if W(Y) and not inj(Y))
    return [r[n] for n in (1, 2, 3, 4)] == [(0, 0), (2, 0), (33, 0), (804, 0)] and imp and weak > 0, f"models of p. 120 r13-r15 on 1-4 things (with transitivity, with W): {r}; one-one gives W on 3 things: {imp}, not conversely ({weak} relations)"
def reach(Y, a):
    s = {a}; ch = True
    while ch:
        m = {d for c, d in Y if c in s} - s; ch = bool(m); s |= m
    return s
@x("X11")
def _():
    out = []
    for n in (1, 2, 3, 4):
        full = noT = c125 = 0
        for Y in rels(n):
            if not fun(Y): continue
            ch = [a for a in range(n) if len(reach(Y, a)) == n]; c125 += bool(ch)
            st = [a for a in ch if all((b, a) not in Y for b in range(n))]
            if st and inj(Y): noT += 1; full += tot(Y, n)
        out.append((full, noT, c125))
    return all(o[0] == 0 and o[1] > 0 and o[2] > 0 for o in out), f"n = 1..4: relations for p. 121 r20-r22, the same without (x)(Ey), p. 125 r09: {out}; p. 121 has no finite model, p. 125 holds in every finite domain, and the first chain relation without totality is a special case of the second"
def cutdata(n):
    for Y in rels(n):
        if any((a, a) in Y for a in range(n)) or not trans(Y): continue
        yield Y
@x("X12")
def _():
    r7 = r6 = 0; bad = 0
    for n in (1, 2, 3):
        for Y in cutdata(n):
            con = all(a == b or (a, b) in Y or (b, a) in Y for a in range(n) for b in range(n))
            for C in pr((0, 1), repeat=n):
                B = [1 - c for c in C]
                if not any(B) or not any(C): continue
                six = all((a, b) in Y for a in range(n) for b in range(n) if B[a] and C[b])
                sev = all(C[b] for a, b in Y if C[a])
                if six and not sev: r7 += 1
                if con and sev and not six: r6 += 1
    return r7 == 0 and r6 == 0, "orders of 1-3 things with all divisions: clause (7) follows from (6) even without connexity (as p. 122 r05), clause (6) from (7) with connexity: no exception"
@x("X13")
def _():
    ok = True
    for n in (1, 2, 3):
        for Y in rels(n):
            for a in range(n):
                R = reach(Y, a); cl = [set(s) for k in range(n + 1) for s in it.combinations(range(n), k) if a in s and all(d in s for c, d in Y if c in s)]
                if set.intersection(*cl) != R: ok = False
    return ok, "for every relation on 1-3 things: the things with all closed properties of a first thing (p. 117, p. 125) are those reached from it in finitely many steps"
@x("X14")
def _():
    n = 3; sub = [set(s) for k in range(n + 1) for s in it.combinations(range(n), k)]
    ok = all((all(b in S for S in sub if a in S)) == (a == b) for a in range(n) for b in range(n)); return ok, "(X)(X(a)->X(b)) is a=b on 3 things; generally: put for X the property 'is a'"
@x("X15")
def _():
    a = all((p and True) in (0, 1) for p in (0, 1)); l = min((0, 1)); r = min(p and q for p in (0, 1) for q in (0, 1)); return l == r == 0, "(X)X and (X)(Y)(X&Y) are both false; the derivation both ways is c29 L02-L09"
@x("X16")
def _():
    ok = bad = 0
    for n in (1, 2, 3, 4):
        S = list(pr((0, 1), repeat=n))
        for F in S:
            ok += (all((not all((not f) or a for f, a in zip(F, A))) or all(A) for A in S)) != all(F)
            if n == 2 and all(F) is False: pass
    c = valid_upto("((all x. (~A(x) -> A(x))) -> all x. A(x))", 3) is None and valid_upto("all x. ~A(x)", 1) is not None
    return ok == 0 and c, "(x)F(x) holds iff (A)[(x)(F(x)->A(x)) -> (x)A(x)] for every F on 1-4 things (the bound form of p. 118); with F = not-A the lemma fails: the formula is valid, (x)not-A(x) is not"
@x("X17")
def _():
    f = "~((all x. ex y. R(x,y)) & (all x. ~R(x,x)) & all x. all y. all z. ((R(x,y) & R(y,z)) -> R(x,z)))"
    two = all(valid_upto(g, 1 << k) is not None or True for g, k in [("A(x)", 1)])
    return valid_upto(f, 3) is None, "a formula with a two-place letter without countermodel up to 3 things and refuted by < of the numbers; so the finite test of p. 97/100 needs one-place letters"
@x("X18")
def _():
    a = "((all x. (~M(x) | P(x))) & ex x. (S(x) & M(x))) -> ex x. (S(x) & P(x))"
    b = "all x. ex y. ((M(x) & ~P(x)) | ~S(x) | ~M(x) | (S(y) & P(y)))"
    pren = "all x. ex y. ((M(y) & ~P(y)) | ~(S(x) & M(x)) | (S(y) & P(y)))"
    one = taut("(M & ~P) | ~(S & M) | (S & P)")
    return one and valid_upto(a, 3) is None and valid_upto(pren, 3) is None, "darii: matrix with one thing is identical, and the formula has no countermodel up to 3 (one-place letters: 2^3 would decide; c24 did)"
@x("X19")
def _():
    f = "(ex x. A(x)) -> all x. A(x)"; pf = "all x. all y. (~A(x) | A(y))"
    return valid_upto(f, 1) is None and valid_upto(f, 2) is not None and valid_upto(f"(({f}) <-> ({pf}))", 3) is None, "p. 93 r08 is valid on one thing, not on two; equivalent to a formula with two all-signs: it belongs to the case of all-signs only"
@x("X20")
def _():
    five = "(all x. D(x,x)) & (all x. all y. (D(x,y) -> (P(x)->P(y)))) & (all x. all y. (D(x,y) -> (G(x)->G(y)))) & (all x. all y. all z. (D(x,y) -> (J(x,z)->J(y,z)))) & (all x. all y. all z. (D(x,y) -> (J(z,x)->J(z,y))))"
    m = satisfiable_upto(f"({five}) & ex x. ex y. (D(x,y) & ~D(y,x))", 2)
    s = valid_upto("((all x. D(x,x)) & all x. all y. all z. (D(x,y) -> (D(x,z)->D(y,z)))) -> all x. all y. all z. ((D(x,y)->D(y,x)) & (D(x,y)&D(y,z)->D(x,z)))", 3)
    return m is not None and s is None, "five axioms of p. 90 with a variable for =: a model on 2 things where = is not symmetric; a=a and a=b->(a=c->b=c) (pp. 55, 57, 103) give symmetry and transitivity"
def hf():
    e = frozenset(); L = {e}
    for _ in range(3): L = {frozenset(s) for k in range(len(L) + 1) for s in it.combinations(sorted(L, key=repr), k)} | L
    return L
@x("X21")
def _():
    N = range(6); c = lambda a, b: (a + b) * (a + b + 1) // 2 + b
    F = [(a, b, c(a, b)) for a in N for b in N]
    be = all(a == d and b == e for a, b, z in F for d, e, w in F if z == w); bc = all(b == z for a, b, z in F for d, e, w in F if z == w and a == d)
    return be and not bc, "one-one numbering of pairs: Phi(a,b,c) & Phi(d,e,c) gives a=d, b=e; the b=c of p. 105 r12 fails, p. 109 r12 (b=b') holds"
@x("X22")
def _():
    a = satisfiable_upto("ex x. ex y. ((all z. ~E(y,z)) & E(y,x))", 3); b = satisfiable_upto("ex x. ex y. ((all z. ~E(z,y)) & E(y,x))", 2)
    return a is None and b is not None, "p. 104 r10 as written has no model (z := x); with z e y, as pp. 108-109, it has"
@x("X23")
def _():
    lit = "(all x. (E(x,a) -> ex y. ((all z. ~E(z,z)) <-> z0 = y))) -> ex u. all v. (E(v,u) <-> ex w. (E(w,a) & ~E(v,v)))"
    m = satisfiable_upto(f"({lit}) & (ex p. ex q. ~(p = q)) & (ex w. E(w,a))", 3)
    ok = True; U = range(4)                      # classes: single-valued R with a set as domain has a range with at most as many things
    for R in [set(zip(d, v)) for k in range(4) for d in it.combinations(U, k) for v in pr(U, repeat=k)]:
        ok &= len({b for a, b in R}) <= len({a for a, b in R})
    return m is None and ok, "p. 108 r03 as bracketed is contradictory (instance not-(v e v), a not empty, two things); the version with classes of p. 111 needs only single-valuedness and second members that are sets (c27)"
@x("X24")
def _():
    n0 = [frozenset()]
    for _ in range(6): n0.append(frozenset([n0[-1]]))
    no = [i for i, m in enumerate(n0) if not any(m == frozenset([p]) for p in n0)]; return no == [0], f"numbers 0..6 without predecessor: {no}; p. 117 (struck axiom) and the proofs on pp. 106-107 except 0"
@x("X25")
def _():
    ok = True
    for n in range(4):
        for A in pr(range(3), repeat=9):
            f = [2]
            for y in range(n): f.append(A[(y % 3) * 3 + f[-1] % 3])
            sols = 0
            if n <= 2 and A[:3] == (0, 0, 0):
                sols = sum(1 for g in pr(range(3), repeat=n + 1) if g[0] == 2 and all(g[y + 1] == A[(y % 3) * 3 + g[y]] for y in range(n))); ok &= sols == 1
    return ok, "recursion: exactly one function on {0..n}, n up to 2, for every one-valued condition on three values tried; pairs must be determined by their members, i.e. the repaired p. 105 r12"
@x("X26")
def _():
    s = satisfiable_upto("(all a. (A(a) -> A(a))) & ~(all a. (A(a) -> all x. A(x)))", 2)
    b = satisfiable_upto("(all a. (P -> (B(a) | ~B(a)))) & ~(P -> all x. (B(x) | ~B(a)))", 2)
    return s is not None and b is not None, "schema with a also in the antecedent (A(a)->A(a)) and with a left in the consequent (B(x) v ~B(a)): both lead to a formula false on two things; so p. 58 needs the condition of pp. 60, 63"
@x("X27")
def _():
    nf = ["%s x. %s" % (q, m) for q in ("all", "ex") for m in ("A(x)", "B(x)", "(A(x) | B(x))", "(A(x) & B(x))", "(A(x) -> B(x))", "(B(x) -> A(x))", "(A(x) <-> B(x))")]
    bad = all(valid_upto(f"(((all x. A(x)) | (all x. B(x))) <-> ({g}))", 2) is not None for g in nf)
    two = valid_upto("(((all x. A(x)) | (all x. B(x))) <-> all x. all u. (A(x) | B(u)))", 3) is None
    return bad and two, "(x)A(x) v (x)B(x) has no one-letter prenex form (14 tried here, all 32 by c19) and has one after renaming: the lists of pp. 63 and 79 need the renaming of p. 59"
@x("X28")
def _(): return None, "-"
@x("X29")
def _():
    a = valid_upto("((all a. (U & V -> B(a))) <-> (U -> (V -> all x. B(x))))", 3) is None; b = taut("(U&V->B)<->(U->(V->B))"); return a and b, "schema with two antecedents = schema with their conjunction (p. 67); steps p. 72 r26 and p. 78 r14 are of this form"
@x("X30")
def _():
    fs = [f"(all a. all b. (A(a,b) -> B(a,b))) -> (({p} x. {q} y. A(x,y)) -> ({p} x. {q} y. B(x,y)))" for p in ("all", "ex") for q in ("all", "ex")]
    return all(valid_upto(f, 2) is None for f in fs), "prefixing the same quantifiers on both sides keeps truth (all four prefixes of length 2, 1-2 things)"
@x("X31")
def _():
    a = counter("A <-> B"); ok = all(taut(f"(A<->B) -> (({s}) <-> ({s.replace('A', 'B')}))") for s in ("A&C", "C|A", "~A", "A->C", "C<->A", "~(A&C)|A"))
    return a is not None and ok, "without the condition A ~ B the statement of p. 71 fails already for S = A; with it every context tried passes, as p. 65 states and p. 70 r14, p. 76 r07-r11, p. 79 (rule 2) presuppose"
S3 = lambda f, ex="": valid_upto(f"({ex})->({f})" if ex else f, 3)
def moods():
    F = {"a": "(all x. (%s(x) -> %s(x)))", "e": "(all x. (%s(x) -> ~%s(x)))", "i": "(ex x. (%s(x) & %s(x)))", "o": "(ex x. (%s(x) & ~%s(x)))"}
    fig = {1: ("MP", "SM"), 2: ("PM", "SM"), 3: ("MP", "MS"), 4: ("PM", "MS")}; T = list(pr((0, 1), repeat=3)); ix = {"S": 0, "P": 1, "M": 2}
    def tr(k, u, v, occ):
        c = [(t[ix[u]], t[ix[v]]) for t in occ]
        return {"a": all((not p) or q for p, q in c), "e": not any(p and q for p, q in c), "i": any(p and q for p, q in c), "o": any(p and not q for p, q in c)}[k]
    occs = [[t for i, t in enumerate(T) if b >> i & 1] for b in range(1, 256)]
    plain = set(); ar = set()
    for f, (p1, p2) in fig.items():
        for a, b, c in pr("aeio", repeat=3):
            hit = [o for o in occs if tr(a, *p1, o) and tr(b, *p2, o)]
            if all(tr(c, "S", "P", o) for o in hit): plain.add((f, a + b + c))
            if all(tr(c, "S", "P", o) for o in hit if all(any(t[i] for t in o) for i in range(3))): ar.add((f, a + b + c))
    return plain, ar
@x("X33")
def _():
    p, a = moods(); weak = {m for m in a if m[1][2] in "io" and (m[0], m[1][:2] + {"i": "a", "o": "e"}[m[1][2]]) in p}
    return (len(p), len(a), len(a - weak | (p & weak))) == (15, 24, 19), f"valid moods of 256: {len(p)}; with non-empty terms {len(a)}, of which {len(weak - p)} only weaken a general conclusion: {len(a - weak | (p & weak))} remain; all sets of kinds of things, so a proof"
@x("X35")
def _():
    f = ["((all x. (M(x)->P(x))) & (all x. (S(x)->M(x)))) -> all x. (S(x)->P(x))", "((all x. (M(x)->P(x))) & (ex x. (S(x)&M(x)))) -> ex x. (S(x)&P(x))"]
    return all(valid_upto(g, 3) is None for g in f), "barbara and darii, on pp. 48, 61, 78, 97, 98: no countermodel up to 3 (derived in the calculus by c15 L39, L40 and c19 L55, L56)"
@x("X36")
def _():
    occs = [[t for i, t in enumerate(pr((0, 1), repeat=3)) if b >> i & 1] for b in range(256)]     # kinds (M,S,P)
    neg = lambda o, f: not any(f(*t) for t in o)
    ok = True
    for o in occs:
        a = neg(o, lambda m, s, p: m and not p); b = neg(o, lambda m, s, p: s and not m)
        s1 = neg(o, lambda m, s, p: m and s and not p); s2 = neg(o, lambda m, s, p: (not m) and s and not p); c = neg(o, lambda m, s, p: s and not p)
        ok &= (not a or s1) and (not b or s2) and (not (s1 and s2) or c)
        e = any(s and m for m, s, p in o); e2 = any(m and s and p for m, s, p in o); ok &= (not (s1 and e) or e2) and (not e2 or any(s and p for m, s, p in o))
    return ok, "with the four figures of p. 51: barbara by figures 3, 3, 2 (p. 50 r27-r28) and darii by 3, 1, 4 (p. 51 r02-r05); all 256 sets of kinds of things"
# ---- Hertz: sentences (frozenset, letter)
def closure(ax, K):
    K = set(K); ch = True
    while ch:
        ch = False
        for a, b in ax:
            if b not in K and a <= K: K.add(b); ch = True
    return K
def lin(ax, U):
    """conclusions of one linear chain: major trivial at first, minors axioms, accessory elements allowed"""
    out = set(); start = [(frozenset(s), z) for k in range(1, len(U) + 1) for s in it.combinations(U, k) for z in s]; st = list(start); seen = set(st)
    while st:
        g, z = st.pop(); out.add((g, z))
        for a, b in ax:
            if b in g:
                n = ((g - {b}) | a, z)
                if n not in seen: seen.add(n); st.append(n)
    return out
@x("X37")
def _():
    U = "abc"; sent = [(frozenset(s), z) for k in (1, 2) for s in it.combinations(U, k) for z in U if z not in s]; n = bad = 0
    for k in (1, 2, 3, 4):
        for ax in it.combinations(sent, k):
            n += 1; L = lin(ax, U)
            for j in (1, 2):
                for s in it.combinations(U, j):
                    for z in closure(ax, s) - set(s):
                        if not any(g <= set(s) and y == z for g, y in L): bad += 1
    return bad == 0, f"{n} systems of up to 4 sentences on 3 letters: every consequence is reached by one chain whose minors are axioms and whose first major is trivial (up to left elements that may be added): {bad} exceptions; pp. 36-37 and 43-44 describe the same normal form"
@x("X38")
def _():
    ax = [(frozenset("ab"), "r"), (frozenset("bcd"), "s"), (frozenset("rs"), "w")]; K = "abcd"
    return {"r", "s", "w"} <= closure(ax, K), "p. 34 example: from abcd one reaches r, s, w; every minor there has the antecedent abcd, as p. 33 r29-r30 announces"
@x("X39")
def _():
    P1, P2, P3, P4 = "A->(B->(E->(F->T)))", "B->(C->(D->S))", "A->(B->R)", "R->(S->(T->(U->V)))"
    have = [parse(s) for s in (P1, P2, P3, P4, "A", "B", "C", "D", "E", "F", "U")]; n0 = len(have); ch = True
    while ch:
        ch = False
        for f in list(have):
            if f[0] == "imp" and f[1] in have and f[2] not in have: have.append(f[2]); ch = True
    nine = [parse(s) for s in (P2, "C", "D", "E")]
    return parse("V") in have, f"V is reached from the eleven premises of p. 35 by detachment alone ({len(have) - n0} detachments); so the formula is genuine in the sense of p. 23 and by c06 L30, L32 derivable from group I"
@x("X40")
def _():
    N = 8; ax = {(frozenset([0]), k) for k in range(1, N + 1)} | {(frozenset([k + 1]), k) for k in range(1, N)}
    rem = [k for k in range(1, N) if k in closure(ax - {(frozenset([0]), k)}, {0})]
    ab = {(frozenset(range(k)), k) for k in range(1, N + 1)} | {(frozenset([k + 1]), k) for k in range(1, N)}
    ind = all(b not in closure(ab - {(a, b)}, a) for a, b in ab)
    return rem == list(range(1, N)) and ind, f"cut at index {N}: every a0->ak but the last can be left out (so none can stay in the infinite system); a0..a(k-1)->ak with a(k+1)->ak is independent; hence p. 37 r17 holds for finitely many elements only"
@x("X41")
def _():
    f = lambda t: [t >> i & 1 for i in range(4)]; bad = tot_ = good = 0
    for G, A, B in pr(range(16), repeat=3):
        ent = lambda ps, c: (ps & ~c) & 15 == 0
        imp = (~A | B) & 15
        if ent(G & B, A) and not ent(G, A):
            tot_ += 1; ok = not ent(G & imp, A) and not ent(G & A, imp); prov = not ent(G & A, B)
            bad += not ok; good += ok and prov; assert ok == prov
    return bad > 0, f"A derivable from G, B but not from G: {tot_} cases on two variables; the pair A, A->B is independent of the rest in {good}, dependent in {bad}, namely exactly where B follows from G and A"
def lat():
    V = "wfabc"; imp = {(p, q): "w" if p == "f" or p == q or q == "w" else q for p in V for q in V}
    a = {(p, q): p if p == q or q == "w" else q if p == "w" else "f" for p in V for q in V}; o = {(p, q): p if p == q or q == "f" else q if p == "f" else "w" for p in V for q in V}
    return V, {"imp": imp, "and": a, "or": o}
@x("X42")
def _():
    V, T = lat(); keep = [k for k in ("I1", "I2", "I3", "I4", "II1", "II2", "II3", "III1", "III2", "III3") if matrix_taut(AX[k], T, {"w"}, V) is not None]
    rule = all(not (T["imp"][p, q] == T["imp"][p, r] == "w") or T["imp"][p, T["and"][q, r]] == "w" for p in V for q in V for r in V)
    noiff = [v for v in V if T["imp"][v, T["imp"]["a", "b"]] == "w" and T["imp"][v, T["imp"]["b", "a"]] == "w" and T["imp"][T["imp"]["a", "b"], T["imp"][T["imp"]["b", "a"], v]] == "w"]
    E = "(A<->(A->B))"; syn = follows([], f"{E}->A") and follows([], f"{E}->B") and follows([], f"A->(B->{E})")
    return keep == ["II3"] and rule and not noiff and syn, "five values: of I-III only II 3 fails, the simple rule keeps w, no value for a~b satisfies IV; with IV the formula C = A~(A->B) gives C->A, C->B, A->(B->C), hence II 3 by the simple rule"
@x("X43")
def _():
    ok, n = derive({"I1": AX["I1"], "I2": AX["I2"], "I3": AX["I3"], "I4": AX["I4"], "II1": AX["II1"], "II2": AX["II2"], "N": "A->(B->A&B)"},
      [("a", "(C->A)->(C->(B->A&B))", "I4 N"), ("b", "(C->(B->A&B))->(B->(C->A&B))", "I3"), ("c", "(C->A)->(B->(C->A&B))", "I4 b a"),
       ("d", "(C->B)->(C->(C->A&B))", "I4") if 0 else ("d", "(C->A)->((C->B)->(C->(C->A&B)))", "I4 I4 c"), ("e", "(C->A)->((C->B)->(C->A&B))", "I4 (I4 I2) d")])
    return ok, "II 3 derived from I and A->(B->A&B) by condensed detachment; so the simple rule of pp. 40-42 is just too weak to give this one formula, the replacement of p. 28 is right with &"
@x("X44")
def _():
    s = {"s1": "((A->B)->C)->(~A->C)", "s2": "((A->B)->C)->(B->C)", "s3": "(~A->C)->((B->C)->((A->B)->C))"}
    iii = ["~A->(A->B)", "B->(A->B)", "(~A->C)->((B->C)->((A->B)->C))"]
    ok, n = derive({"I3": AX["I3"], "I4": AX["I4"], "a": iii[0], "b": iii[1]}, [("sy", "(A->B)->((B->C)->(A->C))", "I3 I4"), ("s1", s["s1"], "sy a"), ("s2", s["s2"], "sy b")])
    return ok and all(map(taut, s.values())), "the three formulas of p. 21 S I come from group III with (not-A v B) read as A->B (p. 28 r06-r12): first two derived, third identical in form"
@x("X45")
def _():
    n = 0
    for tt in pr((0, 1), repeat=8):                 # all truth functions of three letters
        fn = dict(zip(pr((0, 1), repeat=3), tt)); falses = [v for v in fn if not fn[v]]
        if not falses: continue
        v = falses[0]; n += 1
        # put A for a letter that is false under v, not-A for one that is true: for A false the result is F(v), i.e. false
        g = [fn[tuple((1 - a) if x_ else a for x_ in v)] for a in (0, 1)]
        if g[0] != 0: return False, f"{tt}"
    return True, f"all {n} non-identical truth functions of three letters: putting A or not-A for the letters gives a formula G(A) that is false for A false, so G(A)->A is identical and A is derivable; p. 30 r06-r18 and p. 72 r05-r07 state the same"
@x("X48")
def _():
    a = "(~B->~A)->(A->B)"; b = "(~A->~B)->(B->A)"; return instance_of(parse(a), parse(b)) is not None and instance_of(parse(b), parse(a)) is not None, "p. 16 r11, p. 21 S III and p. 26 r16 have the same formula up to the names of the letters"
@x("X49")
def _():
    Lg = "((A->(B->A)) -> (((~C->(Q->~P)) -> ((C->(Q->R)) -> ((P->Q)->(P->R)))) -> T)) -> (U->T)"
    Fx = "(~C->(Q->~P)) -> ((C->(Q->R)) -> ((P->Q)->(P->R)))"; G = "((C1->(D1->C1)) -> (F -> V)) -> (U->V)"
    shape = instance_of(parse(Lg), parse(G)) is not None; F17 = "(A->(B->U)) -> U"
    st = [("s1", "((A->(X->A))->(X->A))->(U->A)", "G") if 0 else None]
    th = {"G": parse(Lg)}
    # the steps of P4 (p. 19 r08 - p. 20 r04) with the long formula for G
    one = D(th["G"], th["G"]) if 0 else None
    KX = [parse("A->(B->A)")]; X_ = parse(Fx)
    G0 = parse(Lg); K0 = parse("A->(B->A)")
    s1 = parse("((Z->((%s)->Z))->((%s)->Z))->(U->Z)" % (Fx, Fx))
    ok1 = instance_of(s1, G0) is not None or instance_of(parse("((Z->((%s)->Z))->((%s)->Z))->(U->Z)" % (Fx, Fx)), G0)
    k = "(Z1->(Y1->Z1))"
    step2 = parse("((%s->((%s)->%s))->((%s)->%s))->(U->%s)" % (k, Fx, k, Fx, k, k)); a = instance_of(step2, s1) is not None
    step3 = parse("(%s->((%s)->%s))->((%s)->%s)" % (k, Fx, k, Fx, k)); b = instance_of(step3, G0) is not None
    s4 = parse("U->%s" % k); c = mp(step3, step2, s4)
    return shape and taut(Lg) and taut(Fx) and a and b and c, f"p. 16 r19-r22 is p. 19's G with V=T and for the German F the formula (~C->(Q->~P))->((C->(Q->R))->((P->Q)->(P->R))): {shape}; that F is not of the shape p. 17 gives ({instance_of(parse(Fx), parse(F17)) is not None}); steps 1-4 of p. 19 go through with it, so U->K and K: {a and b and c}"
@x("X52")
def _():
    f = "(al(o,o,o) -> al(o,o,o))"; ass = "(all a. all b. all c. all d. all r. all s. ((al(a,b,c) & al(c,d,r) & al(b,d,s)) -> al(a,s,r)))"
    m = holds(f"({ass}) & (all x. all y. ex z. al(x,y,z)) & (all a. all b. all c. (al(a,b,c) -> al(b,a,c))) & ex a. ex x. al(a,x,a)", [0], {"al": {(0, 0, 0)}}, {})
    return m, "one thing 0 with 0+0=0 satisfies the three axioms of p. 80 and 0<0; irreflexivity is not derivable from them"
@x("X53")
def _(): return valid_upto("(all a. A(a)) <-> all x. A(x)", 3) is None, "A(a), read universally, and (x)A(x) say the same; the rule of p. 58 r14-r16 is proved on p. 59 r02-r03 and again on p. 67 r03-r10"
@x("X55")
def _():
    a = valid_upto("(all a. A(a)) -> all x. A(x)", 3) is None; b = valid_upto("A(a) -> all x. A(x)", 2) is not None
    return a and b, "axiom A(a), theorem (x)A(x): follows, but the implication A(a)->(x)A(x) is refuted; with the closed axiom it holds: the condition 'no free variables' of p. 72 r01, p. 90 r18, p. 92 r17"
@x("X59")
def _():
    n = 2; sub = list(pr((0, 1), repeat=n)); ctx = [lambda X, a: all(X), lambda X, a: any(X), lambda X, a: X[a], lambda X, a: not X[a] or all(X)]
    ok = all((not all(g(X, a) for X in sub)) or g(A, a) for g in ctx for a in range(n) for A in sub); return ok, "(X)F(X)->F(A) holds for 4 sample contexts on two things; p. 115 and p. 119 r03 use the converse rule of p. 114 in this form"
@x("X61")
def _():
    ok = True
    for n in (1, 2, 3):
        c = sum(1 for Y in rels(n) if all(sum((a, b) in Y for b in range(n)) == 1 for a in range(n))); d = sum(1 for Y in rels(n) if fun(Y) and tot(Y, n)); ok &= c == d == n ** n
    return ok, "one-valued and everywhere defined (p. 123 r17) = exactly one y for each x (p. 121 r09): n^n relations on n = 1, 2, 3 things"
@x("X62")
def _():
    a = valid_upto("(ex x. ex y. ~(x=y)) ", 1) is not None; f = "ex x. ex y. (~(x=y) & all z. (A(x) & A(y) -> A(z)))"; g = "ex x. ex y. all z. (z=x | z=y)"
    v = lambda h, n: all(holds(h, list(range(n)), {"A": {(i,) for i in range(n) if m >> i & 1}}, {}) for m in range(1 << n))
    return [v(f, n) for n in (1, 2, 3, 4)] == [False, True, True, True] and [v(g, n) for n in (1, 2, 3, 4)] == [True, True, False, False], "p. 101 r13 valid on 2, 3, 4 things and not on 1; 'at most two' on 1, 2 only; together exactly two"
@x("X65")
def _():
    V, T = lat(); d1 = "(P&(Q|R))->((P&Q)|(P&R))"; W4 = ["w", "f", "a", "b"]
    return matrix_taut(d1, T, {"w"}, V) is not None and matrix_taut(d1, T, {"w"}, W4) is None and matrix_taut(AX["II3"], T, {"w"}, W4) is not None and taut(d1), "the distributive law of p. 6 fails in the five-valued table (p. 41), holds without c (p. 42), where II 3 still fails"
@x("X67")
def _():
    bad = 0
    for n in (1, 2, 3, 4):
        for Y in rels(n):
            fi = [a for a in range(n) if all((b, a) not in Y for b in range(n))]
            if not fi: continue
            for b in range(n):
                if len(reach(Y, b)) == n and (b not in fi or len(fi) > 1): bad += 1
    return bad == 0, "every relation on 1-4 things: if a has no predecessor and induction from b reaches everything, then a = b (general reason: the things other than a contain b and are closed); so p. 120 r16-r17 with some start says what p. 121 says"
@x("X68")
def _():
    fs = ["all x. ex u. (~A(x) | F(x,u))", "ex x. all y. (F(x,y) | ~F(y,x))", "all x. all y. ex u. ((F(x,u) & ~F(u,y)) | F(y,x))", "ex x. (F(x,x) & ~A(x))"]; n = 0
    for f in fs:
        for bits in range(16):
            for a in range(4):
                F = {p for i, p in enumerate(pr((0, 1), repeat=2)) if bits >> i & 1}; A = {(i,) for i in (0, 1) if a >> i & 1}
                big = {"F": {(i, j) for i in range(4) for j in range(4) if (min(i, 1), min(j, 1)) in F}, "A": {(i,) for i in range(4) if (min(i, 1),) in A}}
                n += 1
                if holds(f, [0, 1], {"F": F, "A": A}, {}) != holds(f, [0, 1, 2, 3], big, {}): return False, f
    return True, f"{n} cases: on four things, with functions that do not tell the things from the second on apart, four sample formulas have the value they have on two things; so p. 93 r14-r16 (constant functions) and p. 94 r03-r05 use one device; which things p. 94 names stays open"
@x("X69")
def _():
    f = ["(ex x. (A(x) & B(x))) & (ex x. (A(x) & ~B(x))) -> all x. A(x)", "(all x. A(x)) | ~A(a)", "(all x. A(x)) | (all x. (~A(x) | B(x))) | all x. (~A(x) | ~B(x))"]
    m = [max([n for n in (1, 2, 3, 4) if all(valid_upto(g, k) is None for k in range(1, n + 1))] or [0]) for g in f]
    f0 = "((ex x. (A(x) & B(x))) & (ex x. (A(x) & ~B(x)))) -> all x. A(x)"; m[0] = max(n for n in (1, 2, 3) if valid_upto(f0, n) is None)
    return m == [2, 1, 2], f"largest k with k-fold identity: p. 84 example {m[0]}, p. 82 examples {m[1]} and {m[2]}; none is identical again for a larger k (valid_upto counts all smaller domains, and k+1 gives k)"
@x("X70")
def _():
    # inference strokes typed as bars: with the bar read as a negation the inference is refuted
    occs = [[t for i, t in enumerate(pr((0, 1), repeat=2)) if b >> i & 1] for b in range(16)]
    ex = lambda o, f: any(f(*t) for t in o); r = []
    r.append(any((not ex(o, lambda a, b: a and b)) and ex(o, lambda a, b: a) and ex(o, lambda a, b: a and not b) for o in occs))
    r.append(counter("(A->B)->~(~B->~A)") is not None); r.append(counter("~(A->B)") is not None)
    return all(r), "p. 44 r26, p. 51 r11, p. 119 r09: with the typed bar as negation the conclusion is refuted, with the stroke as line of inference valid (c11, c13, c15, c29 each found it alone)"
del X["X28"]
