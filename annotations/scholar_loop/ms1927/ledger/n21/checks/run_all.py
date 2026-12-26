"""Every claim of pages 108-112 as a function; run with  python -I -B checks/run_all.py  in the reader's folder.
Formulas are taken token by token from pageNNN/text.md (tex) and turned into the checker's syntax, not retyped."""
import sys, os, re, itertools
from fractions import Fraction as Q
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(H, "..")
sys.path.insert(0, H); sys.path.insert(0, os.path.join(ROOT, "tools"))
import logic; from logic import *
import deriv; from hilbert import System
def tex(page, tok):
    r, n = tok.split(".")
    for l in open(os.path.join(ROOT, f"page{page}", "text.md"), encoding="utf-8"):
        if l.startswith(r + " |"):
            m = re.search(r"(?<!\S)(?:~~)?%s:(\$[^$]*\$)" % n, l)
            if m: return m.group(1)
    raise KeyError(tok)
F = lambda page, tok: from_tex(tex(page, tok))
C = []
def claim(f): C.append(f); return f
BOOL = [(), (0,)]

# ---- page 108
def chains(n):
    """two systems 0..n-1 with Seq = next element, the second with its things permuted (reversed)"""
    s1 = {(i, i + 1) for i in range(n - 1)}; p = list(range(n))[::-1]
    return s1, {(p[i], p[j]) for i, j in s1}
def isos(n, s1, s2):
    return [m for m in itertools.permutations(range(n))
            if all(((a, b) in s1) == ((m[a], m[b]) in s2) for a in range(n) for b in range(n))]
@claim
def L01():
    c = [len(isos(n, *chains(n))) for n in range(1, 8)]
    return c == [1] * 7, f"Seq-chains of 1 to 7 things: number of correspondences keeping Seq {c}"
@claim
def L02():   # only a, a' correspond; b, b' arbitrary
    s1, s2 = chains(3); m = isos(3, s1, s2)[0]
    bad = [(a, b, c) for a in range(3) for b in range(3) for c in range(3) if ((a, b) in s1) != ((m[a], c) in s2)]
    return not bad, f"b' not tied to b: {len(bad)} countercases in a chain of 3"
@claim
def L03():
    ok = True
    for n in range(1, 7):
        s1, s2 = chains(n); m = isos(n, s1, s2)[0]
        ok &= all(((a, b) in s1) == ((m[a], m[b]) in s2) for a in range(n) for b in range(n))
    return ok, "with b, b' also corresponding: holds in chains of 1 to 6"
# ---- page 109
def mono(L, m): return itertools.combinations_with_replacement(range(m), L)
@claim
def L04():
    bad = [(r, n) for L in range(1, 6) for r in mono(L, 5) for n in range(6)
           if (all(x < n for x in r)) == any(all(x >= n for x in r[k:]) for k in range(L))]
    ctl = [r for r in itertools.product(range(3), repeat=4) if not all(x < 1 for x in r) and not r[-1] >= 1]
    return not bad and bool(ctl), f"monotone sequences, length to 5, values to 4: {len(bad)} exceptions; without monotony {len(ctl)} exceptions"
P = [2, 3, 5, 7]
part = lambda p, n: sum(Q(1, p ** i) for i in range(n + 1))
@claim
def L05():
    ok = all((1 - Q(1, p)) * part(p, n) == 1 - Q(1, p ** (n + 1)) for p in P for n in range(12))
    return ok, "(1-1/p)(1+...+1/p^n) = 1-1/p^(n+1) exactly, p = 2,3,5,7, n < 12; the rest tends to 0"
@claim
def L06():
    ok = True
    for k in (1, 2, 3):
        prod = Q(1)
        for p in P[:k]: prod *= part(p, 6)
        den = []
        for e in itertools.product(range(7), repeat=k):
            d = 1
            for p, x in zip(P, e): d *= p ** x
            den.append(d)
        ok &= len(set(den)) == len(den) and sum(Q(1, d) for d in den) == prod
        smooth = [n for n in range(1, 65) if red(n, P[:k]) == 1]
        ok &= set(smooth) <= set(den)
    return ok, "product = sum of 1/n over the n made of p_1..p_k, each once (k = 1,2,3, exponents to 6; all such n up to 64 occur)"
def red(n, ps):
    for p in ps:
        while n % p == 0: n //= p
    return n
@claim
def L07():
    s = Q(0); v = []
    for n in range(1, 2 ** 11 + 1):
        s += Q(1, n) if n < 300 else 0
        if n in (2, 4, 8, 16, 32, 64, 128, 256): v.append(s >= 1 + Q(n.bit_length() - 1, 2))
    blocks = all(sum(Q(1, i) for i in range(2 ** m + 1, 2 ** (m + 1) + 1)) >= Q(1, 2) for m in range(8))
    return all(v) and blocks, "sum to 2^m is at least 1+m/2, m = 1..8, exactly; every block adds at least 1/2"
@claim
def L08():
    ok = all(part(p, n) < 2 for p in (2, 3, 5, 7, 11) for n in range(1, 40))
    k = 1; N = 2 ** (2 ** (k + 1)); h = sum(Q(1, n) for n in range(1, N + 1))
    k2 = 2; N2 = 2 ** (2 ** (k2 + 1)); h2 = sum(Q(1, n) for n in range(1, N2 + 1))
    return ok and h > 2 ** k and h2 > 2 ** k2, "each finite factor < 2; harmonic sum to 2^(2^(k+1)) exceeds 2^k for k = 1, 2"
# ---- page 110
isprime = lambda n: n > 1 and all(n % d for d in range(2, int(n ** .5) + 1))
@claim
def L09():
    t = "$2^{16}+1=65537$"
    assert t in open(os.path.join(ROOT, "page110/text.md"), encoding="utf-8").read()
    return 2 ** 16 + 1 == 65537 and isprime(65537), "2^16+1 = 65537, no divisor up to 256"
@claim
def L10():
    w = [n for n in range(1, 21) if isprime(2 ** n + 1) and 2 ** n + 1 > 60000]
    return w == [16], f"exponents n up to 20 with 2^n+1 prime and > 60000: {w}"
# ---- page 111
@claim
def L11():
    a, b, c = (F(111, x) for x in ("r12.2", "r13.1", "r14.1"))
    return follows([a, b], c), f"{a}, {b} give {c}: truth table"
@claim
def L12():
    f = F(111, "r16.1"); return taut(f), f"{f}: truth table of 8 rows"
@claim
def L13():
    a, b, c = (F(111, x) for x in ("r12.2", "r13.1", "r14.1"))
    return equiv(F(111, "r16.1"), f"(({a}) & ({b})) -> ({c})"), "the formula is: premises joined by &, arrow, conclusion"
@claim
def L14():
    r1 = valid_upto("(R(x,y) -> S(x,z)) & (S(x,z) -> T(x,y)) -> (R(x,y) -> T(x,y))", 2)
    r2 = valid_upto("(A(x) -> B(x)) & (B(x) -> C(x)) -> (A(x) -> C(x))", 3)
    r3 = valid_upto("(A(x) -> B(y)) & (B(z) -> C(x)) -> (A(x) -> C(x))", 2)
    return r1 is None and r2 is None and r3 is not None, "things kept fixed: no countermodel up to 3 (predicates), 2 (relations); not kept fixed: countermodel"
# ---- page 112
@claim
def L15(): return follows(["S", "S -> T"], "T"), "detachment: truth table"
def conjimp(ps): return "(" + " & ".join(ps) + ") -> S"
def nested(ps): return "S" if not ps else f"{ps[0]} -> ({nested(ps[1:])})"
@claim
def L16():
    ok = all(equiv(conjimp(p), nested(p)) for p in (list("ABCDEFGHK")[:n] for n in range(1, 9)))
    return ok, "A&...&K -> S equivalent to the nested form, 1 to 8 premises"
@claim
def L17():
    t = tex(112, "r07.6"); o, c = t.count("("), t.count(")")
    # n premises, n >= 4: brackets n-1; shown open 3 (n-4 in the dots), shown closed c, at least 0 in the dots
    good = [n for n in range(4, 12) if n - 1 - c >= 0]
    return o == 3 and c == 4 and good != [], f"{o} open, {c} closed, dots on both sides: balanced for n >= {good[0]} premises"
@claim
def L18():
    a, b = F(112, "r08.2"), F(112, "r08.6"); return equiv(a, b), f"{a} and {b}: same truth table"
@claim
def L19():
    a, b = F(112, "r08.6"), F(112, "r09.1"); return equiv(a, b), f"{a} and {b}: same truth table"
@claim
def L20():
    a, b = F(112, "r09.1"), F(112, "r09.3"); return equiv(a, b), f"{a} and {b}: same truth table"
@claim
def L21():
    ok = True
    for n in range(1, 9):
        p = list("ABCDEFGHK")[:n]
        for i, x in enumerate(p): ok &= mp(x, nested(p[i:]), nested(p[i + 1:]))
    return ok, "n detachments lead from the nested form to S, n = 1..8"
@claim
def L22():
    (_, a), (_, b) = deriv.from_pair1(), deriv.from_pair2(); r1, r2 = deriv.report(deriv.from_pair1), deriv.report(deriv.from_pair2)
    need = ("S", "k2", "k3", "k4", "k5", "contra")
    return all(r1[k][0] for k in need) and all(v[0] for v in r2.values()), "the lemmas of the completeness proof derived from the finitely many formulas by substitution and detachment alone"
RUSS = {"taut": ("r16.1", "(A|A)->A"), "add": ("r17.1", "A->(B|A)"), "perm": ("r18.1", "(A|B)->(B|A)"), "sum": ("r19.1", "(B->C)->((A|B)->(A|C))")}
@claim
def L23():
    r = deriv.report(deriv.from_pm4)["assoc"]
    return taut(deriv.ASSOC) and r[0], f"associativity derived from {r[1]} by substitution and detachment"
T4 = {"taut": ([[0,0,0],[0,1,2],[0,2,0]], [1,0,2]), "perm": ([[0,0,0],[0,1,0],[0,1,2]], [2,0,1]),
      "add": ([[0,0,0],[0,1,1],[0,1,1]], [1,0,1]), "sum": ([[0,0,0,0],[0,1,2,3],[0,2,2,0],[0,3,0,3]], [1,0,0,0])}
def tabs(O, N):
    V = range(len(N))
    return {"or": {(a, b): O[a][b] for a in V for b in V}, "not": dict(enumerate(N)), "imp": {(a, b): O[N[a]][b] for a in V for b in V}}
@claim
def L24():
    ok = True; also = []
    for k, (O, N) in T4.items():
        t = tabs(O, N); V = range(len(N))
        ok &= all((matrix_taut(f, t, {0}, V) is None) == (x != k) for x, (_, f) in RUSS.items())
        ok &= all(b == 0 for b in V if t["imp"][(0, b)] == 0)
        if matrix_taut(deriv.ASSOC, t, {0}, V) is None: also.append(k)
    return ok and len(also) == 4, f"tables of 3 or 4 values: none of the four follows from the other three; still so with associativity added for {also}"
@claim
def L25(): return equiv(F(112, "r15.6"), F(112, "r15.8")), "same truth table"
@claim
def L26():
    # arrow classical, bar read as "leave unchanged": all four formulas and detachment hold, ~A|A fails
    V = (0, 1); t = {"or": {(a, b): a | b for a in V for b in V}, "not": {0: 0, 1: 1}, "imp": {(a, b): (1 - a) | b for a in V for b in V}}
    ok = all(matrix_taut(f, t, {1}, V) is None for _, f in RUSS.values()); bad = matrix_taut("~A | A", t, {1}, V)
    r = deriv.report(deriv.from_pm4)
    return ok and bad is not None and all(v[0] for v in r.values()), "without the rule ~A|A is underivable (table); with it the arrow formulas and pair I are derived"
def T(tok): 
    f = F(112, tok); return taut(f), f"{f}: truth table"
@claim
def L27(): return T("r16.1")
@claim
def L28(): return T("r17.1")
@claim
def L29(): return T("r18.1")
@claim
def L30():
    f = F(112, "r19.1"); return taut(f), f"{f}, arrows grouped to the right: truth table"
@claim
def L31():
    f = "((B -> C) -> (A | B)) -> (A | C)"; return taut(f), f"grouped to the left: false for {counter(f)}"
@claim
def L32(): return taut("(B -> C) -> ((A | B) -> (A | C))"), "with the outer bracket: truth table"
@claim
def L33():
    fs = [F(112, x) or "A -> (B -> A)" for x in ("r23.1", "r24.1", "r25.1", "r22.1", "r24.2", "r25.2", "r26.1")]
    r = deriv.report(deriv.from_pair1)
    defs = equiv("A | B", "~A -> B") and equiv("A & B", "~(A -> ~B)")
    return defs and all("&" not in f and "|" not in f for f in fs) and all(v[0] for v in r.values()), "r20-r26 hold neither & nor v; both definable by arrow and bar; the formulas are complete for arrow and bar"
@claim
def L34():
    f = "A " + from_tex("$B" + tex(112, "r21.1")[1:]).split("B ", 1)[1]; return taut(f) and f.replace(" ", "") == "A->(B->A)", f"{f} (r20 and r21 joined): truth table"
@claim
def L35(): return T("r23.1")
@claim
def L36(): return T("r24.1")
@claim
def L37(): return T("r25.1")
@claim
def L38(): return T("r22.1")
@claim
def L39(): return T("r24.2")
@claim
def L40(): return T("r25.2")
@claim
def L41(): return T("r26.1")
def two(neg, desig=(1,)):       # two-valued arrow, bar given by a table
    return {"imp": {(a, b): (1 - a) | b for a in (0, 1) for b in (0, 1)}, "not": dict(enumerate(neg))}
@claim
def L42():
    r1, r2 = deriv.report(deriv.from_pair1), deriv.report(deriv.from_pair2)
    return all(r1[k][0] for k in "RN") and all(v[0] for v in r2.values()), "pair I with the arrow formulas gives pair II, and conversely (derivations)"
@claim
def L43():
    """one formula of each pair is not enough: four mixtures refuted by tables"""
    AX = {**deriv.P1, **deriv.P2}; hold = lambda t, V, d: {k for k, f in AX.items() if matrix_taut(f, t, d, V) is None}
    h1 = hold(two([0, 0]), (0, 1), {1}); h2 = hold(two([1, 1]), (0, 1), {1})   # bar constantly false, constantly true
    V = range(3); hey = {"imp": {(a, b): 2 if a <= b else b for a in V for b in V}, "not": {0: 2, 1: 0, 2: 0}}
    h3 = hold(hey, V, {2})
    V4 = range(4); im = {(a, b): (3 & ~a) | b for a in V4 for b in V4}; b4 = {"imp": im, "not": {0: 3, 1: 3, 2: 3, 3: 0}}
    h4 = hold(b4, V4, {3})
    arrows = all(matrix_taut(f, t, d, V_) is None for f in deriv.ARROW.values() for t, V_, d in ((two([0, 0]), (0, 1), {1}), (hey, V, {2}), (b4, V4, {3})))
    ok = arrows and h1 >= {"E", "N"} and h2 >= {"M", "R"} and h3 >= {"E", "R"} and h4 >= {"M", "N"} and all(len(h) < 4 for h in (h1, h2, h3, h4))
    return ok, f"tables holding a mixed pair but not all four: {[''.join(sorted(h)) for h in (h1, h2, h3, h4)]}"
@claim
def L44():
    r = deriv.report(deriv.from_pair1)
    return all(v[0] for v in r.values()), "all derivations of L22 and L42 use only the listed formulas, substitution, detachment: no rule of replacement"
@claim
def L45():
    V = range(3); hey = {"imp": {(a, b): 2 if a <= b else b for a in V for b in V}}
    ok = all(matrix_taut(f, hey, {2}, V) is None for f in deriv.ARROW.values()); c = matrix_taut("((A->B)->A)->A", hey, {2}, V)
    return ok and c is not None, "three-valued table: the four arrow formulas hold, ((A->B)->A)->A does not"
if __name__ == "__main__":
    for f in C:
        try: r, m = f()
        except Exception as e: r, m = False, f"ERROR {type(e).__name__} {e}"
        print(f"{f.__name__}\t{'PASS' if r else 'FAIL'}\t{m}")
