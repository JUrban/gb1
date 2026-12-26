"""python -I -B checks/run_all.py : one line a claim: number, PASS / FAIL, what was computed."""
import os, sys, random, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
t, f = True, False

def well(tex):
    try: return from_tex(tex) is not None and parse(from_tex(tex)) is not None
    except Exception: return False

def balanced(s):
    d = 0
    for c in s:
        d += (c == "(") - (c == ")")
        if d < 0: return False
    return d == 0

def same2(a, b):
    """premise and conclusion compared apart (two identical formulas are always equivalent as wholes)"""
    return a[0] == b[0] == "imp" and same(a[1], b[1]) and same(a[2], b[2])

# ---------------------------------------------------------------- page 84
def L01():
    rng = random.Random(1); n = 0
    G = P("ex w. (R(v,w) & ~B(w))")                      # A(v) := G(v)
    def put(h):
        if h[0] == "pred" and h[1] == "A":
            def r(g, a): 
                if g[0] == "pred": return ("pred", g[1], tuple(a if q == "v" else q for q in g[2]))
                if g[0] == "ex": return ("ex", g[1], r(g[2], a))
                return (g[0],) + tuple(r(q, a) for q in g[1:])
            return r(G, h[2][0])
        if h[0] == "pred": return h
        if h[0] in ("all", "ex"): return (h[0], h[1], put(h[2]))
        return (h[0],) + tuple(put(q) for q in h[1:])
    for _ in range(300):
        h = rnd(rng, 4); k = rng.choice((1, 2, 3)); n += 1
        m = lambda v: T(G, k, {"v": int(v[2:])}) if v.startswith("A_") else ("var", v)
        if T(put(h), k) != rename(T(h, k), m): return f, "differs"
    return t, f"A(r):=(Ew)(R(r,w)&-B(w)) in {n} random formulas, k<=3: transform of the substituted = substituted transform, sign by sign"

def L02():
    rng = random.Random(2)
    for _ in range(200):
        a, b, k = rnd(rng, 3), rnd(rng, 3), rng.choice((1, 2, 3))
        if T(("imp", a, b), k) != ("imp", T(a, k), T(b, k)): return f, "differs"
    return follows(["A", "A -> B"], "B"), "transform commutes with ->; detachment is sound"

def rules(k):
    I = range(1, k + 1); B = [f"B{i}" for i in I]
    ok = all(taut(f"({' & '.join(B)}) -> {b}") and taut(f"{b} -> ({' | '.join(B)})") for b in B)
    ok &= follows([f"A -> {b}" for b in B], f"A -> ({' & '.join(B)})")
    ok &= follows([f"{b} -> A" for b in B], f"({' | '.join(B)}) -> A")
    return ok
def L03(): return rules(2), "axioms and schemas for (x) and (Ex), k=2: identical / preserve identity (with L01, L02: induction on the derivation)"

def L04():
    c = [s for s in ("all x. A(x)", "ex x. A(x)", "all x. (A(x) | ~A(x))") if not kid(s, 2)]
    return not c, f"'every formula': (x)A(x) is not k-zaehlig identical for k=1..4: {[kid('all x. A(x)', k) for k in range(1, 5)]}"
def L05(): return all(rules(k) for k in range(1, 7)), "'every such (derivable) formula': axioms and schemas k=1..6 (with L01, L02)"

def C(k):
    cs = ["(A(x) & B(x))", "(A(x) & ~B(x))", "(~A(x) & B(x))", "(~A(x) & ~B(x))"][:k + 1]
    return "~(" + " & ".join(f"(ex x. {c})" for c in cs) + ")"
def L06():
    r = {k: [kid(C(k), j) for j in range(1, 5)] for k in (1, 2, 3)}
    return all(r[k] == [j <= k for j in range(1, 5)] for k in r), "not-(k+1 exclusive kinds all occupied), k=1,2,3: j-identical for j<=k only, tested j=1..4"
def L07():
    rng = random.Random(3); n = hit = 0
    for _ in range(4000):
        h = rnd(rng, 3); h = ("imp", h, rnd(rng, 3)) if rng.random() < .5 else h
        for k in (1, 2):
            g = T(h, k + 1)
            if len(names(g)) > 15: continue
            n += 1
            if ident(g):
                hit += 1
                if not ident(T(h, k)): return f, "counterexample"
    return t, f"{n} random cases, {hit} of them (k+1)-identical: all k-identical (k=1,2); proof in L08"
def L08():
    rng = random.Random(4); other = True
    for _ in range(600):
        h = rnd(rng, 4); k = rng.choice((1, 2, 3))
        for j in range(1, k + 1):
            m = lambda v: ("var", "_".join(str(j) if q == str(k + 1) else q for q in v.split("_")))
            if drop(rename(T(h, k + 1), m)) != drop(T(h, k)):
                if j == 1: return f, "differs"
                other = False
    return t, "600 random formulas, k<=3: index k+1 -> 1 and doubled members dropped gives the k-fold transform" + ("; any other index would do as well" if other else "; for another index the order of members changes")

R13 = r"(Ex)(A(x)\,\&\,B(x)\,\&\,(Ex)(A(x)\,\&\,\overline{B(x)}) \seq (x)A(x)"
EX = "(ex x. (A(x) & B(x))) & (ex x. (A(x) & ~B(x))) -> all x. A(x)"
def L09(): return balanced(R13), "brackets of the row as transcribed: one opened and not closed"
def L10():
    s = r"(Ex)(A(x)\,\&\,B(x))\,\&\,(Ex)(A(x)\,\&\,\overline{B(x)}) \seq (x)A(x)"
    return balanced(s) and [kid(EX, k) for k in range(1, 6)] == [t, t, f, f, f], "with the bracket after B(x): well formed; identical for k=1,2, not for k=3,4,5"
R15a = r"$(A_1\,\&\,B_1)\! \lor\! (A_2\,\&\,B_2 \& )\ \& \ (A_1\,\&\,\overline{B_1}) \! \lor \! (A_2\,\&\,\overline{B_2}) \seq A_1\,\&\,A_2$"
def L11(): return well(R15a.replace(r"\!", "")), "the row as transcribed is no formula: '& )'"
two = lambda: rename(T(EX, 2), lambda v: ("var", v.replace("_", "")))
def L12():
    lit = P("(A1&B1) | (A2&B2) & (A1&~B1) | (A2&~B2) -> A1&A2"); his = P("((A1&B1) | (A2&B2)) & ((A1&~B1) | (A2&~B2)) -> A1&A2")
    a, b = same2(lit, two()), same2(his, two())
    return b and ident(his), f"v closer than &: equals the two-fold transform of r13 and is identical ({b}); 1st formalisation, & closer than v: {a}"
def L13():
    a = "~A|B|C & ~A|B|~C"; w = lambda s: "(" + ") & (".join(s.split(" & ")) + ")"
    p10 = (equiv("~A|B", a), equiv("~A|B", w(a)))
    p14 = (taut("((~A&~B&~C)|D) & A|B|C -> D"), taut("((~A&~B&~C)|D) & (A|B|C) -> D"))
    return p10 == p14 == (f, t), f"p.10 and p.14 without brackets: false with & closer, true with v closer: {p10} {p14}"
def L14():
    g = ("AND", ("var", "A_1"), ("var", "A_2")); return T("all x. A(x)", 2) == g, "two-fold transform of (x)A(x)"
def onefold(v): return ("var", v.replace("_2", "_1"))
def L15():
    return drop(rename(T(EX, 2), onefold)) == T(EX, 1) or drop(rename(T(EX, 2), onefold)) == drop(T(EX, 1)), "A_1 for A_2, B_1 for B_2, doubled members dropped = one-fold transform, sign by sign: (A1&B1)&(A1&-B1)->A1"
def L16():
    h = T(EX, 2); one = T(EX, 1)
    asEq = all(ident(("imp", P("(A_2 <-> A_1) & (B_2 <-> B_1)"), ("iff", h[i], one[i]))) for i in (1, 2))
    lit = same2(rename(h, lambda v: P({"A_2": "A_2 <-> A_1", "B_2": "B_2 <-> B_1"}.get(v, v))), one)
    ein = drop(rename(h, onefold)) == drop(one)
    return ein, f"'ein': exact ({ein}); '~' as supposed equivalence: transforms equivalent ({asEq}); '~' as the formula put for A_2: ({lit})"

# ---------------------------------------------------------------- page 86
def frm(k):  # the page's list, built from its written pattern
    N = range(1, k + 1); A = lambda i, j: ("var", f"A_{i}_{j}"); no = lambda x: ("not", x)
    pre = ("AND",) + tuple(no(A(i, i)) for i in N) + tuple(("OR", no(A(i, j)), no(A(j, l)), A(i, l)) for i in N for j in N for l in N)
    return ("imp", pre, ("OR",) + tuple(("AND",) + tuple(no(A(i, j)) for j in N) for i in N))
def L17(): return all(same2(frm(k), T(F, k)) for k in (1, 2, 3)), "pattern of r03-r13 = k-fold transform of the formula of p.85 (as reconstructed), k=1,2,3"
inst = lambda i, j, l: {(i, j, f), (j, l, f), (i, l, t)}
def L18(): return {(1, 2, f), (2, 3, f), (1, 3, t)} in premise(4), "clause (x,y,z)=(1,2,3)"
def L19():
    c = [i for i in range(1, 5) if {(i, 3, f), (3, 2, f), (1, 2, t)} in premise(4)]
    return c == [1], f"clause (1,3,2); the corrected first index can only be {c}"
def L20():
    c = {(1, 2, f), (2, 1, f), (1, 1, t)} in premise(4)
    k = 3; less = [q for q in premise(k) if not any(q == inst(i, j, i) for i in range(1, 4) for j in range(1, 4) if i != j)]
    need = sat(less + [{(i, j, t) for j in range(1, k + 1)} for i in range(1, k + 1)]) is not None
    lit = same(P("P & ~A12 | ~A21 | A11"), P("P & (~A12 | ~A21 | A11)"))
    return c and need, f"clause (1,2,1); without the clauses i,j,i the k=3 formula fails ({need}); needs v closer than & (else equal: {lit}), as L13"
def L21():
    a = [ident(T(F, k)) for k in range(1, 5)]; b = [sat(supposition(k)) is None for k in range(1, 8)]
    return all(a) and all(b), "whole tables k=1..4 (up to 2^16 rows); clause solver k=1..7: no refuting distribution"
def L22(): return equiv("~(V -> H)", "V & ~H"), "an implication is false just when premise true, consequent false"
row = lambda k, i: {(i, j, t) for j in range(1, k + 1)}      # the i-th member of the consequent is false
def entn(cl, given, goal):
    """entailment from suppositions that do not contradict one another (the whole supposition of r14 does, by L21)"""
    return sat(cl + [{g} for g in given]) is not None and ent(cl, given, goal)
def allk(g, ks=(3, 4, 5)): return all(g(k, premise(k)) for k in ks)
def L23(): return allk(lambda k, Q: entn([row(k, 1)], [], [(1, j, t) for j in range(1, k + 1)]) and entn(Q + [row(k, 1)], [], [(1, j, t) for j in range(2, k + 1)])), "first member false: some A_1n true, and with A_11 false n is not 1; k=3,4,5"
def L24(): return allk(lambda k, Q: all(entn(Q + [row(k, i)], [], [(i, j, t) for j in range(1, k + 1) if j != i]) for i in range(1, k + 1))), "struck formula: for every i some A_i,n true (n not i), k=3,4,5"
def L25():
    def g(k, Q):
        for a in range(2, k + 1):
            for b in range(1, k + 1):
                G = [(1, a, t), (a, b, t)]
                if b in (1, a):
                    if not ent(Q, G, []): return f
                    continue
                if not (entn(Q, G, [(b, 1, f)]) and entn(Q, G, [(b, a, f)])): return f
                for c in {b, a, 1}:
                    if not ent(Q, G + [(b, c, t)], []): return f
        return t
    return allk(g, (3, 4)), "struck chain: all n1,n2,n3, k=3,4: both backward links false, the inequalities forced"
def L26():
    for k in (3, 4, 5):
        S = {frozenset(c) for c in supposition(k)}
        for a, b in itertools.combinations(range(1, k + 1), 2):
            p = lambda i: {a: b, b: a}.get(i, i)
            if {frozenset((p(i), p(j), s) for i, j, s in c) for c in S} != S: return f, "not symmetric"
    return t, "clauses unchanged by every exchange of two numbers, k=3,4,5 (so n1=2; then with 1,2 fixed n2=3; and r+1)"
def L27(): return allk(lambda k, Q: entn(Q, [(1, 2, t)], [(2, 1, f)])), "A_12 gives not-A_21, k=3,4,5"
def L28(): return allk(lambda k, Q: entn(Q + [row(k, 2)], [(1, 2, t)], [(2, j, t) for j in range(3, k + 1)])), "A_12: some A_2n with n not 1,2"
def L29(): return allk(lambda k, Q: entn(Q + [row(k, 3)], [(1, 2, t), (2, 3, t)], [(3, j, t) for j in range(4, k + 1)]), (4, 5, 6)), "A_12,A_23, third member false: some A_3n with n not 1,2,3; k=4,5,6"
def L30(): return allk(lambda k, Q: entn(Q, [(1, 2, t), (2, 3, t)], [(3, 2, f)]) and entn(Q, [(1, 2, t), (2, 3, t)], [(3, 1, f)])), "unframed line: A_32, A_31 false, from the premise alone"

# ---------------------------------------------------------------- page 87
def rk(g): return all(g(k, r, premise(k), premise(k) + [row(k, r)]) for k in (3, 4, 5, 6) for r in range(1, k))
H = lambda r: [(r, j, f) for j in range(1, r + 1)]
ch = lambda r: [(i, i + 1, t) for i in range(1, r)]
def L31(): return all(entn(premise(k), ch(r), [(r, j, f)]) for k in (3, 4, 5, 6) for r in range(2, k + 1) for j in range(1, r + 1)), "with the chain A_12..A_(r-1,r) true: A_r1..A_rr false, k<=6"
def L32(): return rk(lambda k, r, Q, S: entn(S, H(r), [(r, s, t) for s in range(r + 1, k + 1)])), "some A_rs true with s>r, all r<k<=6; s=r+1 by L26"
def L33(): return rk(lambda k, r, Q, S: entn(Q, H(r) + [(r, r + 1, t)], [(r + 1, r, f)])), "A_(r+1,r) false, all r<k<=6"
def L34():
    ok = rk(lambda k, r, Q, S: r < 2 or ({(r + 1, r - 1, f), (r - 1, r, f), (r + 1, r, t)} in Q))
    a = entn([{(3, 1, f), (1, 2, f), (3, 2, t)}], [(1, 2, t), (3, 2, f)], [(3, 1, f)]); b = entn([{(3, 1, f), (1, 2, f), (3, 2, t)}], [(3, 2, f)], [(3, 1, f)])
    return ok and a and not b, f"the clause is the instance (r+1,r-1,r); with A_(r-1,r) true it gives the claim ({a}), without it not ({b})"
def L35():
    a = rk(lambda k, r, Q, S: all(entn(Q, H(r) + [(r, r + 1, t)], [(r + 1, j, f)]) for j in range(1, r)))
    b = all(entn([{(r + 1, j, f), (r, r + 1, f), (r, j, t)}], [(r, r + 1, t), (r, j, f)], [(r + 1, j, f)]) for r in range(2, 6) for j in range(1, r))
    return a and b, "A_(r+1,j) false for all j<r already from r03 and r05 alone, by the one clause (r,r+1,j): the chain is not needed"
def L36(): return rk(lambda k, r, Q, S: r < 3 or entn([{(r + 1, r - 2, f), (r - 2, r - 1, f), (r + 1, r - 1, t)}], [(r - 2, r - 1, t), (r + 1, r - 2, t)], [(r + 1, r - 1, t)])), "A_(r+1,r-2) with A_(r-2,r-1) gives A_(r+1,r-1), 3<=r<k<=6"
def L37(): return rk(lambda k, r, Q, S: all(entn(Q, H(r) + [(r, r + 1, t)], [(r + 1, j, f)]) for j in range(1, r + 2))), "A_(r+1,1)..A_(r+1,r+1) false, all r<k<=6: the hypothesis for r+1"
def L38(): return all(sat(premise(k) + [{l} for l in H(k)]) is not None and ent([row(k, k)], H(k), []) for k in range(1, 7)), "A_k1..A_kk false contradicts 'last member false', k<=6"
def L39(): return all(not x < x for x in range(2000)), "x<x for no x<2000"
def L40(): return balanced("(x)(y)(z)(<(x,y)&<(y,z)-><(x,z)"), "brackets of r23-r24 as transcribed: one not closed"
def L41():
    s = "(x)(y)(z)(<(x,y)&<(y,z)-><(x,z))"; n = range(40)
    return balanced(s) and all(not (x < y and y < z) or x < z for x in n for y in n for z in n), "closed; true for all triples below 40"
PR = "(all x. ~A(x,x)) & (all x. all y. all z. (A(x,y) & A(y,z) -> A(x,z)))"; CO = "ex x. all y. ~A(x,y)"
def L42():
    r = {(0, 0)}; m = satisfiable_upto(PR, 1) is not None
    ok = not m or holds(CO, [0], {"A": r}, {})
    return ok, "'erfuellbar': the premise is satisfiable, yet for A={(0,0)} the conclusion is false: does not follow for the given relation"
def L43(): return all(valid_upto(f"({PR}) & ({F}) -> ({CO})", n) is None for n in (1, 2, 3)), "'erfuellt': premise true of the relation and the formula valid give the conclusion for this relation; no countermodel up to 3"
def L44():
    eq = valid_upto("(ex x. all y. ~A(x,y)) <-> (ex x. ~(ex y. A(x,y)))", 3) is None
    return eq and all(x < x + 1 for x in range(2000)) and not any(y < 0 for y in range(2000)), "formula = the sentence (y greater than x); it is false, x+1 is greater (x<2000); with < (y,x) it would be true (0): order of arguments right"

# ---------------------------------------------------------------- page 88
def L45(): return L21()[0] and L41()[0] and L39()[0] and L44()[0], "L21 (true in domains of 1..7 things) and L39, L41, L44 (false for < among the numbers)"
def L46():
    d = 12; I = range(d + 1); m = {(i, j): i < j for i in I for j in I}   # term f^i(a); R(f^i a, f^j a)
    ok = all(not m[i, i] for i in I) and all(m[i, i + 1] for i in range(d)) and all(not (m[i, j] and m[j, l]) or m[i, l] for i in I for j in I for l in I)
    return ok, "negation with successor function f: all instances over a, fa, .., f^12 a hold together: no Herbrand refutation up to depth 12"
def L47():
    for n in range(1, 5):
        cs = list(itertools.product((t, f), repeat=n))
        if len(cs) != 2 ** n: return f, ""
        for c in cs:
            it = {"P": {(i,) for i in range(n) if c[i]}}; a = holds("all x. P(x)", range(n), it, {}); e = holds("ex x. P(x)", range(n), it, {})
            if a != all(c) or e != any(c) or a == holds("ex x. ~P(x)", range(n), it, {}): return f, ""
    return t, "all courses of values on 1..4 things: (x)Phi and (Ex)Phi get exactly one of the two values"

if __name__ == "__main__":
    for i in range(1, 48):
        r, w = globals()[f"L{i:02d}"](); print(f"L{i:02d}\t{'PASS' if r else 'FAIL'}\t{w}")
