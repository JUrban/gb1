"""All claims of pages 89, 90, 92, 93.  Run from the folder: python -I -B checks/run_all.py
Prints  Lnn <TAB> PASS/FAIL/not checkable <TAB> what was computed."""
import sys, os, itertools
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
from logic import *
from logic import _signature, _f

CH = []
def claim(n):
    def d(f): CH.append((n, f)); return f
    return d

def subsets(n):
    d = range(n)
    return [frozenset(x for x, b in zip(d, bs) if b) for bs in itertools.product((0, 1), repeat=n)]

def true(s, n, **sets):
    """truth of a closed formula, monadic or dyadic predicates given as sets"""
    i = {k: {t if isinstance(t, tuple) else (t,) for t in v} for k, v in sets.items()}
    return holds(parse(s), range(n), i, {})

def valid(s, n, limit=2_000_000):
    m = valid_upto(s, n, limit)
    return (m is None), (f"no countermodel up to {n}" if m is None else f"countermodel on {m[0]} elements: {m[1]} {m[2]}")

# ---- closed sentences Q1x Q2y M(A(x),A(y)) and open matrices, as sets of models.
# One monadic predicate, no equality: a sentence valid on 1 and 2 elements is valid everywhere, so this is exact.
STR = [(n, A) for n in (1, 2) for A in subsets(n)]
FULL = 2 ** len(STR) - 1
def vec(f): return sum(1 << i for i, (n, A) in enumerate(STR) if f(n, A))
MATS = [dict(zip(itertools.product((False, True), repeat=2), bits)) for bits in itertools.product((False, True), repeat=4)]
Q = {"all": all, "ex": any}
def sent(q1, q2, M):
    return vec(lambda n, A: Q[q1](Q[q2](M[(x in A, y in A)] for y in range(n)) for x in range(n)))
CLOSED = sorted({sent(a, b, M) for a in Q for b in Q for M in MATS})
def imp(p, q): return (FULL & ~p) | q

# ================= page 89
@claim("L01")
def _():
    ok = all(all((not (x in P)) == (x in (set(range(n)) - P)) for x in range(n)) for n in range(1, 5) for P in subsets(n))
    return ok, "not Phi(x) iff x in complement, all sets on 1-4 things"
@claim("L02")
def _():
    ok = all(((x in P and x in R) == (x in P & R)) and ((x in P or x in R) == (x in P | R))
             for n in range(1, 5) for P in subsets(n) for R in subsets(n) for x in range(n))
    return ok, "and = intersection, or = union, all pairs of sets on 1-4 things"
def fits(target):
    out = []
    for q in ("all", "ex"):
        for bits in itertools.product((0, 1), repeat=4):
            T = dict(zip(itertools.product((False, True), repeat=2), bits))
            if all(Q[q](T[(x in P, x in R)] for x in range(n)) == target(P, R)
                   for n in range(1, 4) for P in subsets(n) for R in subsets(n)):
                out.append((q, bits))
    return out
IMPL = ("all", (1, 1, 0, 1))
@claim("L03")
def _():
    c = fits(lambda P, R: P <= R)
    ok = c == [IMPL] and all(true("all x. (P(x) -> R(x))", n, P=P, R=R) == (P <= R) for n in range(1, 5) for P in subsets(n) for R in subsets(n))
    return ok, f"of the 32 forms Qx.(Phi(x) op Psi(x)) {len(c)} is true exactly when phi is a subset of psi: the universal one with ->"
@claim("L04")
def _():
    c = fits(lambda P, R: P == R)
    ok = all(true("all x. (P(x) <-> R(x))", n, P=P, R=R) == (P == R) for n in range(1, 5) for P in subsets(n) for R in subsets(n))
    return ok and len(c) == 1, "true exactly when phi = psi, domains 1-4; the only such form of 32"
@claim("L05")
def _():
    N = 40; S = {(m, n) for n in range(1, N + 1) for m in range(1, n)}
    return all(((a, b) in S) == (a < b) for a in range(1, N + 1) for b in range(1, N + 1)), "< on 1..40 is membership in the set of pairs with m smaller than n"
@claim("L06")
def _():
    ok = True; second = True
    for n in (1, 2, 3):
        pairs = list(itertools.product(range(n), repeat=2))
        for bs in itertools.product((0, 1), repeat=len(pairs)):
            S = {p for p, b in zip(pairs, bs) if b}
            v = true("all x. ex y. F(x,y)", n, F=S)
            ok &= v == ({p[0] for p in S} == set(range(n))); second &= v == ({p[1] for p in S} == set(range(n)))
    return ok and not second, "agrees with 'every thing occurs as first element' on all relations, domains 1-3; 'second element' would not"
@claim("L07")
def _():
    return all((v == FULL) <= ((FULL & ~v) == 0) for v in CLOSED), f"valid => negation unsatisfiable, all {len(CLOSED)} inequivalent sentences Qx Qy M (exact)"
@claim("L08")
def _():
    return all((v != 0) <= ((FULL & ~v) != FULL) for v in CLOSED), f"satisfiable => negation not valid, same {len(CLOSED)} sentences (exact)"
@claim("L09")
def _(): return None, "undecidability in general is not a finite calculation"

# ================= page 90
@claim("L10")
def _():
    s = "(ex x. A(x)) -> (all x. A(x))"
    return valid_upto(s, 1) is None and valid_upto(s, 2) is not None, "(Ex)A(x)->(x)A(x) holds on one thing, fails on two: validity depends on the domain"
EQ = {"L12": "x = x", "L13": "x = y -> (Pu(x) -> Pu(y))", "L14": "x = y -> (Gr(x) -> Gr(y))",
      "L15": "x = y -> (Inc(x,z) -> Inc(y,z))", "L16": "x = y -> (Inc(z,x) -> Inc(z,y))"}
@claim("L11")
def _():
    sig = {}; eq = False
    for s in EQ.values():
        sig.update(_signature(_f(s))[0]); eq |= "=" in s
    table = {"Pu": 1, "Gr": 1, "Inc": 2, "=": 2}            # r20-r23: A(x), B(x), C(x,y), D(x,y)
    read = {"Pu": 1, "Gr": 1, "Inc": 2, "=": 2}             # Pu(x), Gr(x), Inc(x,y), x = y
    return eq and {**sig, "=": 2} == table == read, "basic predicates used in r06-r10 and replaced in r20-r23, with their number of places: Pu 1, Gr 1, Inc 2, = 2; the listing fits (order and letters free)"
for _n, _s in EQ.items():
    claim(_n)(lambda s=_s: valid(s, 3))

def glob(M):   # open formula M(A(x),A(y)) as an axiom: true for all values
    return sent("all", "all", M)
def loc(M1, M2):  # M1 -> M2 valid with the free variables shared
    return all((not M1[(x in A, y in A)]) or M2[(x in A, y in A)] for n, A in STR for x in range(n) for y in range(n))
@claim("L17")
def _():
    bad = sum(((a & b & ~s & FULL) == 0) != (imp(a & b, s) == FULL) for a in CLOSED for b in CLOSED for s in CLOSED)
    C = [bits for bits in itertools.product((0, 1), repeat=4)]   # truth functions of two letters
    bad2 = sum(all(s[i] for i in range(4) if a[i] and b[i]) != all((not (a[i] and b[i])) or s[i] for i in range(4)) for a in C for b in C for s in C)
    return bad == bad2 == 0, f"k=2: S follows from A1, A2 iff A1&A2->S valid, all triples of {len(CLOSED)} closed sentences and of 16 truth functions (semantic form)"
@claim("L18")
def _():
    m = valid_upto("A(x) -> (all x. A(x))", 2)
    n = sum(((glob(a) & ~glob(b) & FULL) == 0) != loc(a, b) for a in MATS for b in MATS)
    return m is not None and n > 0, f"with free variables it breaks: A(x) gives (x)A(x), but A(x)->(x)A(x) has a countermodel on 2; {n} of 256 pairs of open formulas break"
AX = {"D(x,x)": "all x. D(x,x)", "A": "all x. all y. (D(x,y) -> (A(x) -> A(y)))", "B": "all x. all y. (D(x,y) -> (B(x) -> B(y)))",
      "C1": "all x. all y. all z. (D(x,y) -> (C(x,z) -> C(y,z)))", "C2": "all x. all y. all z. (D(x,y) -> (C(z,x) -> C(z,y)))"}
CONJ = " & ".join("(" + s + ")" for s in AX.values())
@claim("L19")
def _():
    S = "all x. all y. (D(x,y) & A(x) -> A(y))"
    a = valid_upto(S, 2) is not None; b = valid_upto(f"({CONJ}) -> ({S})", 2) is None
    refl = valid_upto(AX["D(x,x)"], 2) is not None
    return a and b and refl, "with A,B,C,D as variables the axioms are no longer valid by themselves, a consequence alone is not, but axioms -> consequence has no countermodel up to 2"
@claim("L20")
def _(): return None, "completeness of the rules: no finite calculation"
@claim("L21")
def _(): return None, "report on experience, no particular inference given"

# ================= page 92
@claim("L22")
def _():
    ok = all((all(M[(x in A, y in A)] for n, A in STR for x in range(n) for y in range(n))) == (glob(M) == FULL) for M in MATS)
    return ok, "open formula valid iff its universal closure is, all 16 matrices in A(x), A(y) (exact)"
@claim("L23")
def _():
    keys = list(itertools.product((False, True), repeat=3)); bad = 0
    pats = [{tuple(x in A for x in t) for t in itertools.product(range(n), repeat=3)} for n in (1, 2, 3) for A in subsets(n)]
    for bits in itertools.product((False, True), repeat=8):
        M = dict(zip(keys, bits))
        bad += all(all(M[k] for k in p) for p in pats) != all(bits)
    return bad == 0, "(x)(y)(z)A(x,y,z) valid iff A(1,2,3) a tautology: all 256 quantifier-free A over one predicate, domains 1-3"
@claim("L24")
def _():
    T = {"~(ex x. F(x))": lambda F, n: not F, "ex x. F(x)": lambda F, n: bool(F),
         "all x. F(x)": lambda F, n: not (set(range(n)) - F), "~(all x. F(x))": lambda F, n: bool(set(range(n)) - F)}
    return all(true(s, n, F=F) == t(F, n) for s, t in T.items() for n in range(1, 5) for F in subsets(n)), "the four formulas in order: empty, not empty, complement empty, complement not empty; all sets on 1-4 things"
@claim("L25")
def _():
    bad = sum(((glob(a) & ~glob(b) & FULL) == 0) != (imp(glob(a), glob(b)) == FULL) for a in MATS for b in MATS)
    neg = sum(((glob(a) & ~glob(b) & FULL) == 0) != (imp(FULL & ~glob(a), glob(b)) == FULL) for a in MATS for b in MATS)
    return bad == 0 and neg > 0, f"mark over A = closed form: axioms give S iff the implication is valid, 256 pairs, 0 exceptions; mark read as negation: {neg} exceptions"
@claim("L26")
def _():
    return {"Pu", "Gr", "Inc", "="} == set(_signature(_f(" & ".join("(" + s + ")" for s in EQ.values())))[0]) | {"="}, "the four basic signs of the axioms on p. 90; order free (24 arrangements)"
@claim("L27")
def _():
    return all(((a & ~s & FULL) == 0) == (imp(a, s) == FULL) for a in CLOSED for s in CLOSED), "S follows from A iff A->S valid, all pairs of closed sentences"
@claim("L28")
def _():
    return all(((a & ~s & FULL) != 0) == (imp(a, s) != FULL) for a in CLOSED for s in CLOSED), "S does not follow from A iff A & not S satisfiable, all pairs of closed sentences"
@claim("L29")
def _():
    # consistent = no contradiction follows: for no s do both s and not s follow
    ok = all((not any(imp(a & b, s) == FULL and imp(a & b, FULL & ~s) == FULL for s in CLOSED)) == ((a & b) != 0) for a in CLOSED for b in CLOSED)
    return ok, "consistency of A1, A2 is also satisfiability (of A1&A2), all pairs: both lines before the brace have the same right side"

# ================= page 93
@claim("L30")
def _(): return valid("all x. all y. (A(x,y) & B(x) -> A(x,y))", 3)
@claim("L31")
def _():
    a = valid("A(u,v) & B(u) -> A(u,v)", 3); b = instance_of("A12 & B1 -> A12", "A & B -> A")
    return a[0] and bool(b), "matrix with 1,2 for x,y: " + a[1] + "; becomes A12 & B1 -> A12"
@claim("L32")
def _(): return taut("A12 & B1 -> A12"), "truth table of A12 & B1 -> A12"
@claim("L33")
def _(): return valid("A(a,b) & B(a) -> A(a,b)", 3)
@claim("L34")
def _():
    m = valid_upto("(ex x. A(x)) -> (all x. A(x))", 2); return m is not None, f"countermodel: {m[0]} elements, {m[1]}"
@claim("L35")
def _(): return valid("((ex x. A(x)) -> (all x. A(x))) <-> ((all x. ~A(x)) | (all y. A(y)))", 4)
@claim("L36")
def _(): return valid("((all x. ~A(x)) | (all y. A(y))) <-> (all x. all y. (~A(x) | A(y)))", 4)
@claim("L37")
def _():
    return counter("~A1 | A2") is not None and valid_upto("all x. all y. (~A(x) | A(y))", 2) is not None, f"not a tautology: {counter('~A1 | A2')}"
@claim("L38")
def _():
    f = [(a, b) for a in (0, 1) for b in (0, 1) if not ((not a) or b)]
    return f == [(1, 0)], f"falsifying values (Phi(1), Phi(2)): {f}, the only ones"
def binary():
    pats = set()
    for n in (1, 2, 3):
        pr = list(itertools.product(range(n), repeat=2))
        for bs in itertools.product((0, 1), repeat=len(pr)):
            R = dict(zip(pr, bs))
            pats.add(sum(1 << i for i in {8 * R[x, x] + 4 * R[x, y] + 2 * R[y, x] + R[y, y] for x in range(n) for y in range(n)}))
    return sorted(pats)
@claim("L39")
def _():
    P = binary(); bad = 0; n = 0
    for M in range(2 ** 16):                              # truth functions of A(x,x), A(x,y), A(y,x), A(y,y)
        v = all(M & p for p in P); one = bool(M & 1) and bool(M & (1 << 15)); bad += v != one; n += one
    return bad == 0, f"(Ex)(Ey)A(x,y) valid iff A(1,1) a tautology: all 65536 quantifier-free A over one binary predicate, domains 1-3 ({n} valid)"
@claim("L40")
def _():
    ok = all((M & 1 and M >> 15 & 1) == all((M >> (15 if r else 0)) & 1 for r in (0, 1)) for M in range(2 ** 16))
    a = all((M[(False, False)] and M[(True, True)]) <= (vec(lambda n, A: all(M[(x in A, x in A)] for x in range(n))) == FULL) for M in MATS)
    return ok and a, "A(1,1) a tautology => (x)A(x,x) valid, all matrices"
@claim("L41")
def _():
    a = valid("(all x. R(x,x)) -> (ex x. R(x,x))", 3); b = valid("(ex x. R(x,x)) -> (ex x. ex y. R(x,y))", 3)
    return a[0] and b[0], "(x)A(x,x) -> (Ex)A(x,x) -> (Ex)(Ey)A(x,y): no countermodel up to 3"
@claim("L42")
def _():
    a = valid("ex x. ex y. (~A(x) | A(y))", 4); return a[0] and taut("~A1 | A1"), a[1] + "; its A(1,1) is a tautology"
@claim("L43")
def _(): return valid("(ex x. ex y. (~A(x) | A(y))) <-> ((ex x. ~A(x)) | (ex y. A(y)))", 4)
@claim("L44")
def _(): return valid("((ex x. ~A(x)) | (ex y. A(y))) <-> (~(all x. A(x)) | (ex x. A(x)))", 4)
@claim("L45")
def _():
    a = valid("(~(all x. A(x)) | (ex x. A(x))) <-> ((all x. A(x)) -> (ex x. A(x)))", 4); b = valid("(all x. A(x)) -> (ex x. A(x))", 4)
    return a[0] and b[0], "equivalent, and itself valid: " + b[1]
# not a claim of the page (see proofs.md): are r06-r10 enough for symmetry of =, once = is a variable D?
def extra():
    I = {"A": set(), "B": set(), "C": set(), "D": {(0, 0), (1, 1), (0, 1)}}
    return holds(parse(CONJ), range(2), I, {}) and not holds(parse("all x. all y. (D(x,y) -> D(y,x))"), range(2), I, {})

if __name__ == "__main__":
    for n, f in CH:
        r, t = f()
        print(n, "not checkable" if r is None else "PASS" if r else "FAIL", t, sep="\t")
    print("# extra: axioms r06-r10 with D for = true, symmetry of D false, on 2 elements:", extra())
