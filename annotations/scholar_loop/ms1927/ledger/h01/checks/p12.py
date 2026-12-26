"""Page 12 with the insertions written on pages 11 and 15."""
from common import *
from logic import taut, follows
import itertools

def L15():
    ok = True
    for a in MAGS[:6]:
        for x in PAIRS[::3]:
            for y in PAIRS[::5]:
                u, v = a/x[1]*x[0], a/y[1]*y[0]; c = x[0]*y[1] - y[0]*x[1]
                ok &= (u - v).sign() == (c > 0) - (c < 0)
    return ok, "order of pairs = order of the magnitudes p.a/m, for 6 units and pairs <= 8"
def L16():
    P = [(p, m) for p in range(1, 4) for m in range(1, 5)]; vals = sorted({rat(x) for x in P}); n1 = n2 = 0
    for bits in range(1, 2**len(P) - 1):
        A = [x for i, x in enumerate(P) if bits >> i & 1]; B = [x for i, x in enumerate(P) if not bits >> i & 1]
        n1 += all(n*p < m*q for p, m in A for q, n in B)
    for bits in range(1, 2**len(vals) - 1):
        A = [x for i, x in enumerate(vals) if bits >> i & 1]; B = [x for i, x in enumerate(vals) if not bits >> i & 1]
        n2 += max(A) < min(B)
    return n1 == n2, f"all divisions of 12 pairs / {len(vals)} magnitudes counted: {n1} and {n2}"
def L17():
    f = {(m, n): S(1)/n*m for m, n in PAIRS}
    return all(isinstance(v, S) and v > S(0) for v in f.values()) and f[(1, 2)] == f[(2, 4)], "one magnitude to each pair; not one pair to each magnitude ((1,2) and (2,4) agree)"
def L18():
    no = all(p*p != 2*m*m for m in range(1, 3000) for p in (int((2*m*m)**.5), int((2*m*m)**.5) + 1))
    desc = grid("(2*m-p)**2-2*(p-m)**2==-(p*p-2*m*m)", "pm")
    return no and desc, "p^2=2m^2 has no solution m<3000; descent (p,m)->(2m-p,p-m) keeps the equation, so none at all"
def L19():
    # cut p^2 < 2m^2 of the commensurable magnitudes: neither class has an extreme element; sqrt2 lies between, no rational does
    up = grid("((3*p+4*m)**2-2*(2*p+3*m)**2)==(p*p-2*m*m)", "pm")
    noext = all((rat((3*p+4*m, 2*p+3*m)) > rat((p, m))) == (p*p < 2*m*m) for p, m in PAIRS)
    betw = all((S(rat(x)) < R2) == (x[0]**2 < 2*x[1]**2) for x in PAIRS)
    return up and noext and betw, "cut at sqrt2: no greatest, no least, sqrt2 lies between; no commensurable magnitude generates it, so 6**) says something new"
def L20():
    # a rational cut value gives two divisions, an irrational one gives one; without last element exactly one
    Q = sorted({rat(x) for x in PAIRS}); ok = True
    for r in MAGS:
        lt = tuple(q for q in Q if S(q) < r); le = tuple(q for q in Q if S(q) <= r)
        rational = r.b == 0
        nolast = [d for d, last in ((lt, False), (le, rational)) if not last]
        ok &= (len({lt, le}) == (2 if rational and r.a in Q else 1)) and len(set(nolast)) == 1
    return ok, "at a commensurable value two divisions, one of them with a last element; the restriction leaves one"
def normal(r):
    c1 = between(S(0), r) is not None
    big = 1
    while S(big) < r: big += 1
    c2 = not inset(r, (big, 1))
    c3 = all((lambda w: w and inset(r, w) and w[0]*x[1] > x[0]*w[1])(between(S(rat(x)), r)) for x in PAIRS if inset(r, x))
    c4 = all(inset(r, y) for x in PAIRS if inset(r, x) for y in PAIRS if y[0]*x[1] < x[0]*y[1])
    return bool(c1 and c2 and c3 and c4)
def L21(): return all(normal(r) for r in MAGS), "conditions 1-4 for the classes of 9 cuts, larger pair exhibited for 3."
def L22():
    ax = taut("(Sa & (Sa -> (Gba & Sb)) & ((Eac & Gba) -> Gbc) & ((Sb & Gbc) -> Sc) & Eac) -> Sc")
    ar = all((b[0]*a[1] > a[0]*b[1]) == (b[0]*c[1] > c[0]*b[1]) for a in PAIRS for c in [(2*a[0], 2*a[1]), (3*a[0], 3*a[1])] for b in PAIRS)
    without = {x for x in PAIRS if x[0]*2 < x[1]} | {(1, 2)}        # closed downwards, not under equality
    return bool(ax) and ar and (2, 4) not in without, "from 3. and 4.: with a pair every equal pair belongs to the set; 4. alone does not give it"
def L23():
    inf = "beta infinite against alpha: every pair belongs, condition 2 fails; so 6a) is used"
    ok = all(normal(b/a) for a in (S(1), R2, S(F(2, 3))) for b in MAGS)
    return ok, "9 magnitudes, 3 units; " + inf
def L24():
    ok = all((lambda w: w and inset(y, w) and not inset(x, w))(sep(x, y)) for x in MAGS for y in MAGS if x < y)
    return ok, "a separating pair exhibited for each two of 9 magnitudes"
def sep(x, y): return between(x, y)
def L25():
    bound = all(S(rat(p)) < r for r in MAGS for p in PAIRS if inset(r, p))
    least = all(between(g, r) is not None for r in MAGS for g in MAGS + [r - S(F(1, 200))] if g < r and g > S(0))
    greatest = all(S(rat(p)) < r + 1 for r in MAGS for p in PAIRS if inset(r, p))
    return bound and least, f"r bounds its set strictly, no smaller magnitude does (pair exhibited); 'groesste' instead of 'kleinste' refuted by r+1: {greatest}"
def L26():
    # without 6**: rationals only, set p^2<2m^2; every rational bound r can be made smaller
    down = all((lambda r, t: t < r and t*t > 2)(rat((p, m)), rat((3*p+4*m, 2*p+3*m))) for p, m in PAIRS if p*p > 2*m*m)
    # with 6** but without 6a): magnitudes x + k*eps, lexicographic ; sqrt2 - k*eps are all bounds, no least one
    lex = lambda u, v: u[0] < v[0] or (u[0] == v[0] and u[1] < v[1])
    na = all(lex((S(rat(x)), 0), (R2, -k)) for x in PAIRS if inset(R2, x) for k in range(50))
    return down and na, "without 6**) (rationals) no least bound at sqrt2; with 6**) but infinitely small magnitudes none either: 6a) is used too"
def L27():
    ok = all((x == y) == all(inset(x, p) == inset(y, p) for p in PAIRS + ([sep(x, y)] if x < y else [sep(y, x)] if y < x else [])) for x in MAGS for y in MAGS)
    return ok and L25()[0], "set of the least bound = given set, different magnitudes different sets"
def L28():
    ok = all(inset(b/a, p) == (a/p[1]*p[0] < b) for a in MAGS for b in MAGS for p in PAIRS[::7])
    ok2 = all(b/a == (b*3)/(a*3) and (b/a)*(a/b) == S(1) for a in MAGS for b in MAGS)
    return ok and ok2, "set of (alpha,beta) = {p.alpha/m<beta} = ratio beta:alpha; unchanged by a common factor; the exchanged order gives the reciprocal"
def L29():
    return all(same_up_to_equality('+', b/a, c/a, (b+c)/a, PAIRS[::3]) for a in (S(1), R2, S(F(3, 2))) for b in MAGS[:6] for c in MAGS[2:7]), "set of beta+gamma = sums of pairs of the two sets (up to equal pairs), 3 units"
def L30():
    ok = True
    for a in (S(1), R2, S(F(3, 2))):
        for b in MAGS[:5]:
            for n in MAGS[2:7]:
                eta = b*n; ok &= same_up_to_equality('*', b/a, n, eta/a, PAIRS[::3])
    wrong = all((b*n) == n for b in MAGS for n in MAGS)
    return ok, f"eta = N in the unit beta: eta:alpha = M.N ; with alpha for beta in r27.12 it would be N alone, equal to M.N: {wrong}"
def L58():
    c = lambda s: s.count("(") - s.count(")")
    return c("(p,m) (q,n)") == 0 and c("(p,m)) (q,n)") != 0, "brackets counted: with the stray one unbalanced, without it balanced"
def L59():
    # candidate gamma: M.N would be the measure (or the magnitude) gamma ; gamma has the measure N
    return all(m*n == n for m in MAGS for n in MAGS), "gamma has measure N by r25; M.N = N fails unless M = 1"
