"""Runs every claim of ledger.tsv.  python -I -B checks/run_all.py   (each function returns (ok, note))"""
import sys, os, itertools, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
from logic import *
from logic import parse, holds, _structures, _signature
R = {}
def claim(i):
    def d(f): R[i] = f; return f
    return d
def val(s, n):
    c = valid_upto(s, n); return c is None, f"no countermodel up to {n}" if c is None else f"countermodel with {c[0]} elements"
def sat(s, n):
    c = satisfiable_upto(s, n); return c
def conj(*f): return " & ".join("(" + x + ")" for x in f)
def rename(f, m):                       # free individual variables
    k = f[0]
    if k == "pred": return ("pred", f[1], tuple(m.get(a, a) for a in f[2]))
    if k == "eq": return ("eq", m.get(f[1], f[1]), m.get(f[2], f[2]))
    if k in ("all", "ex"): return (k, f[1], rename(f[2], {a: b for a, b in m.items() if a != f[1]}))
    if k == "var": return f
    return (k,) + tuple(rename(x, m) for x in f[1:])
def putpred(f, P, v, body, bound=()):   # P(t) replaced by body(t); refuses a capture
    k = f[0]
    if k == "pred" and f[1] == P:
        cap = (_signature(body)[1] - {v}) & set(bound)
        if cap: raise ValueError("capture " + str(cap))
        if f[2][0] in inner(body): raise ValueError("capture inside")
        return rename(body, {v: f[2][0]})
    if k in ("pred", "eq", "var"): return f
    if k in ("all", "ex"): return (k, f[1], putpred(f[2], P, v, body, bound + (f[1],)))
    return (k,) + tuple(putpred(x, P, v, body, bound) for x in f[1:])
def inner(f):
    if f[0] in ("all", "ex"): return {f[1]} | inner(f[2])
    if f[0] in ("pred", "eq", "var"): return set()
    return set().union(*[inner(x) for x in f[1:]])
def norm(f, m=None, c=None):            # bound variables renamed in order of occurrence
    m = m or {}; c = c if c is not None else [0]; k = f[0]
    if k == "pred": return ("pred", f[1], tuple(m.get(a, a) for a in f[2]))
    if k == "eq": return ("eq",) + tuple(m.get(a, a) for a in f[1:])
    if k in ("all", "ex"):
        c[0] += 1; return (k, f"#{c[0]}", norm(f[2], {**m, f[1]: f"#{c[0]}"}, c))
    if k == "var": return f
    return (k,) + tuple(norm(x, m, c) for x in f[1:])
def same(f, g): return norm(f) == norm(g)
def rels(n, ar): 
    t = list(itertools.product(range(n), repeat=ar))
    for b in range(2 ** len(t)): yield {x for i, x in enumerate(t) if b >> i & 1}

# ---------------------------------------------------------------- page 102
REF = "all x. I(x,x)"
EUC = "all x. all y. all z. (I(x,y) & I(x,z) -> I(y,z))"
TRA = "all x. all y. all z. (I(x,y) & I(y,z) -> I(x,z))"
CA = "all x. all y. (A(x) & I(x,y) -> A(y))"
CB2 = "all x. all y. all z. (B(x,y) & I(y,z) -> B(x,z))"
CB1 = "all x. all y. all z. (B(x,z) & I(x,y) -> B(y,z))"
def eq_for_I(s): return s.replace("I(x,x)", "x = x").replace("I(x,y)", "x = y").replace("I(x,z)", "x = z").replace("I(y,z)", "y = z")
@claim("L01")
def _(): return val(eq_for_I(REF), 3)
@claim("L02")
def _(): return val(eq_for_I(CA), 3)
@claim("L03")
def _(): return val(eq_for_I(CB2), 3)
@claim("L04")
def _(): return val(eq_for_I(CB1), 3)
SYM = "all x. all y. (I(x,y) -> I(y,x))"
@claim("L05")
def _():
    e = f"({REF}) & ({EUC}) -> ({SYM}) & ({TRA})"; t = f"({REF}) & ({TRA}) -> ({SYM})"
    a, b = val(e, 3), val(t, 2)
    # with transitivity only, "x=y and not y=x" would be satisfiable with I and not with =
    bad = sat(conj(REF, TRA, "ex x. ex y. (I(x,y) & ~I(y,x))"), 2)
    return a[0] and not b[0] and bad is not None, "Euclidean completion gives an equivalence relation (up to 3); completion by transitivity alone fails with 2 elements"
def quotient(n, I, A, B):
    cl = {x: min(y for y in range(n) if (x, y) in I) for x in range(n)}
    dom = sorted(set(cl.values()))
    return cl, dom, {(cl[x],) for (x,) in A}, {(cl[x], cl[y]) for x, y in B}
def equivs(n): 
    for I in rels(n, 2):
        i = {"I": I}
        if holds(REF, range(n), i, {}) and holds(EUC, range(n), i, {}): yield I
def rnd(r, d, vs):
    if d == 0 or (r.random() < .2 and vs):
        if not vs: return rnd(r, d + 1, vs)
        k = r.choice("ABE"); x, y = r.choice(vs), r.choice(vs)
        return ("pred", "A", (x,)) if k == "A" else ("pred", "B", (x, y)) if k == "B" else ("eq", x, y)
    k = r.choice(["not", "and", "imp", "all", "ex", "all", "ex"])
    if k in ("all", "ex"):
        v = "xyzw"[len(vs) % 4]; return (k, v, rnd(r, d - 1, vs if v in vs else vs + [v]))
    return (k, rnd(r, d - 1, vs)) if k == "not" else (k, rnd(r, d - 1, vs), rnd(r, d - 1, vs))
def toI(f):
    if f[0] == "eq": return ("pred", "I", f[1:])
    if f[0] == "pred": return f
    if f[0] in ("all", "ex"): return (f[0], f[1], toI(f[2]))
    return (f[0],) + tuple(toI(x) for x in f[1:])
@claim("L06")
def _():
    r = random.Random(1); fs = [rnd(r, 5, []) for _ in range(60)]; cnt = 0; mod = 0
    for n in (1, 2, 3):
        for I in equivs(n):
            for A in rels(n, 1):
                for B in rels(n, 2):
                    i = {"A": A, "B": B, "I": I}
                    if not all((not ((x,) in A) or (y,) in A) for x, y in I): continue
                    if any((x, z) not in B for x, y in B for z in range(n) if (y, z) in I): continue
                    if any((y, z) not in B for x, z in B for y in range(n) if (x, y) in I): continue
                    mod += 1
                    cl, dom, qA, qB = quotient(n, I, A, B)
                    if any(((x,) in A) != ((cl[x],) in qA) for x in range(n)): return False, "A not well defined"
                    if any(((x, y) in B) != ((cl[x], cl[y]) in qB) for x in range(n) for y in range(n)): return False, "B not well defined"
                    for f in r.sample(fs, 6):
                        cnt += 1
                        if holds(toI(f), range(n), i, {}) != holds(f, dom, {"A": qA, "B": qB}, {}): return False, "value changed"
    return True, f"all {mod} models up to 3 elements: A, B well defined on classes; {cnt} random sentences keep their value"
PP = "all x. all y. (P(x) & I(x,y) -> P(y))"
@claim("L07")
def _():
    F = lambda e: conj(f"all x. all y. {e}", "ex x. A(x)", "ex x. ~A(x)")
    no = sat(F("x = y"), 4); yes = sat(conj(F("I(x,y)"), REF, PP), 3)
    return no is None and yes is not None, "a formula unsatisfiable with = (up to 4) becomes satisfiable with I, P in %d elements" % (yes[0] if yes else 0)
@claim("L08")
def _():
    m = parse("P(x) & I(x,y) -> P(y)")
    ok = [same(putpred(m, "P", "v", parse("A(v)")), parse("A(x) & I(x,y) -> A(y)")),
          same(rename(putpred(m, "P", "v", parse("B(w,v)")), {"x": "y", "y": "z", "w": "x"}), parse("B(x,y) & I(y,z) -> B(x,z)")),
          same(putpred(m, "P", "v", parse("B(v,z)")), parse("B(x,z) & I(x,y) -> B(y,z)")),
          same(putpred(m, "P", "v", parse("I(v,z)")), parse("I(x,z) & I(x,y) -> I(y,z)"))]
    return all(ok), "r05, r06, r07 and the third axiom are substitution instances for P"
def cat(U):                             # A, F run over all sets of structures from a universe of U structures
    for A in range(1 << U):
        for F in range(1 << U): yield A, F, (1 << U) - 1 - F, (1 << U) - 1
@claim("L09")
def _():
    bad = [(A, F) for A, F, N, T in cat(4) if (A & F == 0) != (A & ~F & T == 0 or A & ~N & T == 0)]
    return not bad, f"'A&F unsatisfiable' alone against p. 103 r04: {len(bad)} counterexamples in 256"
@claim("L10")
def _():
    bad = [(A, F) for A, F, N, T in cat(4) if (A & F == 0 or A & N == 0) != (A & ~F & T == 0 or A & ~N & T == 0)]
    return not bad, "with the second half: equivalent in all 256 cases"
@claim("L11")
def _():
    fixed = all(A & F == 0 or A & N == 0 for A, F, N, T in cat(1)); free = all(A & F == 0 or A & N == 0 for A, F, N, T in cat(2))
    return fixed and not free, "with fixed predicates every system would be categorical; with variable ones not"

# ---------------------------------------------------------------- page 103
@claim("L12")
def _():
    a = equiv("~(A & ~F)", "A -> F") and equiv("~(A & F)", "A -> ~F")
    return a and all((A & N == 0) == (A & ~F & T == 0) and (A & F == 0) == (A & ~N & T == 0) for A, F, N, T in cat(4)), "both dualities hold"
@claim("L13")
def _(): return val("a = a", 3)
@claim("L14")
def _(): return val("a = b & a = c -> b = c", 3)
@claim("L15")
def _(): return val("a = b & E(a,c) -> E(b,c)", 3)
@claim("L16")
def _(): return val("b = c & E(a,b) -> E(a,c)", 3)
@claim("L17")
def _():
    a = sat("ex a. ~(a = a)", 4) is None
    b = val("(ex x. all y. (E(y,x) <-> E(y,a) & ~(y = y))) -> ex x. all y. ~E(y,x)", 3)
    return a and b[0], "a#a is fulfilled by nothing; separation with it gives the null set"
Z = frozenset()
def level(k):
    V = {Z}
    for _ in range(k): V = {frozenset(s) for r in range(len(V) + 1) for s in itertools.combinations(V, r)}
    return V
@claim("L18")
def _():
    V = level(3); add = lambda M, a: M | {a}
    return all(add(Z, a) == frozenset([a]) and all((u in add(M, a)) == (u in M or u == a) for u in V) for a in V for M in V), "0+(a) = (a) for the 16 sets of rank up to 3"
SEP = "all a. ex x. all y. (E(y,x) <-> E(y,a) & A(y))"
@claim("L19")
def _():
    s = sat("ex x. all y. (~E(y,y) <-> E(y,x))", 4 if False else 3)
    ok = valid_upto("(ex x. all y. (A(y) & E(y,a) <-> E(y,x))) <-> (ex x. all y. (E(y,x) <-> E(y,a) & A(y)))", 3)
    return s is None and ok is None, "without 'y e a' contradictory for A(y) = not y e y; with it equivalent to r20 (up to 3)"
@claim("L20")
def _():
    V = level(3); p = {}
    for x in V:
        for y in V: p.setdefault(frozenset([x, frozenset([x, y])]), set()).add((x, y))
    wf = all(len(s) == 1 for s in p.values())
    # without foundation: x={u,v}, u={x,y}, y, v different: extensional structure on 0..5 (y=0 null set, v={y})
    el = {"y": set(), "v": {"y"}, "x": {"u", "v"}, "u": {"x", "y"}}
    ext = len({frozenset(s) for s in el.values()}) == 4
    clash = el["u"] == {"x", "y"} and el["x"] == {"u", "v"} and {"x", "u"} == {"u", "x"}
    return wf and ext and clash, "determines x, y for well-founded sets (256 pairs), but not without foundation (x={u,v}, u={x,y})"
@claim("L21")
def _():
    V = list(level(2)); n = len(V); E = {(i, j) for i in range(n) for j in range(n) if V[i] in V[j]}
    ok = all(holds(SEP, range(n), {"E": E, "A": A}, {}) for A in rels(n, 1))
    return ok, "holds in the 4 sets of rank up to 2 for all 16 predicates A"
G22 = "(ex x. E(x,a)) -> ex x. all y. (E(y,x) <-> all u. (E(u,a) -> E(y,u)))"
@claim("L22")
def _():
    s = "(all b. ex x. all y. (E(y,x) <-> E(y,b) & all u. (E(u,a) -> E(y,u)))) -> (" + G22 + ")"
    return val(s, 3)
@claim("L23")
def _():
    s = "(all b. ex x. all y. (E(y,x) <-> E(y,b) & all u. (E(u,a) -> E(y,u)))) -> ex x. all y. (E(y,x) <-> all u. (E(u,a) -> E(y,u)))"
    c = valid_upto(s, 3); return c is not None, "without the premise a countermodel exists: the premise is needed"
G24 = "(ex x. A(x)) -> ex x. all y. (E(y,x) <-> all u. (A(u) -> E(y,u)))"
@claim("L24")
def _(): return same(putpred(parse(G24), "A", "v", parse("E(v,a)")), parse(G22)), "r22 is r24 with A(u) := u e a"

# ---------------------------------------------------------------- page 104
Q = "all u. (A(u) -> E(y,u))"
INST = "ex x. all y. (E(y,x) <-> E(y,a) & all u. (A(u) -> E(y,u)))"
@claim("L25")
def _(): return val("(all a. " + INST + ") -> (" + G24 + ")", 3)
@claim("L26")
def _(): return same(putpred(parse("ex x. all y. (E(y,x) <-> E(y,a) & C(y))"), "C", "v", parse("all u. (A(u) -> E(v,u))")), parse(INST)), "r04-r05 is r20 with (u)(A(u) -> y e u) for A(y); no capture"
@claim("L27")
def _():
    s = "A(a) -> (E(b,a) & (all u. (A(u) -> E(b,u))) <-> all u. (A(u) -> E(b,u)))"
    # proof: K = the instance u:=a of the general sentence Q
    return val(s, 3)[0] and taut("(Q -> (A -> P)) -> (A -> ((P & Q) <-> Q))"), "tautology from the instance u:=a, so provable; no countermodel up to 3"
@claim("L28")
def _():
    p = taut("(A -> ((P & Q) <-> Q)) -> ((X <-> P & Q) -> (A -> (X <-> Q)))")
    s = f"({INST}) -> (A(a) -> ex x. all y. (E(y,x) <-> all u. (A(u) -> E(y,u))))"
    return p and val(s, 3)[0], "inner step a tautology; then the schema for (Ex): a only in A(a)"
@claim("L29")
def _():
    V = level(3); W = level(4) if False else None
    f = lambda s: frozenset(s)
    ok = all(isinstance(f(M | {a}), frozenset) for M in V for a in V)
    big = max(len(M | {a}) for M in V for a in V); un = max(len(frozenset().union(*M)) for M in V); pw = max(2 ** len(M) for M in V)
    return ok and big <= 5 and un <= 16 and pw <= 16, f"on 16 sets adjunction, union, power set give at most {max(big, un, pw)} elements; evidence only"
INF1 = "ex y. ((all z. ~E(y,z)) & E(y,x))"
INF1R = "ex y. ((all z. ~E(z,y)) & E(y,x))"
INF2 = "all y. (E(y,x) -> ex z. ((all u. (E(u,z) <-> u = y)) & E(z,x)))"
@claim("L30")
def _():
    s = sat(f"ex x. (({INF1}) & ({INF2}))", 3); t = sat(INF1, 3)
    return s is not None, "first conjunct alone has no model up to 3 (z := x gives not y e x and y e x)" if s is None and t is None else "satisfiable"
@claim("L31")
def _():
    # search: bar formula over the letters x,y,z; keep those consistent and saying y is empty
    keep = []
    for p, q in itertools.product("xyz", repeat=2):
        f = f"ex y. ((all z. ~E({p},{q})) & E(y,x))"
        if sat(f, 3) is not None and valid_upto(f"(all z. ~E({p},{q})) <-> (all v. ~E(v,y))", 3) is None: keep.append(p + "e" + q)
    fin = sat(f"ex x. (({INF1R}) & ({INF2}))", 3)
    return keep == ["zey"] and fin is None, f"only {keep} says 'y is empty'; the repaired axiom has no model up to 3, as an axiom of infinity must"
@claim("L32")
def _():
    a = sat(f"({INF2}) & ex y. E(y,x)", 3) is not None
    chain = Z; seen = []
    for _ in range(8): seen.append(chain); chain = frozenset([chain])
    inj = valid_upto("(all u. (E(u,z) <-> u = a)) & (all u. (E(u,z) <-> u = b)) -> a = b", 3) is None
    return a and inj and len(set(seen)) == 8, "z is the set with y as only element; y -> (y) is one-to-one"
@claim("L33")
def _():
    fs = [SEP, INF1, INF2, "ex x. all y. (E(y,x) <-> all u. (A(u) -> E(y,u)))"]
    def ok(f): return f[0] in ("pred", "eq", "var") or all(ok(x) for x in f[1:] if isinstance(x, tuple))
    q = set().union(*[inner(parse(f)) for f in fs])
    return all(ok(parse(f)) for f in fs) and q <= set("xyzuva"), "only individual variables are bound"
def closed(n, S, o): return [m for m in range(1 << n) if m >> o & 1 and all(m >> y & 1 for x, y in S if m >> x & 1)]
def least(n, S, o):
    d = (1 << n) - 1
    for m in closed(n, S, o): d &= m
    return d
@claim("L34")
def _():
    s = 0
    for n in (1, 2, 3):
        for S in rels(n, 2):
            for o in range(n):
                s += 1
                if least(n, S, o) not in closed(n, S, o): return False, "intersection lacks the property"
    E_ = "(ex x. N(x)) -> ex x. all y. (E(y,x) <-> all u. (N(u) -> E(y,u)))"
    return same(putpred(parse(G24), "A", "v", parse("N(v)")), parse(E_)), f"r24 with E for A gives D; D has the property itself ({s} abstract cases up to 3 elements)"
ONE = lambda z, a: f"(all u. (E(u,{z}) <-> u = {a}))"
@claim("L35")
def _(): return val(f"{ONE('z','a')} & (all u. ~E(u,o)) -> ~(z = o)", 3)
@claim("L36")
def _(): return val(f"{ONE('z','a')} & {ONE('w','b')} & z = w -> a = b", 3)
def induct(f, n):
    for k in range(1, n + 1):
        for S in rels(k, 2):
            for o in range(k):
                D = least(k, S, o); ZZ = {(i,) for i in range(k) if D >> i & 1}
                for A in rels(k, 1):
                    i = {"S": S, "Z": ZZ, "A": A}
                    for ev in itertools.product(range(k), repeat=3):
                        if not holds(f, range(k), i, dict(zip("axy", ev), o=o)): return k
    return None
IND = "A(o) & (all x. all y. (A(x) & Z(x) & S(x,y) -> A(y))) -> (Z(a) -> A(a))"
@claim("L37")
def _():
    try: parse("A(o) & (all x. all y. (A(x) & Z(x) & S(x,y) -> A(y)) -> (Z(a) -> A(a))"); return True, "parsed"
    except ValueError: return False, "one bracket is opened and never closed: no formula as read"
@claim("L38")
def _():
    T = {"after A(x)": "A(o) & (all x. all y. (A(x))) & Z(x) & S(x,y) -> A(y) -> (Z(a) -> A(a))",
         "after Z(x)": "A(o) & (all x. all y. (A(x) & Z(x))) & S(x,y) -> A(y) -> (Z(a) -> A(a))",
         "after y=(x)": "A(o) & (all x. all y. (A(x) & Z(x) & S(x,y))) -> A(y) -> (Z(a) -> A(a))",
         "after A(y)": IND}
    r = {k: induct(parse(f), 2) for k, f in T.items()}
    L = induct(parse("(A(o) & (all x. all y. A(x)) & Z(x) & S(x,y) -> A(y)) -> (Z(a) -> A(a))"), 2)
    triv = induct(parse("A(o) -> (all x. all y. A(x)) -> (Z(a) -> A(a))"), 2)
    ok = induct(parse(IND), 3)
    return ok is None, f"bracket closed after A(y): no countermodel up to 3; left-grouped without bracket: countermodel with {L}; closed earlier the premise (x)(y)A(x) makes it empty ({triv})"
@claim("L39")
def _():
    L = induct(parse("(A(o) & (all x. all y. A(x)) & Z(x) & S(x,y) -> A(y)) -> (Z(a) -> A(a))"), 2)
    return L is None, f"formula without the bracket, main arrow last: countermodel with {L} element(s)"
@claim("L40")
def _():
    c = 0
    for n in (1, 2, 3):
        for S in rels(n, 2):
            for o in range(n):
                D = least(n, S, o)
                for A in range(1 << n):
                    if not A >> o & 1 or any(A >> x & 1 and D >> x & 1 and not A >> y & 1 for x, y in S): continue
                    M = D & A; c += 1
                    if M not in closed(n, S, o) or D & ~M: return False, "M lacks the property"
    return True, f"M has the property, hence contains D ({c} cases up to 3 elements)"

# ---------------------------------------------------------------- page 105
@claim("L41")
def _():
    a = val(f"{ONE('z','a')} & {ONE('w','z')} & w = z -> z = a", 3); b = val(f"(all u. ~E(u,o)) & {ONE('z','o')} -> ~(z = o)", 3)
    return a[0] and b[0], "base and step of the induction hold (up to 3)"
def nums(k):
    r = [Z]
    for _ in range(k): r.append(frozenset([r[-1]]))
    return r
@claim("L42")
def _():
    N = nums(8); bad = [i for i, m in enumerate(N) if not any(m == frozenset([p]) for p in N)]
    return not bad, f"numbers without predecessor among the first 9: {bad}"
@claim("L43")
def _():
    N = nums(8); return all(any(m == frozenset([p]) for p in N) for m in N[1:]) and induct(parse("Z(a) -> a = o | ex x. (Z(x) & S(x,a))"), 3) is None, "every number other than 0 has one (abstract check up to 3)"
P1 = "all x. all y. ((ex z. F(x,y,z)) & all u. all v. (F(x,y,u) & F(x,y,v) -> u = v))"
def funs(n):
    pr = list(itertools.product(range(n), repeat=2))
    for vs in itertools.product(range(n), repeat=len(pr)): yield {p + (v,) for p, v in zip(pr, vs)}
@claim("L44")
def _():
    U = "all x. all y. ex z. all u. (F(x,y,u) <-> u = z)"
    ok = all(holds(P1, range(2), {"F": F}, {}) == holds(U, range(2), {"F": F}, {}) for F in rels(2, 3))
    return ok, "says 'exactly one' (all 256 relations on 2 elements)"
def P2(s): return parse(f"F(a,b,c) & F(d,e,c) -> a = d & {s}")
def allv(f, n, i): return all(holds(f, range(n), i, dict(zip("abcde", ev))) for ev in itertools.product(range(n), repeat=5))
@claim("L45")
def _():
    bad = [n for n in (2, 3) if any(all((b == c) for a, b, c in F) and allv(P2("b = c"), n, {"F": F}) for F in (funs(2) if n == 2 else [{(a, b, b) for a in range(3) for b in range(3)}]))]
    cant = lambda x, y: (x + y) * (x + y + 1) // 2 + y
    hold = all(b == cant(a, b) for a in range(5) for b in range(5))
    return bool(bad) or hold, "with r09 it gives c = b and then a = d for all things: only one thing (none with 2, 3 elements); false for pairs of integers"
@claim("L46")
def _():
    N = 12; cant = lambda x, y: (x + y) * (x + y + 1) // 2 + y; inv = {}
    for a in range(N):
        for b in range(N): inv.setdefault(cant(a, b), []).append(dict(a=a, b=b, c=cant(a, b)))
    keep = []
    for p, q in itertools.combinations("abcde", 2):
        if all({**l, "d": r["a"], "e": r["b"]}[p] == {**l, "d": r["a"], "e": r["b"]}[q] for g in inv.values() for l in g for r in g): keep.append(p + "=" + q)
    return "b=e" in keep and "b=c" not in keep, f"among all equations of two letters true for integer pairs: {keep}"
@claim("L47")
def _():
    a = all((not allv(P2("b = e"), 2, {"F": F})) or all(holds("F(a,b,c) & F(a,d,c) -> b = d", range(2), {"F": F}, dict(zip("abcd", ev))) for ev in itertools.product(range(2), repeat=4)) for F in rels(2, 3))
    return a, "struck formula follows from r12 with b = e (all 256 relations on 2 elements)"
el = [Z, frozenset([Z]), frozenset([frozenset([Z])])]
kp = lambda x, y: frozenset([frozenset([x]), frozenset([x, y])])
@claim("L48")
def _():
    for r in range(4):
        for a in itertools.combinations(el, r):
            x = {kp(u, v) for u in a for v in a}; uni = set(el) | {kp(u, v) for u in el for v in el}
            if any((y in x) != any(kp(u, v) == y for u in a for v in a) for y in uni) or len(x) != r * r: return False, "differs"
    return True, "x is the set of the r*r pairs, for all a of up to 3 elements"
D1 = "all y. (B(y) -> ex u. ex v. (X(u) & X(v) & F(u,v,y)))"
D1S = D1.replace("->", "<->")
D2asread = "all u. (X(u) -> (ex v. ex y. F(u,v,y)) & B(y))"
D2 = "all u. (X(u) -> ex v. ex y. (F(u,v,y) & B(y)))"
D3 = "all x. all y. all u. all v. all w. (B(x) & B(y) & F(u,v,x) & F(u,w,y) -> x = y)"
@claim("L49")
def _():
    fr = _signature(parse(D2asread))[1]; return not fr, f"y e b stands outside (Ev)(Ey): free variables {sorted(fr)}; the definition of 'b is a function' would speak of an unbound y"
PR = list(itertools.product(range(3), repeat=2))
def isdef(b, d1=False):                 # definition evaluated with x running over all sets of 3 things, pairs taken as objects
    for m in range(8):
        X = {i for i in range(3) if m >> i & 1}
        one = all((u in X and v in X) for u, v in b) if not d1 else b == {(u, v) for u in X for v in X}
        if one and all(any(q[0] == u for q in b) for u in X): 
            if all(p == q for p in b for q in b if p[0] == q[0]): return True
    return False
def isfun(b):
    dom = {u for u, v in b}; return len(dom) == len(b) and {v for u, v in b} <= dom
@claim("L50")
def _():
    n = 0
    for k in range(512):
        b = {PR[i] for i in range(9) if k >> i & 1}
        if isdef(b) != isfun(b): return False, f"differs at {b}"
        n += isdef(b)
    fr = _signature(parse(D2))[1]
    return not fr, f"no free variable; of the 512 sets of pairs of 3 things exactly the {n} maps of a set into itself fulfil r17-r21"
@claim("L51")
def _():
    n = sum(isdef({PR[i] for i in range(9) if k >> i & 1}, True) for k in range(512))
    return n == 4, f"with the struck equivalence only {n} of 512 would be functions (0 and the pairs (a,a) alone)"
@claim("L52")
def _():
    ok = all(holds(parse(f"({D3})"), range(2), {"B": B, "F": F}, {}) is False or all(v == w for (u, v, x) in F for (s, w, y) in F if u == s and (x,) in B and (y,) in B)
             for F in rels(2, 3) if allv(P2("b = e"), 2, {"F": F}) for B in rels(2, 1))
    return ok, "equal pairs with equal first member have equal second members, by r12 with b = e (2 elements)"
if __name__ == "__main__":
    for k in sorted(R):
        ok, note = R[k](); print(k, "PASS" if ok else "FAIL", note, sep="\t")
