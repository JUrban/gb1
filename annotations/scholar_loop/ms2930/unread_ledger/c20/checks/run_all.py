"""Checks for pages 80-83.  python -I -B checks/run_all.py   -> one line a claim."""
import os, sys, itertools
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
from logic import parse, show, holds, taut, equiv, follows, instance_of, mp, valid_upto, _structures

# ---------- helpers ----------
def ren(f, m):
    """rename free individual variables of a parsed formula"""
    k = f[0]
    if k == "var": return f
    if k == "pred": return ("pred", f[1], tuple(m.get(a, a) for a in f[2]))
    if k == "eq": return ("eq", m.get(f[1], f[1]), m.get(f[2], f[2]))
    if k in ("all", "ex"): return (k, f[1], ren(f[2], {a: b for a, b in m.items() if a != f[1]}))
    return (k,) + tuple(ren(x, m) for x in f[1:])

def expand(f, n=2, deep=True):
    """the k-fold transformation of p. 82 r20-r22: (x)F -> F(1)&F(2), (Ex)F -> F(1)vF(2); deep=False: outermost only"""
    if isinstance(f, str): f = parse(f)
    k = f[0]
    if k in ("var", "pred", "eq"): return f
    if k in ("all", "ex"):
        parts = [ren(f[2], {f[1]: f"e{i}"}) for i in range(1, n + 1)]
        if deep: parts = [expand(p, n) for p in parts]
        r = parts[0]
        for p in parts[1:]: r = ("and" if k == "all" else "or", r, p)
        return r
    return (k,) + tuple(expand(x, n, deep) for x in f[1:])

def short(f):
    """abbreviation of p. 83 r01-r02: A(1) -> A_1, B(1,2) -> B_12"""
    if f[0] == "pred": return ("var", f[1] + "".join(a[1:] for a in f[2]))
    if f[0] in ("var", "eq"): return f
    return (f[0],) + tuple(short(x) for x in f[1:])

def erase(f):
    """p. 81 r21: leave quantifiers and arguments away"""
    if isinstance(f, str): f = parse(f)
    if f[0] == "pred": return ("var", f[1])
    if f[0] == "var": return f
    if f[0] in ("all", "ex"): return erase(f[2])
    return (f[0],) + tuple(erase(x) for x in f[1:])

def least_failure(s, nmax):
    """least size of a domain in which s fails, None if none up to nmax"""
    f = parse(s)
    for n in range(1, nmax + 1):
        for dom, I, env in _structures(f, n, 2_000_000):
            if not holds(f, dom, I, env): return n
    return None

def noc(s, n):
    r = valid_upto(s, n)
    return r is None, f"no countermodel up to {n}" if r is None else f"countermodel with {r[0]} elements"

# ---------- page 80 / 81: the order defined from the sum ----------
ASS = "al(a,b,c) & al(c,d,r) & al(b,d,s) -> al(a,s,r)"
KOM = "al(a,b,c) -> al(b,a,c)"
TOT = "all x. all y. ex z. al(x,y,z)"
R13 = "al(a,r,b) & al(b,s,c) & al(r,s,d) -> al(a,d,c)"
R15 = "al(r,s,d) -> (al(a,r,b) & al(b,s,c) -> al(a,d,c))"
R20 = "ex z. (al(a,r,b) & al(b,s,c) -> al(a,z,c))"
R03 = "al(a,r,b) & al(b,s,c) -> (ex z. al(a,z,c))"
TRA = "(ex x. al(a,x,b)) & (ex y. al(b,y,c)) -> (ex z. al(a,z,c))"
TRI = list(itertools.product(range(2), repeat=3))
def closed(f, vs):
    for v in reversed(vs): f = ("all", v, f)
    return f
cASS, cKOM, cTRA = closed(parse(ASS), "abcdrs"), closed(parse(KOM), "abc"), closed(parse(TRA), "abc")
_t = None
def table2():
    """all 256 three-place relations on two things with the truth of the three axioms and of transitivity"""
    global _t
    if _t is None:
        _t = [tuple(holds(f, [0, 1], {"al": {t for t, b in zip(TRI, bs) if b}}, {}) for f in (cASS, cKOM, parse(TOT), cTRA))
              for bs in itertools.product((0, 1), repeat=8)]
    return _t

def L01():
    N = range(1, 9)
    return all((a < c) == any(a + x == c for x in N) for a in N for c in N), "positive integers 1..8: a<c iff some x>=1 with a+x=c"
def _groupoids():
    P = list(itertools.product(range(2), repeat=2))
    for v in itertools.product(range(2), repeat=4): yield dict(zip(P, v))
def _law(name):
    f = {"ASS": cASS, "KOM": cKOM}[name]; D = range(2); r = [0, 0]
    for o in _groupoids():
        al = {(a, b, o[a, b]) for a in D for b in D}; h = holds(f, [0, 1], {"al": al}, {})
        ass = all(o[o[a, b], d] == o[a, o[b, d]] for a in D for b in D for d in D)
        kom = all(o[a, b] == o[b, a] for a in D for b in D)
        r[0] += h == ass; r[1] += h == kom
    return r
def L02():
    r = _law("ASS"); return r[0] == 16 > r[1], f"16 operations on two things: agrees with associativity in {r[0]}, with commutativity in {r[1]}"
def L03():
    r = _law("KOM"); return r[1] == 16 > r[0], f"16 operations on two things: agrees with commutativity in {r[1]}, with associativity in {r[0]}"
def L04():
    N = range(1, 9); return all(x + y in range(1, 17) for x in N for y in N), "a sum exists for all x,y in 1..8 (instances only)"
def L05():
    m = dict(a="a", b="r", c="b", d="s", r="c", s="d"); return ren(parse(ASS), m) == parse(R13), "exact instance: b,c,d,r,s := r,b,s,c,d"
def L06():
    # propositional: P=al(a,r,b) Q=al(b,s,c) R=al(r,s,d) S=al(a,d,c)
    return equiv("P & Q & R -> S", "R -> (P & Q -> S)"), "truth table, 16 lines"
def L07():
    return noc("(all d. (R(d) -> (P & Q -> S(d)))) -> ((ex z. R(z)) -> (ex z. (P & Q -> S(z))))", 4)
def L08():
    return noc("(all x. all y. ex z. al(x,y,z)) -> (ex z. al(r,s,z))", 2)
def L09():
    a = "ex z. al(r,s,z)"; return mp(a, f"({a}) -> ({R20})", R20), "detachment, sign for sign"
def L10():
    return noc("(ex z. (P & Q -> S(z))) <-> (P & Q -> (ex z. S(z)))", 4)
def L11():
    a = noc("(all r. all s. (P(r) & Q(s) -> C)) -> ((ex x. P(x)) & (ex y. Q(y)) -> C)", 4)
    b = equiv("P & Q -> C", "P -> (Q -> C)")
    return a[0] and b, a[1] + "; exportation/importation by truth table"
def L12():
    # ground proof: witnesses r,s from the premises, d from totality, z:=d
    g = follows(["P", "Q", "R", "P & Q & R -> S"], "S")
    t = all(tr for (a, k, e, tr) in table2() if a and e)
    return g and t, "ground instances follow by truth table (a proof); also all 256 relations on two things"
def L13():
    T = table2()
    noK = all(tr for a, k, e, tr in T if a and e); noA = all(tr for a, k, e, tr in T if k and e); noE = all(tr for a, k, e, tr in T if a and k)
    ind = any(a and e and not k for a, k, e, tr in T)
    # totality can only be seen to be needed on larger domains: relation al = {(0,1,1),(1,2,2)} and its mirror
    al = {(0, 3, 1), (3, 0, 1), (1, 4, 2), (4, 1, 2)}; D = range(5)
    A3 = all((a, s, r) in al for (a, b, c) in al for (c2, d, r) in al if c2 == c for (b2, d2, s) in al if (b2, d2) == (b, d))
    K3 = all((b, a, c) in al for a, b, c in al)
    lt = {(a, c) for a, _, c in al}; T3 = all((a, d) in lt for a, b in lt for c, d in lt if b == c)
    return noK and ind and not noA and A3 and K3 and not T3, "dropping commutativity: still follows; dropping associativity: countermodel (2); dropping existence of the sum: countermodel (5)"

# ---------- page 81: geometry ----------
FANO = [(0, 1, 2), (0, 3, 4), (0, 5, 6), (1, 3, 5), (1, 4, 6), (2, 3, 6), (2, 4, 5)]
def planes():
    yield "Fano", 7, FANO
    yield "triangle", 3, [(0, 1), (0, 2), (1, 2)]
    yield "affine 4", 4, list(itertools.combinations(range(4), 2))
def geo(s):
    f = parse(s); out = []
    for nm, p, ls in planes():
        dom = list(range(p + len(ls)))
        I = {"Pu": {(i,) for i in range(p)}, "Gr": {(p + j,) for j in range(len(ls))}, "Inc": {(i, p + j) for j, l in enumerate(ls) for i in l}}
        out.append(holds(f, dom, I, {}))
    return out
G13 = "all x. all y. (Inc(x,y) -> Pu(x) & Gr(y))"
G14t = "all z. all x. all y. (Pu(x) & Gr(y) -> (ex x. (Inc(x,z) & Inc(y,z))))"
G14i = "all x. all y. (Pu(x) & Pu(y) -> (ex z. (Inc(x,z) & Inc(y,z))))"
G16 = "all x. all y. all z. all u. (~(x = y) & Inc(x,z) & Inc(y,z) & Inc(x,u) & Inc(y,u) -> z = u)"
def G(s):
    r = geo(s); return all(r), "Fano plane, triangle, four-point affine plane: " + " ".join("true" if x else "false" for x in r)
def L14():
    import re
    sig = {}
    for s in (G13, G14i, G16):
        for p, a in re.findall(r"(Pu|Gr|Inc)\(([^)]*)\)", s): sig.setdefault(p, set()).add(a.count(",") + 1)
    return sig == {"Pu": {1}, "Gr": {1}, "Inc": {2}}, "predicates of r13-r17 with their places: Pu 1, Gr 1, Inc 2; fixes the three predicates, not order or variables"
def L15(): return G("all x. all y. (Pu(x) & Pu(y) -> (ex z. (Gr(z) & Inc(x,z))))")
def L16(): return G(G13)
def L17():
    a = G(G14t); b = valid_upto(f"({G13}) & ({G14t}) & (ex x. Pu(x)) & (ex x. Gr(x)) -> (all u. (Gr(u)))", 3)
    return a[0], a[1] + ("; with r13 it makes everything a line (no countermodel up to 3)" if b is None else "")
def cand14():
    ok = []
    for p2, v in itertools.product(("Pu", "Gr"), "xyzu"):
        s = f"Pu(x) & {p2}(y) -> (ex {v}. (Inc(x,z) & Inc(y,z)))"
        s = f"all u. all z. all x. all y. ({s})"
        if all(geo(s)): ok.append((p2, v))
    return ok
def L18():
    c = cand14(); return c == [("Pu", "z")], f"8 candidates (second predicate, bound variable): {len(c)} true in all three planes"
def L19(): return G(G16)
def L20():
    a = G(G16)[0]
    r = geo("all x. all y. all z. all u. (Inc(x,z) & Inc(y,z) & Inc(x,u) & Inc(y,u) -> z = u)")
    return a, "z and u general: true; read as free variables the same thing, so the calculation says nothing between them"
def L22():
    a = show(erase("(all x. A(x)) & (all x. ex y. A(x,y))")); return erase("all x. A(x)") == ("var", "A") == erase("all x. ex y. A(x,y)"), "both become A"

# ---------- page 82 ----------
def L23(): return erase("(all x. A(x)) -> A(a)") == parse("A -> A") and taut("A -> A"), "becomes A -> A, a tautology"
def L24(): return erase("P -> B(a)") == erase("P -> (all x. B(x))"), "premise and conclusion of the schema become the same formula"
F07 = "(all x. A(x)) | ~A(a)"
F10 = "(all x. A(x)) | (all x. (~A(x) | B(x))) | (all x. (~A(x) | ~B(x)))"
def L26(): k = least_failure(F07, 3); return k == 2, f"holds for 1, fails first for {k}"
def L27(): k = least_failure(F10, 4); return k == 3, f"holds for 1 and 2, fails first for {k}"
def _two(s, t):
    for bs in itertools.product((0, 1), repeat=2):
        I = {"A": {(i,) for i in (0, 1) if bs[i]}}
        if holds(s, [0, 1], I, {}) != holds(t, [0, 1], I, {"e1": 0, "e2": 1}): return False
    return True
def L28(): return _two("all x. A(x)", "A(e1) & A(e2)"), "all 4 predicates on {1,2}"
def L29(): return _two("ex x. A(x)", "A(e1) | A(e2)"), "all 4 predicates on {1,2}"

# ---------- page 83 ----------
def S(s): return show(short(parse(s)))
def L30():
    r = [S(x) for x in ("A(e1)", "B(e2)", "B(e1,e2)")]; return r == ["A1", "B2", "B12"], "rule taken from r08 -> r09 gives A_1, B_2, B_12: one candidate"
def L31():
    vs = set()
    for s in ("all x. (A | B(x))", "ex x. ~A(x)"):
        import re; vs |= set(re.findall(r"[AB]\d*", show(short(expand(s)))))
    return {"A", "B1", "B2", "A1"} <= vs, "variables of the transformed r11 and r13: " + ", ".join(sorted(vs)) + "; a family, B alone does not occur there"
F0 = "(ex x. all y. A(x,y)) -> (all y. ex x. A(x,y))"
F8 = "((all y. A(e1,y)) | (all y. A(e2,y))) -> ((ex x. A(x,e1)) & (ex x. A(x,e2)))"
F9 = "(A11 & A12) | (A21 & A22) -> (A11 | A21) & (A12 | A22)"
def L32(): a = noc(F0, 3); return a[0] and expand(F0, deep=False) == parse(F8), a[1] + "; its outer transformation is r08 sign for sign"
def L33(): return short(expand(F8)) == parse(F9), "transformation of r08 is r09 sign for sign"
def L34(): return taut(F9), "truth table, 16 lines"
F11 = "~(all x. A(x)) <-> (ex x. ~A(x))"; F12 = "~(A1 & A2) <-> ~A1 | ~A2"
F13 = "(all x. (A | B(x))) <-> A | (all x. B(x))"; F14 = "(A | B1) & (A | B2) <-> A | (B1 & B2)"
def L35(): return noc(F11, 4)
def L36(): return short(expand(F11)) == parse(F12) and taut(F12), "is the transformation of r11, and a tautology"
def L37(): return noc(F13, 4)
def L38(): return short(expand(F13)) == parse(F14) and taut(F14), "is the transformation of r13, and a tautology"
AX = "(all x. A(x)) -> A(a)"
def _ax(i): return short(expand(ren(parse(AX), {"a": f"e{i}"})))
def L39(): return valid_upto(AX, 4) is None, "no countermodel up to 4"
def L40(): return _ax(1) == parse("A1 & A2 -> A1") and taut("A1 & A2 -> A1"), "a := 1 in r16; tautology"
def L41():
    c = [c for c in ("A1", "A2") if ("imp", parse("A1 & A2"), parse(c)) == _ax(2)]
    return c == ["A2"] and taut("A1 & A2 -> A2"), "a := 2 in r16 gives one formula, A_1 & A_2 -> A_2; tautology"
def L42(): return follows(["P -> B1", "P -> B2"], "P -> B1 & B2"), "follows by truth table (stronger than: identical if both are)"

NOT = {"L21": "consistency is a statement about all derivations", "L25": "statement about all derivations; L23, L24 are its two cases on the page"}
if __name__ == "__main__":
    for i in range(1, 43):
        k = f"L{i:02d}"
        if k in NOT: print(k, "not checkable", NOT[k], sep="\t"); continue
        ok, why = globals()[k](); print(k, "PASS" if ok else "FAIL", why, sep="\t")
