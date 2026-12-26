"""Referee's own checks: exact arithmetic, exhaustive on the stated finite ranges; no code of the first reader."""
from fractions import Fraction as F
from itertools import product, combinations
from math import isqrt, gcd
sub = lambda a, b: tuple(x - y for x, y in zip(a, b))
dot = lambda a, b: sum(x * y for x, y in zip(a, b))
def cross(a, b): return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])
sg = lambda x: (x > 0) - (x < 0)
def indep(u, v): return dot(u, u) * dot(v, v) != dot(u, v) ** 2
def ang(o, p, q):                       # angle as an exact number: sign and square of the cosine
    u, v = sub(p, o), sub(q, o); k = dot(u, v)
    return sg(k), F(k * k, dot(u, u) * dot(v, v))
G2 = list(product(range(5), repeat=2)); G3 = list(product(range(3), repeat=3))
T = []
def chk(f): T.append(f); return f

@chk
def lines():
    "I1-2: any two points of a line of the 5x5 grid / 3x3x3 grid give back the same line (plane and space)"
    for G in (G2, G3):
        def on(a, b): return frozenset(p for p in G if p in (a, b) or not indep(sub(b, a), sub(p, a)))
        for a, b in combinations(G, 2):
            L = on(a, b)
            if any(on(c, d) != L for c, d in combinations(L, 2)): return False
    return True
@chk
def planes():
    "I7: all pairs of planes n.x=0, m.x=0, coefficients -2..2: common non-zero point; equal iff normals dependent"
    N = [n for n in product(range(-2, 3), repeat=3) if any(n)]
    for n, m in combinations(N, 2):
        d = cross(n, m)
        if indep(n, m) != any(d) or dot(n, d) or dot(m, d): return False
    return True
@chk
def pasch():
    "II4: every triangle of the 4x4 grid, every line ax+by=c (a,b -3..3, c -9..9) missing A,B,C: 0 or exactly 2 sides met"
    G = list(product(range(4), repeat=2)); hit = 0
    Ls = {(a, b, c) for a in range(-3, 4) for b in range(-3, 4) for c in range(-9, 10) if (a, b) > (0, 0) and gcd(a, b) == 1}
    def meets(l, p, q):                 # solve for the parameter, do not use the sign rule
        d = l[0]*(q[0]-p[0]) + l[1]*(q[1]-p[1]); e = l[2] - l[0]*p[0] - l[1]*p[1]
        return d != 0 and 0 < F(e, d) < 1
    for A, B, C in combinations(G, 3):
        if not indep(sub(B, A), sub(C, A)): continue
        for l in Ls:
            if any(l[0]*p[0] + l[1]*p[1] == l[2] for p in (A, B, C)): continue
            k = meets(l, A, B) + meets(l, B, C) + meets(l, A, C)
            if k not in (0, 2): return False
            hit += k == 2
    return hit > 1000
def sas_ok(G, dist):
    seen = {}
    for A in G:
        for B in G:
            for C in G:
                if A != B and A != C and indep(sub(B, A), sub(C, A)):
                    if seen.setdefault((dist(A, B), dist(A, C), ang(A, B, C)), ang(B, A, C)) != ang(B, A, C): return False
    return len(seen) > 50
sq = lambda a, b: dot(sub(a, b), sub(a, b))
@chk
def sas():
    "III5: ALL ordered triangles of the 5x5 and 3x3x3 grids: two sides and angle at A equal => angle at B equal"
    return sas_ok(G2, sq) and sas_ok(G3, sq)
@chk
def sas_control():
    "control: the same test rejects the taxicab length"
    return not sas_ok(G2, lambda a, b: sum(abs(x) for x in sub(a, b)))
UNIT = [(F(a, c), F(b, c)) for c in range(1, 66) for a in range(-c, c+1) for b in [isqrt(c*c-a*a)] if b*b == c*c-a*a and gcd(gcd(a, b), c) == 1]
UNIT = sorted(set(UNIT + [(a, -b) for a, b in UNIT]))
@chk
def angle():
    "III4: rational unit vectors, denominator <=65: per ray e, side, angle number exactly one ray; it is ce+sqrt(1-c^2)f"
    for e in UNIT[::5]:
        f = (-e[1], e[0]); seen = {}
        for w in UNIT:
            y = dot(w, f)
            if y > 0:
                c = dot(w, e)
                if c in seen or y*y != 1 - c*c: return False
                seen[c] = w
    return len(UNIT) == 92          # 11 primitive triples x 8 + 4 axes
@chk
def lengths():
    "III3: all collinear integer triples in 5x5 with B between: |AB|+|BC|=|AC|, squared form with 4pq=(r-p-q)^2"
    n = 0
    for A, C in product(G2, repeat=2):
        for B in G2:
            if B not in (A, C) and A != C and not indep(sub(C, A), sub(B, A)) and 0 < dot(sub(B, A), sub(C, A)) < sq(A, C):
                p, q, r = sq(A, B), sq(B, C), sq(A, C); n += 1
                if not (r > p + q and (r-p-q)**2 == 4*p*q): return False
    return n > 100
@chk
def tetra():
    "V2(c): tetrahedron O,e1,e2,e3, all P off line AB with coordinates -3..3: common line of PAB, ACD leaves AB"
    A, B, C, D = (0,0,0), (1,0,0), (0,1,0), (0,0,1)
    for P in product(range(-3, 4), repeat=3):
        if not any(P[1:]): continue
        d = cross(cross(P, B), cross(C, D))     # direction of the common line through A
        if not any(d) or not indep(d, B): return False
    return True
# numbers a+b*sqrt2, exact
def m2(x, y): return (x[0]*y[0]+2*x[1]*y[1], x[0]*y[1]+x[1]*y[0])
def inv2(x): n = x[0]**2-2*x[1]**2; return (x[0]/n, -x[1]/n)
@chk
def step_b():
    "V2(b) with the rationals as old numbers: P=(sqrt2,1+k*sqrt2/7) new; PD meets a side in an old point only if PD is an old line"
    for k in range(-9, 10):
        for j in range(1, 12):
            D = F(j, 12)                         # D=(D,0) inside AB, A=(0,0), B=(1,0), C=(0,1)
            dx, dy = (-D, F(1)), (F(1), F(k, 7)) # direction P-D
            # side AC: x=0: t=D/( -dx); side BC: x+y=1: t=(1-D)/(dx+dy)
            t1 = m2((-D, F(0)), inv2(dx)); s = (dx[0]+dy[0], dx[1]+dy[1]); t2 = m2((1-D, F(0)), inv2(s))
            y1 = m2(t1, dy); y2 = m2(t2, dy)
            r = m2(dy, inv2(dx)); old = r[1] == 0  # rational slope = line with two old points
            if (y1[1] == 0) != old or (y2[1] == 0) != old: return False
    return True
# formal power series in eps, order = sign of first coefficient
N = 8
def mul(a, b): return [sum(a[i]*b[n-i] for i in range(n+1)) for n in range(N)]
def sqrt1(a):                                    # a[0]=1
    r = [F(1)]
    for n in range(1, N): r.append((a[n] - sum(r[i]*r[n-i] for i in range(1, n)))/2)
    return r
def pos(a): return next((c > 0 for c in a if c), False)
@chk
def nonarch():
    "side remark (K14) in a plane, not a line: series in eps: n*eps<1 for n<=1000; (1+p*eps)^2+(q*eps)^2 has a root to order 8"
    eps = [F(0), F(1)] + [F(0)]*(N-2); one = [F(1)] + [F(0)]*(N-1)
    if not all(pos([o - n*e for o, e in zip(one, eps)]) for n in range(1, 1001)): return False
    for p, q in product(range(-3, 4), repeat=2):
        x = [F(1), F(p)] + [F(0)]*(N-2); y = [F(0), F(q)] + [F(0)]*(N-2)
        l = [u+v for u, v in zip(mul(x, x), mul(y, y))]
        if mul(sqrt1(l), sqrt1(l)) != l: return False
    return True
if __name__ == "__main__":
    for i, f in enumerate(T, 1):
        try: ok = f()
        except Exception as x: ok = False; f.__doc__ += repr(x)
        print(f"J{i:02d} {'PASS' if ok else 'FAIL'} {f.__doc__}")
