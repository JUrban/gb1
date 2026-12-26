"""Prints one line a claim: number, PASS or FAIL, what was computed.  python -I -B checks/run_all.py"""
import itertools, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
from logic import *

CL = []
def claim(n):
    return lambda g: CL.append((n, g)) or g

def rename(f, m):
    """Put individual variables for free individual variables."""
    f = parse(f) if isinstance(f, str) else f; k = f[0]
    if k == "pred": return (k, f[1], tuple(m.get(a, a) for a in f[2]))
    if k == "var": return f
    if k in ("all", "ex"): return (k, f[1], rename(f[2], {a: b for a, b in m.items() if a != f[1]}))
    return (k,) + tuple(rename(x, m) for x in f[1:])

def expand(f, k):
    """His replacement on the domain 1..k: (x)F -> F(1)&...&F(k), (Ex)F -> F(1) v ... v F(k); A(1,2) -> A12.
    k = 1 with drop: every argument is dropped (page 81)."""
    f = parse(f) if isinstance(f, str) else f; t = f[0]
    if t == "var": return f
    if t == "pred": return ("var", f[1] + "".join(a.lstrip("c") for a in f[2]))
    if t in ("all", "ex"):
        parts = [expand(rename(f[2], {f[1]: f"c{i}"}), k) for i in range(1, k + 1)]; out = parts[0]
        for p in parts[1:]: out = ("and" if t == "all" else "or", out, p)
        return out
    return (t,) + tuple(expand(x, k) for x in f[1:])

def drop(f):
    f = parse(f) if isinstance(f, str) else f; t = f[0]
    if t == "var": return f
    if t == "pred": return ("var", f[1])
    if t in ("all", "ex"): return drop(f[2])
    return (t,) + tuple(drop(x) for x in f[1:])

N = range(1, 13)
al = lambda a, b, c: a + b == c
ASS = "P(a,b,c) & P(c,d,r) & P(b,d,s) -> P(a,s,r)"
TOT = "all x. all y. ex z. P(x,y,z)"
TRANS = "(ex x. P(a,x,b)) & (ex y. P(b,y,c)) -> (ex z. P(a,z,c))"
P13 = "P(a,r,b) & P(b,s,c) & P(r,s,d) -> P(a,d,c)"
P15 = "P(r,s,d) -> (P(a,r,b) & P(b,s,c) -> P(a,d,c))"
P20 = "ex z. (P(a,r,b) & P(b,s,c) -> P(a,z,c))"
P03 = "P(a,r,b) & P(b,s,c) -> (ex z. P(a,z,c))"

@claim("L01")
def _():
    ok = all((a < c) == any(al(a, x, c) for x in N) for a in N for c in N)
    z = all((a < c) == any(al(a, x, c) for x in range(13)) for a in range(13) for c in range(13))
    return ok, f"a<c iff some x with a+x=c, for 1..12: {ok}; with 0 among the numbers: {z}"
@claim("L02")
def _():
    R = range(1, 7); S = range(1, 19)
    bad = [1 for a in R for b in R for d in R for c in S for r in S for s in S
           if al(a, b, c) and al(c, d, r) and al(b, d, s) and not al(a, s, r)]
    return not bad, "a,b,d in 1..6, c,r,s in 1..18: no counterexample" if not bad else "counterexample"
@claim("L03")
def _():
    return all(al(b, a, c) for a in N for b in N for c in range(1, 25) if al(a, b, c)), "a,b in 1..12"
@claim("L04")
def _():
    return all(any(al(x, y, z) for z in range(1, 25)) for x in N for y in N), "every sum of 1..12 exists"
@claim("L05")
def _():
    return all(a < c for a in N for b in N for c in N if a < b < c), "a,b,c in 1..12"
@claim("L06")
def _():
    lt = lambda a, c, v: parse(f"ex {v}. P({a},{v},{c})")
    f = ("imp", ("and", lt("a", "b", "x"), lt("b", "c", "y")), lt("a", "c", "z"))
    return f == parse(TRANS), "definition put into transitivity, sign for sign"
@claim("L07")
def _():
    f = rename(ASS, dict(a="a", b="r", c="b", d="s", r="c", s="d"))
    return f == parse(P13), "associative law with b,c,d,r,s := r,b,s,c,d, sign for sign"
@claim("L08")
def _():
    f = "A & B & C -> D"; g = "C -> (A & B -> D)"
    return equiv(f, g), "A&B&C->D and C->(A&B->D) equivalent"
@claim("L09")
def _():
    q = f"(all d. ({P15})) -> ((ex z. P(r,s,z)) -> ({P20}))"
    c = valid_upto(q, 2) or valid_upto("(all d. (Q(d) -> (F -> G(d)))) -> ((ex z. Q(z)) -> (ex z. (F -> G(z))))", 4)
    return c is None, "no countermodel up to 2 (as it stands), up to 4 (general form)" if c is None else str(c)
@claim("L10")
def _():
    c = valid_upto(f"({TOT}) -> (ex z. P(r,s,z))", 2); return c is None, "no countermodel up to 2"
@claim("L11")
def _():
    a = "ex z. P(r,s,z)"
    return mp(a, f"({a}) -> ({P20})", P20), "detachment, sign for sign"
@claim("L12")
def _():
    c = valid_upto(f"({P20}) <-> ({P03})", 2) or valid_upto("(ex z. (F -> G(z))) <-> (F -> (ex z. G(z)))", 4)
    return c is None, "equivalent: no countermodel up to 2 (as it stands), up to 4 (general form)"
@claim("L13")
def _():
    c = valid_upto("(all r. all s. (F(r) & G(s) -> H)) -> ((ex x. F(x)) & (ex y. G(y)) -> H)", 4) \
        or valid_upto(f"(all r. all s. ({P03})) -> ({TRANS})", 2)
    return c is None, "no countermodel up to 4 (general form), up to 2 (as it stands)"

def tables():
    """Every relation P on 2 elements; on 3 elements every P that is a function of its first two places."""
    T = list(itertools.product(range(2), repeat=3))
    for b in itertools.product((0, 1), repeat=8): yield 2, {t for t, x in zip(T, b) if x}
    Q = list(itertools.product(range(3), repeat=2))
    for v in itertools.product(range(3), repeat=9): yield 3, {q + (x,) for q, x in zip(Q, v)}
def facts(n, P):
    D = range(n)
    ass = all((a, s, r) in P for (a, b, c) in P for r in D for d in D if (c, d, r) in P for s in D if (b, d, s) in P)
    if not ass: return None
    tot = all(any((x, y, z) in P for z in D) for x in D for y in D)
    com = all((b, a, c) in P for (a, b, c) in P)
    lt = {(a, c) for (a, x, c) in P}
    return tot, com, all((a, c) in lt for (a, b) in lt for (b2, c) in lt if b == b2)
FA = [x for x in (facts(*t) for t in tables()) if x]
@claim("L14")
def _():
    m = [x for x in FA if x[0]]
    return all(x[2] for x in m), f"{len(m)} models of the two laws (2 elements: all; 3: functions), transitive in all"
@claim("L15")
def _():
    m = [x for x in FA if x[0] and not x[1]]
    return bool(m) and all(x[2] for x in m), f"{len(m)} of these models are not commutative, transitive in all; no step L07-L13 uses it"

def plane(pts, lines):
    dom = [("p", p) for p in pts] + [("l", l) for l in lines]
    return dom, {"Pu": {(x,) for x in dom if x[0] == "p"}, "Gr": {(x,) for x in dom if x[0] == "l"},
                 "Inc": {(x, y) for x in dom for y in dom if x[0] == "p" and y[0] == "l" and x[1] in y[1]}}
PL = {"triangle": plane("123", ["12", "13", "23"]), "4 points, 6 lines": plane("1234", ["12", "13", "14", "23", "24", "34"]),
      "7 points, 7 lines": plane("1234567", ["123", "145", "167", "246", "257", "347", "356"])}
def geo(f):
    return {k: holds(parse(f), d, i, {}) for k, (d, i) in PL.items()}
def gtxt(r): return "; ".join(f"{k}: {'holds' if v else 'fails'}" for k, v in r.items())
@claim("L16")
def _():
    r = geo("all x. all y. (Inc(x,y) -> Pu(x) & Gr(y))"); return all(r.values()), gtxt(r)
def line_axiom(pred, q):
    f = f"all x. all y. (Pu(x) & {pred}(y) -> (ex {q}. (Inc(x,z) & Inc(y,z))))"
    return geo(f if q == "z" else "all z. " + f)
@claim("L17")
def _():
    r = line_axiom("Gr", "x")
    good = [f"{p}(y) with (E{q})" for p in ("Gr", "Pu") for q in "xz" if all(line_axiom(p, q).values())]
    return all(r.values()), gtxt(r) + "; of the 4 readings passes only: " + ", ".join(good)
@claim("L18")
def _():
    r = geo("all x. all y. all z. all u. (~(x=y) & Inc(x,z) & Inc(y,z) & Inc(x,u) & Inc(y,u) -> z=u)")
    return all(r.values()), gtxt(r)
@claim("L20")
def _():
    fs = ["all x. A(x)", "all x. ex y. A(x,y)"]
    ok = all(drop(f) == ("var", "A") for f in fs) and all(
        holds(parse(f), [0], {"A": {t} if v else set()}, {}) == v
        for f, t in zip(fs, [(0,), (0, 0)]) for v in (True, False))
    return ok, "both become A, and have the truth value of A on one element"
@claim("L21")
def _():
    f = drop("(all x. A(x)) -> A(a)"); return f == parse("A -> A") and taut(f), "variables dropped: " + show(f)
@claim("L22")
def _():
    f, g = drop("A -> B(a)"), drop("A -> (all x. B(x))"); return f == g, "both become " + show(f)
F7 = "(all x. A(x)) | ~A(a)"
F10 = "(all x. A(x)) | (all x. (~A(x) | B(x))) | (all x. (~A(x) | ~B(x)))"
@claim("L24")
def _(): return valid_upto(F7, 1) is None, "holds in every structure of 1 element"
@claim("L25")
def _():
    c = valid_upto(F7, 2); return c is not None and c[0] == 2, f"fails on 2 elements: A={sorted(c[1]['A'])}, a={c[2]['a']}"
@claim("L26")
def _(): return valid_upto(F10, 2) is None and taut(expand(F10, 2)), "valid on 1 and 2 elements; its expansion on 1,2 is a tautology"
@claim("L27")
def _():
    c = valid_upto(F10, 3); return c is not None and c[0] == 3, f"fails on 3 elements: A={sorted(c[1]['A'])}, B={sorted(c[1]['B'])}"
def two(f, g):
    return all(holds(parse(f), [0, 1], {"A": {(i,) for i in (0, 1) if v[i]}}, {}) == value(g, {"A1": v[0], "A2": v[1]})
               for v in itertools.product((True, False), repeat=2))
@claim("L29")
def _(): return two("all x. A(x)", "A1 & A2"), "the 4 cases on a domain of 2"
@claim("L30")
def _(): return two("ex x. A(x)", "A1 | A2"), "the 4 cases on a domain of 2"

E7 = "(ex x. all y. A(x,y)) -> (all y. ex x. A(x,y))"
E8 = "(all y. A(c1,y)) | (all y. A(c2,y)) -> (ex x. A(x,c1)) & (ex x. A(x,c2))"
E9 = "(A11 & A12) | (A21 & A22) -> (A11 | A21) & (A12 | A22)"
@claim("L31")
def _(): return valid_upto(E7, 3) is None, "the formula on the paper: no countermodel up to 3"
@claim("L32")
def _():
    f = parse(E7); l, r = f[1], f[2]
    out = ("imp", ("or", *[rename(l[2], {"x": c}) for c in ("c1", "c2")]), ("and", *[rename(r[2], {"y": c}) for c in ("c1", "c2")]))
    return out == parse(E8), "outer quantifiers replaced on 1,2, sign for sign"
@claim("L33")
def _(): return expand(E8, 2) == parse(E9) == expand(E7, 2), "inner quantifiers replaced, sign for sign"
@claim("L34")
def _(): return taut(E9), "16 assignments"
D11 = "~(all x. A(x)) <-> (ex x. ~A(x))"
@claim("L35")
def _(): return valid_upto(D11, 5) is None, "no countermodel up to 5"
@claim("L36")
def _():
    f = "~(A1 | A2) <-> ~A1 | ~A2"; g = "~(A1 & A2) <-> ~A1 | ~A2"; h = "~(A1 | A2) <-> ~A1 & ~A2"
    return taut(f) and expand(D11, 2) == parse(f), f"tautology: {taut(f)}, false at {counter(f)}; with & left: tautology {taut(g)}, " \
        f"is the expansion of r11 {expand(D11, 2) == parse(g)}; with & right instead: tautology {taut(h)}, expansion {expand(D11, 2) == parse(h)}"
D13 = "(all x. (A | B(x))) <-> A | (all x. B(x))"
@claim("L37")
def _(): return valid_upto(D13, 5) is None, "no countermodel up to 5"
@claim("L38")
def _():
    f = "(A | B1) & (A | B2) <-> A | (B1 & B2)"; return taut(f) and expand(D13, 2) == parse(f), "tautology, and the expansion of r13 sign for sign"
AX = "(all x. A(x)) -> A(a)"
@claim("L39")
def _(): return valid_upto(AX, 5) is None, "no countermodel up to 5"
def ax(i):
    f = f"A1 | A2 -> A{i}"; g = f"A1 & A2 -> A{i}"; e = expand(rename(AX, {"a": f"c{i}"}), 2)
    return taut(f) and e == parse(f), f"tautology: {taut(f)}, false at {counter(f)}; with &: tautology {taut(g)}, is r16 with a:={i} {e == parse(g)}"
@claim("L40")
def _(): return ax(1)
@claim("L41")
def _(): return ax(2)
@claim("L42")
def _(): return follows(["A -> B1", "A -> B2"], "A -> B1 & B2"), "follows (so identical premises give an identical conclusion)"

if __name__ == "__main__":
    for n, g in CL:
        ok, t = g(); print(n, "PASS" if ok else "FAIL", t, sep="\t")
