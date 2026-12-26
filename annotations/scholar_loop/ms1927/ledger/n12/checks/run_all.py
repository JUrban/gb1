"""Ledger checks for pages 066-069.  Run: python -I -B checks/run_all.py  (in the folder)."""
import sys, os, itertools, math
from fractions import Fraction as Fr
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import logic
from logic import holds, valid_upto, taut, follows

CLAIMS = []
def claim(lid):
    def d(f): CLAIMS.append((lid, f)); return f
    return d

# ---------- arithmetic
def least_div(m):
    """least divisor other than 1 of m (None for m < 2)"""
    if m < 2: return None
    k = 2
    while k * k <= m:
        if m % k == 0: return k
        k += 1
    return m
def prime(m): return m > 1 and least_div(m) == m

@claim("L01")
def _():
    N = 5000; ps = [p for p in range(2, 2 * N + 3) if prime(p)]
    return all(any(p > n for p in ps) and next(p for p in ps if p > n) <= 2 * n + 1 for n in range(1, N, 7)), "n < 5000 (every 7th): next prime found, below 2n+2"
@claim("L02")
def _():
    out = []
    for n in range(1, 27):
        p = least_div(math.factorial(n) + 1); out.append(p is not None and prime(p) and p > n)
    rem = all(math.factorial(n) % k == 0 for n in range(2, 200) for k in range(2, n + 1))
    return all(out) and rem, "n = 1..26: least divisor of n!+1 is prime and > n; n < 200: remainder 1 on division by 2..n"
@claim("L03")
def _(): 
    def slowprime(p): return p > 1 and all(p % d for d in range(2, p))
    return all(slowprime(least_div(m)) for m in range(2, 3000)), "m = 2..2999, primality tested by all d < p"
@claim("L04")
def _():
    bad = []
    for n in range(1, 8):
        m = math.factorial(n) + 1
        d = [k for k in range(2, m + 1) if m % k == 0]
        if any(not prime(x) for x in d): bad.append((n, next(x for x in d if not prime(x))))
    return bool(bad), f"without 'least' a non-prime divisor turns up, first (n, d) = {bad[0]}"
@claim("L05")
def _():
    m = 7
    return not prime(1) and min(k for k in range(1, m + 1) if m % k == 0) == 1, "without 'other than 1' the least divisor is always 1, not prime, not > n"
@claim("L06")
def _():
    r = valid_upto("(all x. ex p. M(x,p)) & (all x. all p. (M(x,p) -> F(x,p))) -> all x. ex p. F(x,p)", 2)
    return r is None, "no countermodel up to 2 (M the graph of the method, F: prime and greater)"
@claim("L07")
def _():
    ps = [p for p in range(2, 200) if prime(p)]
    le = [n for n in range(1, 50) if not any(p < n for p in ps)]
    return all(any(p > n for p in ps) for n in range(1, 100)) and le == [1, 2], f"'> n' passes; rival '< n' fails at n = {le}"
@claim("L08")
def _():
    def ok(g): return [n for n in range(1, 10) if not ((p := least_div(g(n))) and prime(p) and p > n)]
    f = math.factorial
    r = {"n!+1": ok(lambda n: f(n) + 1), "n!-1": ok(lambda n: f(n) - 1), "n+1": ok(lambda n: n + 1), "n!": ok(f)}
    return not r["n!+1"] and all(r[k] for k in r if k != "n!+1"), "rivals fail first at n = " + ", ".join(f"{k}: {v[0]}" for k, v in r.items() if v)

@claim("L10")
def _():
    s = ["(all x. (S(x) -> P(x))) <-> ~(ex x. (S(x) & ~P(x)))", "(all x. (S(x) -> ~P(x))) <-> ~(ex x. (S(x) & P(x)))",
         "(all x. P(x)) <-> ~(ex x. ~P(x))"]
    return all(valid_upto(x, 4) is None for x in s), "universal affirmative, universal negative, simple universal: no countermodel up to 4"
@claim("L11")
def _():
    a = [(-1) ** k for k in range(100)]
    g1 = {sum(a[:2 * k]) for k in range(1, 50)}; g2 = {1 + sum(a[1:2 * k + 1]) for k in range(1, 49)}
    N = 4000                                       # 1 - 1/2 + 1/3 ... against + - - rearranged
    s = sum((-1) ** k / (k + 1) for k in range(N)); t = sum(1 / (2 * k + 1) - 1 / (4 * k + 2) - 1 / (4 * k + 4) for k in range(N))
    return g1 == {0} and g2 == {1} and abs(s - 2 * t) < 1e-3, f"1-1+1-... bracketed gives 0 or 1; alternating harmonic {s:.3f}, rearranged {t:.3f}"

# ---------- models of the successor axioms; f a dict x -> x', one the named first thing
def ax1rel(D, S): return all(sum((x, y) in S for y in D) == 1 for x in D)
def ax2rel(D, S): return sum(all((y, x) not in S for y in D) for x in D) == 1
def ax3rel(D, S): return all(y != v for (x, y) in S for (u, v) in S if x != u)
def first(D, S): return [x for x in D if all((y, x) not in S for y in D)]
def ax4rel(D, S, one):
    for r in range(len(D) + 1):
        for M in itertools.combinations(D, r):
            if one in M and all(y in M for (x, y) in S if x in M) and len(M) < len(D): return False
    return True
D2 = (1, 2); S2 = {(1, 2), (2, 2)}                  # 1' = 2, 2' = 2

@claim("L20")
def _(): return ax1rel(D2, S2), "each of 1, 2 has one successor"
@claim("L21")
def _(): return ax2rel(D2, S2) and first(D2, S2) == [1], "1, and only 1, is no successor"
@claim("L22")
def _(): return ax4rel(D2, S2, 1), "all 4 subsets of {1,2} tried"
@claim("L23")
def _(): return not ax3rel(D2, S2), "1 /= 2 but 1' = 2': axiom 3 false, so it has to be left out"
def funcs(D):
    for v in itertools.product(D, repeat=len(D)): yield set(zip(D, v))
@claim("L24")
def _():
    m = [S for S in funcs(D2) if ax2rel(D2, S) and first(D2, S) == [1] and ax4rel(D2, S, 1)]
    return m == [S2], f"of 4 successor tables on {{1,2}} with 1 first, {len(m)} satisfies axioms 1, 2, 4: the one of the page"
@claim("L25")
def _():
    import re                                      # read from the page text: "wo k auf m und k auf m folgt" and x' = y
    here = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "page068", "text.md")
    row = next(l for l in open(here, encoding="utf8") if l.startswith("r11"))
    row = re.sub(r"(^r11 \| |(?<= ))\d+:", "", row.replace("r11 | ", "")).replace("$", "")
    words = {(int(m), int(k)) for k, m in re.findall(r"(\d) auf (\d)", row)}
    form = {(int(x), int(y)) for x, y in re.findall(r"(\d)' = (\d)", row)}
    return words == form == S2, f"parsed from r11: words {sorted(words)}, formula {sorted(form)}"
AX = {"exist": "all x. ex y. S(x,y)", "unique": "all x. all y. all z. (S(x,y) & S(x,z) -> y = z)",
      "first": "all y. ~S(y,o)", "firstunique": "all x. ((all y. ~S(y,x)) -> x = o)",
      "page46": "ex x. all y. ~S(y,x)",
      "induction": "(P(o) & all x. all y. (P(x) & S(x,y) -> P(y))) -> all x. P(x)",
      "injective": "all x. all y. all u. all v. (S(x,u) & S(y,v) & ~(x = y) -> ~(u = v))"}
def ev(k, S, D, one):
    if k == "induction":
        return all(holds(AX[k], D, {"S": S, "P": {(x,) for x in M}}, {"o": one}) for r in range(len(D) + 1) for M in itertools.combinations(D, r))
    return holds(AX[k], D, {"S": S}, {"o": one})
@claim("L26")
def _():
    r = {k: ev(k, S2, D2, 1) for k in AX}
    return all(v for k, v in r.items() if k != "injective") and not r["injective"], "formulas in Seq evaluated by logic.holds: all true but injectivity"
@claim("L27")
def _():
    def f(x): return 2
    P = [(a, b) for a in D2 for b in D2]
    page = all(f(a) != f(b) for a, b in P if a != b)
    riv = {"a=b -> a'=b'": all(f(a) == f(b) for a, b in P if a == b), "a'/=b' -> a/=b": all(a != b for a, b in P if f(a) != f(b))}
    return (not page) and all(riv.values()), "as read it is the one axiom the model violates; rivals (bar lost, or converse) hold in the model, dropping them would be idle"
@claim("L28")
def _():
    g = []
    for a, b in itertools.product(D2, repeat=2):
        S = {(1, a), (2, b)}
        if ax2rel(D2, S) and first(D2, S) == [1] and ax4rel(D2, S, 1): g.append((a, b))
    return g == [(2, 2)], f"tables (1',2') that satisfy axioms 1, 2, 4: {g}"

# ---------- pairs: exact polynomial identities.  A polynomial: {sorted tuple of letters: coefficient}
class Pol:
    def __init__(s, d): s.d = {k: v for k, v in d.items() if v}
    def __add__(s, o):
        d = dict(s.d)
        for k, v in o.d.items(): d[k] = d.get(k, 0) + v
        return Pol(d)
    def __neg__(s): return Pol({k: -v for k, v in s.d.items()})
    def __sub__(s, o): return s + (-o)
    def __mul__(s, o):
        d = {}
        for k, v in s.d.items():
            for l, w in o.d.items(): m = tuple(sorted(k + l)); d[m] = d.get(m, 0) + v * w
        return Pol(d)
    def __eq__(s, o): return s.d == o.d
def V(x): return Pol({(x,): 1})
def add(p, q): return (p[0] + q[0], p[1] + q[1])
def smul(p, q): return (p[0] * q[0] + p[1] * q[1], p[0] * q[1] + p[1] * q[0])
def cmul(p, q): return (p[0] * q[0] - p[1] * q[1], p[0] * q[1] + p[1] * q[0])
def seq(p, q): return p[0] + q[1] == p[1] + q[0]
def ceq(p, q): return p[0] == q[0] and p[1] == q[1]
X, Y, Z = (V("A"), V("B")), (V("C"), V("D")), (V("E"), V("F"))
def laws(mul, eq):
    return [eq(add(X, Y), add(Y, X)), eq(add(add(X, Y), Z), add(X, add(Y, Z))), eq(mul(X, Y), mul(Y, X)),
            eq(mul(mul(X, Y), Z), mul(X, mul(Y, Z))), eq(mul(X, add(Y, Z)), add(mul(X, Y), mul(X, Z)))]
def val(p): return p[0] - p[1]

@claim("L30")
def _():
    l = laws(smul, seq); pos = all(v > 0 for q in (add(X, Y), smul(X, Y)) for c in q for v in c.d.values())
    return all(l) and pos, "5 laws (comm., assoc., distr.) as polynomial identities; sums and products keep positive components"
@claim("L31")
def _():
    # equality <=> equal value A-B; value respects + and *, so equality is an equivalence compatible with both
    h = val(add(X, Y)) == val(X) + val(Y) and val(smul(X, Y)) == val(X) * val(Y)
    e = (X[0] + Y[1]) - (X[1] + Y[0]) == val(X) - val(Y)
    return h and e, "the equality A+D = B+C is compatible with + and *: value A-B is a homomorphism (identity)"
@claim("L32")
def _():
    x = (Y[0] + X[1], Y[1] + X[0])                                   # X + x = Y
    sub = seq(add(X, x), Y); one = Pol({(): 1}); two = one + one
    unit = seq(smul(X, (two, one)), X); neg = seq(add(X, (X[1], X[0])), (V("C"), V("C")))
    m = seq(smul((V("A"), V("A") + V("B")), (V("C"), V("C") + V("D"))), (V("E") + V("B") * V("D"), V("E")))
    R = [Fr(i, 2) for i in range(1, 8)]; inv = True
    for a in R:
        for b in R:
            if a != b:
                q = (1 / abs(a - b) + 1, Fr(1)); q = q if a > b else q[::-1]
                r = (a * q[0] + b * q[1], a * q[1] + b * q[0]); inv &= r[0] + 1 == r[1] + 2
    return sub and unit and neg and m and inv, "subtraction always solvable, unit, opposite, (-B)(-D) = BD: identities; inverse: 42 pairs"
@claim("L33")
def _():
    o = Pol({(): 1}); z = Pol({}); i = (z, o)
    l = laws(cmul, ceq); sq = ceq(cmul(i, i), (-o, z)); n = cmul(X, (X[0], -X[1]))
    return all(l) and sq and n[1] == z and n[0] == X[0] * X[0] + X[1] * X[1], "5 laws, i*i = -1, (A,B)(A,-B) = A^2+B^2: identities (hence inverse)"
@claim("L34")
def _():
    # first version: complex pairs of positive reals directly.  (1,2)(1,2) = (-3,4): not kept, this version fails
    first_fails = min(cmul((1, 2), (1, 2))) < 0
    # corrected version: pairs of signed pairs, every component positive; -(A,B) = (B,A)
    def cadd(p, q): return (add(p[0], q[0]), add(p[1], q[1]))
    def cm(p, q):
        b = smul(p[1], q[1])
        return (add(smul(p[0], q[0]), (b[1], b[0])), add(smul(p[0], q[1]), smul(p[1], q[0])))
    def eq(p, q): return seq(p[0], q[0]) and seq(p[1], q[1])
    P, Q, R = [((V(c + "1"), V(c + "2")), (V(c + "3"), V(c + "4"))) for c in "ABC"]
    l = [eq(cadd(P, Q), cadd(Q, P)), eq(cadd(cadd(P, Q), R), cadd(P, cadd(Q, R))), eq(cm(P, Q), cm(Q, P)),
         eq(cm(cm(P, Q), R), cm(P, cm(Q, R))), eq(cm(P, cadd(Q, R)), cadd(cm(P, Q), cm(P, R)))]
    pos = all(v > 0 for h in cm(P, Q) for c in h for v in c.d.values())
    return first_fails and all(l) and pos, "pairs of pairs of positive reals: 5 laws hold, components stay positive; plain pairs of positive reals: (1,2)(1,2) = (-3,4), not kept"

@claim("L35")
def _():
    ok = True
    for q in (2, 3, 5):
        P = list(itertools.product(range(q), repeat=2))
        L = {frozenset(p for p in P if (a * p[0] + b * p[1] + c) % q == 0) for a in range(q) for b in range(q) for c in range(q) if (a, b) != (0, 0)}
        ok &= all(sum(p in l and r in l for l in L) == 1 for p, r in itertools.combinations(P, 2))
        ok &= all(sum(p in m and not (m & l) for m in L) == 1 for l in L for p in P if p not in l)
        ok &= all(len(l) >= 2 for l in L) and any(len(l) < len(P) for l in L)
    # Pasch over the integers: a line missing the corners cuts 0 or 2 sides
    s = lambda l, p: l[0] * p[0] + l[1] * p[1] + l[2]
    pts = list(itertools.product(range(3), repeat=2))
    for l in itertools.product(range(-2, 3), repeat=3):
        if l[:2] == (0, 0): continue
        for t in itertools.combinations(pts, 3):
            v = [s(l, p) for p in t]
            if 0 not in v: ok &= sum(v[i] * v[j] < 0 for i, j in ((0, 1), (0, 2), (1, 2))) in (0, 2)
    return ok, "incidence and parallel axioms in coordinate planes of order 2, 3, 5; Pasch on an integer grid"

@claim("L40")
def _():
    F = ["A", "B", "~A", "A | B", "A -> B", "~(A & B)", "B -> A", "~B"]; n = 0
    for r in range(len(F) + 1):
        for T in itertools.combinations(F, r):
            sat = any(all(logic.value(logic.parse(f), {"A": a, "B": b}) for f in T) for a in (True, False) for b in (True, False))
            con = not any(follows(list(T), g) and follows(list(T), "~(" + g + ")") for g in F)
            if sat and not con: return False, f"{T}"
            n += sat
    return True, f"256 sets of propositional axioms: none of the {n} satisfiable ones yields a formula and its negation"
@claim("L41")
def _():
    F = ["A", "B", "~A", "A | B", "A -> B", "~(A & B)", "B -> A", "~B"]
    for r in range(len(F) + 1):
        for T in itertools.combinations(F, r):
            sat = any(all(logic.value(logic.parse(f), {"A": a, "B": b}) for f in T) for a in (True, False) for b in (True, False))
            con = not any(follows(list(T), g) and follows(list(T), "~(" + g + ")") for g in F)
            if con and not sat: return False, f"{T}"
    return True, "same 256 propositional sets: those without contradiction are all satisfiable (decidable case only)"
@claim("L42")
def _():
    c = {}
    for n in range(1, 7):
        D = tuple(range(1, n + 1)); c[n] = 0
        for v in itertools.product(D, repeat=n):
            if len(set(v)) == n and n - len(set(v)) == 1: c[n] += 1   # injective and exactly one non-value
    w = sum(1 for v in itertools.product(range(3), repeat=3) if 3 - len(set(v)) == 1)
    return not any(c.values()) and w > 0, f"domains of 1..6: no successor table with axioms 1, 2, 3; without 3 there are {w} on 3 things"
@claim("L43")
def _():
    r = logic.satisfiable_upto("(all x. ~L(x,x)) & (all x. all y. all z. (L(x,y) & L(y,z) -> L(x,z))) & all x. ex y. L(x,y)", 3)
    return r is None, "an order without a greatest thing (reals: a < a+b) has no model up to 3"
@claim("L44")
def _():
    a = valid_upto("~(all x. P(x)) <-> ex x. ~P(x)", 6)
    b = valid_upto("(all x. P(x)) | ex x. ~P(x)", 6)
    return a is None and b is None, "no countermodel up to 6: over a finite range the passage is harmless"
@claim("L45")
def _():
    m = []
    for bits in range(16):
        S = {p for i, p in enumerate(itertools.product(D2, repeat=2)) if bits >> i & 1}
        if ax1rel(D2, S) and ax2rel(D2, S) and ax4rel(D2, S, first(D2, S)[0]): m.append(sorted(S))
    sw = lambda S: sorted((3 - x, 3 - y) for x, y in S)
    return len(m) == 2 and sw(m[0]) == m[1], f"without 3), on two things {len(m)} relations satisfy the axioms, mirror images of each other"

if __name__ == "__main__":
    for lid, f in CLAIMS:
        try: ok, t = f()
        except Exception as e: ok, t = False, f"error {type(e).__name__}: {e}"
        print(f"{lid}\t{'PASS' if ok else 'FAIL'}\t{t}")
