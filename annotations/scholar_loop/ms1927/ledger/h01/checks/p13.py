"""Page 13.  A real is a lower class of pairs {p/m < r}; r runs over a sample of rational and quadratic values."""
from common import *
from logic import follows, taut
import itertools
from p12 import normal

RAT = [(2, 3), (1, 1), (5, 2), (1, 4), (3, 1), (7, 5)]
q = lambda k, n=1: S(F(k, n))
def eqs(op, r, s, t): return same_up_to_equality(op, r, s, t, PAIRS[::2])

def L31():
    # definitions through magnitudes, several units: the result as a set of pairs does not depend on alpha
    ok = True
    for M in MAGS[:6]:
        for N in MAGS[3:8]:
            res = set()
            for a in (S(1), R2, S(F(5, 3)), S(3) - R2):
                b, c = M*a, N*a; eta = N*b
                res.add((tuple(a/m*p < b + c for p, m in PAIRS), tuple(a/m*p < eta for p, m in PAIRS)))
            ok &= len(res) == 1
    return ok, "M+N and M.N through 4 different units give one and the same set"
def L32():
    d = literal_diff('+', S(F(3, 5)), S(F(3, 5)), S(F(6, 5)))
    dd = [literal_diff('+', r, s, r+s, 14) for r in MAGS for s in MAGS]
    return d is None, f"M=N=3/5: the pair {d} belongs to 6/5 but is not of the form; fails for {sum(x is not None for x in dd)} of {len(dd)} sample pairs"
def L33():
    ok = all(same_up_to_equality('+', r, s, r+s) for r in MAGS for s in MAGS)
    n, sv = mutants("F(p*n+q*m)/(m*n)==p/m+q/n", "pqmn")
    return ok, f"81 sums, pairs taken up to equality (p.12); as a formula {len(sv)} of {n} one-letter changes hold"
def L34():
    ok = all((x < y) == (all(inset(y, p) for p in PAIRS if inset(x, p)) and any(inset(y, p) and not inset(x, p) for p in PAIRS + [w for w in [between(x, y) if x < y else None] if w])) for x in MAGS for y in MAGS)
    return ok, "M<N as magnitudes = proper inclusion, 81 pairs; without 'echte' M<M would hold"
def L35():
    d = literal_diff('*', S(F(3, 5)), S(F(3, 5)), S(F(9, 25)))
    dd = [literal_diff('*', r, s, r*s, 14) for r in MAGS for s in MAGS]
    return d is None, f"M=N=3/5: the pair {d} belongs to 9/25 but is not of the form; fails for {sum(x is not None for x in dd)} of {len(dd)} sample pairs"
def L36():
    ok = all(same_up_to_equality('*', r, s, r*s) for r in MAGS for s in MAGS)
    n, sv = mutants("F(p*q)/(m*n)==(p/m)*(q/n)", "pqmn")
    return ok, f"81 products, up to equality; {len(sv)} of {n} one-letter changes of the formula hold"
def L37():
    return all((p < m) == inset(S(1), (p, m)) for p, m in PAIRS) and normal(S(1)) and all(eqs('*', r, S(1), r) for r in MAGS), "p<m is normal, the measure of alpha in the unit alpha, and neutral for the product"
def L38():
    return all((p < 2*m) == inset(S(2), (p, m)) for p, m in PAIRS) and normal(S(2)) and eqs('+', S(1), S(1), S(2)), "p<2m is normal and equals one + one"
def L39():
    return all(normal(q(m, n)) and all((p*n < m*k) == (S(1)/k*p < S(1)/n*m) for p, k in PAIRS) for m, n in RAT), "(m/n) = {(p,k): pn<mk}, normal, the measure of m.alpha/n"
def L40():
    ok = all((q(*x) < r) == inset(r, x) for r in MAGS for x in PAIRS)
    sw = all((q(x[1], x[0]) < r) == inset(r, x) for r in MAGS for x in PAIRS)
    return ok, f"(m/n)<M iff (m,n) in M, 9 reals, 64 pairs, equality cases included; with (n,m): {sw}"
def L41():
    ok = all((p*p < 2*m*m) == inset(R2, (p, m)) for p, m in PAIRS) and normal(R2) and eqs('*', R2, R2, S(2))
    return ok, "p^2<2m^2 is normal and its square is 'two'"
def L42():
    add = lambda x, y: (x[0]*y[1] + y[0]*x[1], x[1]*y[1]); mul = lambda x, y: (x[0]*y[0], x[1]*y[1])
    P = [(a, b) for a in range(1, 5) for b in range(1, 5)]; T = list(itertools.product(P, repeat=3))
    lit = all(add(x, add(y, z)) == add(add(x, y), z) and add(x, y) == add(y, x) and mul(x, mul(y, z)) == mul(mul(x, y), z) and mul(x, y) == mul(y, x) for x, y, z in T)
    dis = all(rat(mul(x, add(y, z))) == rat(add(mul(x, y), mul(x, z))) for x, y, z in T)
    dl = all(mul(x, add(y, z)) == add(mul(x, y), mul(x, z)) for x, y, z in T)
    sets = all(r*(s+t) == r*s + r*t for r in MAGS for s in MAGS for t in MAGS)
    return lit and dis and sets, f"associative and commutative pair by pair; distributive up to equal pairs (literally equal: {dl})"
def L43(): return all(not (r+s == r) and (r < r+s) for r in MAGS for s in MAGS), "M+N > M for 81 pairs"
def L44():
    ok = True
    for r in MAGS:
        for s in MAGS:
            if r == s: continue
            lo, hi = (r, s) if r < s else (s, r); x = hi - lo
            ok &= normal(x) and same_up_to_equality('+', lo, x, hi, PAIRS[::3])
    return ok, "difference is a normal set and solves one of the two equations, 72 pairs"
def L45():
    f = follows(["A1 & A2 -> C1", "~C1"], "~(A1 & A2)")       # A1: M+X=N, A2: N+Y=M, C1: M+(X+Y)=M (associativity), ~C1: property 2
    z2 = any((m+x) % 2 == n and (n+y) % 2 == m for m in (0, 1) for n in (0, 1) for x in (0, 1) for y in (0, 1) if m != n)
    return bool(f) and z2, "both equations give M+(X+Y)=M against 2); in the group of 2 elements, where 2) fails, both are solvable"
def L46():
    return all((x < y) == ((y - x).sign() > 0) for x in MAGS for y in MAGS) and L34()[0] and L44()[0], "order by solvability of M+X=N = order by proper inclusion"
def L47(): return all(same_up_to_equality('*', r, S(1), r) for r in MAGS), "M.E = M for 9 reals with E = {p<m}"
def L48(): return all(normal(S(1)/r) and eqs('*', r, S(1)/r, S(1)) for r in MAGS), "reciprocal is a normal set and solves the equation, 9 reals"
def L49():
    n = ok = 0
    for k in (1, 2, 3):
        cells = [(i, j) for i in range(k) for j in range(i, k)]
        for v in itertools.product(range(k), repeat=len(cells)):
            t = {}
            for (i, j), x in zip(cells, v): t[i, j] = t[j, i] = x
            if any(t[t[a, b], c] != t[a, t[b, c]] for a in range(k) for b in range(k) for c in range(k)): continue
            for e in range(k):
                if all(t[e, a] == a for a in range(k)):
                    n += 1; ok += all(sum(t[m, x] == e for x in range(k)) <= 1 for m in range(k))
    return n == ok, f"in all {n} commutative semigroups with unit of 1 to 3 elements at most one solution; X = X(MY) = (XM)Y = Y"
def L50(): return all(eqs('+', q(n), S(1), q(n+1)) for n in range(1, 7)), "(n)+E = (n+1), n<=6"
def L51(): return all((p < m) == (p*1 < 1*m) for p, m in PAIRS) and L47()[0], "(1) = (1/1) = {p<m} is the unit"
def L52():
    ok = all(eqs('*', q(n), q(1, n), S(1)) and all((q(n)*q(a, b) == S(1)) == (F(a, b) == F(1, n)) for a, b in PAIRS) for n in range(1, 7))
    old = all(q(n)*q(k, n) == S(1) for n in range(1, 5) for k in range(1, 5))
    return ok, f"(n).M=(1) only for M=(1/n), n<=6; with the deleted k for 1 on the right: {old}"
def L53():
    n, sv = mutants("(1/n)*k==k/n", "nk"); return all(eqs('*', q(1, n), q(k), q(k, n)) for n in range(1, 5) for k in range(1, 5)), f"n,k<=4; {len(sv)} of {n} one-letter changes hold"
def L54():
    ok = all(eqs('+', q(k, n), q(1, n), q(k+1, n)) for n in range(1, 5) for k in range(1, 5))
    noprime = grid("k/n==k/n+1/n", "kn")
    dist = grid("(k+1)*(1/n)==k*(1/n)+1*(1/n)", "kn")
    return ok and dist, f"n,k<=4, from the distributive law; without the stroke on k: {noprime}"
def L55():
    n, sv = mutants("n*(k/n)==k", "nk"); return all(eqs('*', q(n), q(k, n), q(k)) for n in range(1, 5) for k in range(1, 5)), f"n,k<=4; {len(sv)} of {n} one-letter changes hold"
def L60():
    c = lambda s: s.count("(") - s.count(")")
    return c("(dass folgt aus dem vorigen)") == 0 and c("(dass folgt (aus dem vorigen)") != 0, "brackets counted: two opened, one closed as read; balanced without the second"
