"""All checks of answer_v2.md: K01-K18 are the proof's own (proof_checks.py, unchanged copy of the handed-in
program); K19-K25 test the three mended steps V 2 (a), (c), (d)."""
import itertools, os, sys
from fractions import Fraction as Q
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sympy as S
import proof_checks as old
K = list(old.K)
def check(f): K.append(f); return f

def sub(a, b): return tuple(x - y for x, y in zip(a, b))
def dot(a, b): return sum(x * y for x, y in zip(a, b))
def cross(a, b): return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])
O = (0, 0, 0)

# ---- V 2 (a) ----
@check
def referee_case_a():
    "V2(a)(i), the referee's case 'all segments congruent': on a line alone there is no C' off the line (I3); in the plane III5 fails for A'B'C', A'B''C'"
    def ang(v, a, b):                                     # sign and square of the angle number
        u, w = sub(a, v), sub(b, v); k = dot(u, w)
        return (k > 0) - (k < 0), Q(k * k, dot(u, u) * dot(w, w))
    A, B1, B2, C = (0, 0), (1, 0), (2, 0), (0, 1)
    cong = lambda s, t: True
    data = cong((A, B1), (A, B2)) and cong((A, C), (A, C)) and ang(A, B1, C) == ang(A, B2, C)
    line = [(i, 0) for i in range(6)]
    off = any((q[0]-p[0])*(r[1]-p[1]) != (q[1]-p[1])*(r[0]-p[0]) for p, q, r in itertools.combinations(line, 3))
    return data and ang(C, A, B1) != ang(C, A, B2) and not off

def partitions(n):
    "all equivalence relations on n things, as lists of class numbers"
    def go(p, m):
        if len(p) == n: yield p; return
        for c in range(m + 1): yield from go(p + [c], max(m, c + 1))
    yield from go([], 0)
def seg_index(n): return {s: i for i, s in enumerate(itertools.combinations(range(n), 2))}
def cls(p, ix, a, b): return p[ix[min(a, b), max(a, b)]]
def unique(p, ix, n):
    "(i): two points on one ray from a, at congruent distances, are equal"
    return all(cls(p, ix, a, b) != cls(p, ix, a, c) for a in range(n)
               for b, c in itertools.combinations(range(n), 2) if a < b or c < a)
def rays(n):
    "(a, x, y) with x between a and y"
    return [(a, x, y) for a in range(n) for x in range(n) for y in range(n) if a < x < y or y < x < a]
def transfer(p, ix, n, T={}):
    "(ii): rX = r'X', rY = r'Y', X inside rY, and X', Y' on one ray from r', but Y' inside r'X': excluded"
    if n not in T: T[n] = rays(n)
    seen = {(cls(p, ix, a, x), cls(p, ix, a, y)) for a, x, y in T[n]}      # (class of the part, class of the whole)
    return not any((w, v) in seen for v, w in seen)

@check
def induction_step():
    "V2(a)(iii): all 115975 equivalence relations on the segments of the 5 points e_k<t_k<Q<t_(k+1)<e_(k+1): with (i), (ii) never e_k e_(k+1) = t_k Q; with (i) alone it can happen"
    ix = seg_index(5); n = left = alone = 0
    for p in partitions(10):
        n += 1
        if cls(p, ix, 0, 4) != cls(p, ix, 1, 2) or not unique(p, ix, 5): continue
        alone += 1
        left += transfer(p, ix, 5)
    return n == 115975 and left == 0 and alone > 0
@check
def induction_step_equal():
    "V2(a)(iii), case e_k = t_k: points t_k<Q<t_(k+1)<e_(k+1), all 203 relations: (i) alone excludes t_k e_(k+1) = t_k Q"
    ix = seg_index(4); L = list(partitions(6))
    return len(L) == 203 and not any(unique(p, ix, 4) and cls(p, ix, 0, 3) == cls(p, ix, 0, 1) for p in L)
@check
def bound_over_K():
    "V2(a)(iii) where V1 fails: over the field K, r=0, P=z lies before every 1/n, and k copies of rP stay before k/n (k,n<=25), so only V1 is violated"
    z = lambda k: old.num({1: k})
    return all((old.num({0: Q(k, n)}) - z(k)).sign() == 1 for n in range(1, 26) for k in range(1, 26))

# ---- V 2 (c) ----
@check
def step_c():
    "V2(c): tetrahedron 0,e1,e2,e3, all P in {-3..3}^3: no plane PAB exactly for P on AB; otherwise PAB meets ACD in a further point E off AB"
    A, B, C, D = O, (1, 0, 0), (0, 1, 0), (0, 0, 1)
    acd = cross(C, D); n = on = 0
    for P in itertools.product(range(-3, 4), repeat=3):
        m = cross(B, P); n += 1
        if (m == O) != (P[1] == P[2] == 0): return False
        if m == O: on += 1; continue
        E = cross(m, acd)                                 # direction of the common line; A = 0 is on it
        if E == O or dot(E, acd) or dot(E, m) or cross(B, E) == O: return False
    return n == 343 and on == 7

# ---- V 2 (d) ----
@check
def step_d_identity():
    "V2(d): identity (p x a) x (p x b) = (p.(a x b)) p; with a, b normals of planes through QR, a x b is along QR, so the two cuts differ exactly when R is off pi"
    p, a, b = (S.Matrix(S.symbols(f"{c}1:4")) for c in "pab")
    return all(S.expand(e) == 0 for e in p.cross(a).cross(p.cross(b)) - p.dot(a.cross(b)) * p)
@check
def step_d_cases():
    "V2(d): Q=0, all pi, R, and pairs of planes through QR with entries in {-1,0,1}: R off pi gives three non-collinear points; the old wording's bad case (one common cut) occurs only with R on pi"
    v = [x for x in itertools.product((-1, 0, 1), repeat=3) if x > O]     # one of each pair x, -x
    good = bad = 0
    for R in v:
        N = [a for a in v if dot(a, R) == 0]
        for a, b in itertools.combinations(N, 2):
            for p in v:
                E, F = cross(p, a), cross(p, b)
                if E == O or F == O:
                    if dot(p, R): return False
                    continue
                same = cross(E, F) == O
                if same != (dot(p, R) == 0): return False
                bad += same; good += not same
    return good > 0 and bad > 0

if __name__ == "__main__":
    for i, f in enumerate(K, 1):
        try: ok = f()
        except Exception as x: ok = False; f.__doc__ += f" [{x!r}]"
        print(f"K{i:02d} {'PASS' if ok else 'FAIL'} {f.__doc__}")
