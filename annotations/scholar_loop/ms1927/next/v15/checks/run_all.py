"""Hilbert's axiom groups I-V in the coordinate model (plane: pairs, space: triples of reals).
Symbolic checks are identities in all coordinates; sign and order checks run through all cases."""
import itertools
from fractions import Fraction as Q
import sympy as S

R = lambda s: S.symbols(s, real=True)
Z = lambda e: S.simplify(S.expand(e)) == 0
V = lambda n: S.Matrix(R(f"{n}1 {n}2 {n}3"))
dot = lambda a, b: (a.T * b)[0]
A, B, C, D, U, W = (V(n) for n in "ABCDUW")
s, t = R("s t")
K = []
def check(f): K.append(f); return f

@check
def line_unique():
    "I1, I2, plane: (a,b,c) of a line through two points is fixed up to a factor"
    x1, y1, x2, y2 = R("x1 y1 x2 y2")
    M = S.Matrix([[x1, y1, 1], [x2, y2, 1]])
    m = [M[:, [i, j]].det() for i, j in ((1, 2), (0, 2), (0, 1))]
    n = S.Matrix([m[0], -m[1], m[2]])                       # vector of minors spans the kernel at rank 2
    ok = all(Z(e) for e in M * n) and Z(m[0] - (y1 - y2)) and Z(m[1] - (x1 - x2))
    # rank 2: the minors m0, m1 vanish together only if the points coincide
    # the line of the equation is the set A + t(B-A)
    p = S.Matrix([x1 + t * (x2 - x1), y1 + t * (y2 - y1), 1])
    return ok and Z(dot(n, p))
@check
def plane_unique():
    "I4-I6, space: plane through three points has normal (B-A)x(C-A); it contains every A+s(B-A)+t(C-A)"
    n = (B - A).cross(C - A)
    return Z(dot(n, B - A)) and Z(dot(n, C - A)) and Z(dot(n, s * (B - A) + t * (C - A))) and \
        Z(dot(n, n) - (dot(B-A, B-A) * dot(C-A, C-A) - dot(B-A, C-A)**2))
@check
def planes_meet():
    "I7: the direction UxW lies in both planes with normals U, W and is 0 only for dependent normals"
    d = U.cross(W)
    return Z(dot(U, d)) and Z(dot(W, d)) and Z(dot(d, d) - (dot(U, U) * dot(W, W) - dot(U, W)**2))
@check
def enough_points():
    "I3, I8: (0,0),(1,0),(0,1) not on a line; 0,e1,e2,e3 not in a plane"
    return S.Matrix([[0, 0, 1], [1, 0, 1], [0, 1, 1]]).det() != 0 and \
        S.Matrix([[0, 0, 0, 1], [1, 0, 0, 1], [0, 1, 0, 1], [0, 0, 1, 1]]).det() != 0
@check
def between():
    "II1, II2: A+t(C-A) = C+(1-t)(A-C); C lies between A and 2C-A (t=1/2)"
    return all(Z(e) for e in A + t * (C - A) - (C + (1 - t) * (A - C))) and \
        all(Z(e) for e in A + (2 * C - A - A) / 2 - C)
@check
def between_one():
    "II3: in each of the 6 orders of three parameters exactly one is between"
    b = lambda x, y, z: x < y < z or z < y < x
    return all(sum((b(p[1], p[0], p[2]), b(p[0], p[1], p[2]), b(p[0], p[2], p[1]))) == 1
               for p in itertools.permutations(range(3)))
@check
def pasch():
    "II4: all 8 sign patterns of f(A),f(B),f(C); opposite signs give an inner zero at t=f/(f-g)"
    for a, b, c in itertools.product((1, -1), repeat=3):
        if a * b < 0 and (a * c < 0) + (b * c < 0) != 1: return False
    f, g = R("f g"); z = f / (f - g)
    return Z(f + z * (g - f)) and Z(z * (1 - z) + f * g / (f - g)**2)   # f*g<0 makes z(1-z)>0, so 0<z<1
@check
def seg_layoff():
    "III1: |A + r e - A|^2 = r^2 for |e|=1; r>0 unique"
    r, q = S.symbols("r q", positive=True); e = S.Matrix([(1 - s**2) / (1 + s**2), 2 * s / (1 + s**2)])
    return Z(dot(e, e) - 1) and Z(dot(r * U, r * U) - r**2 * dot(U, U)) and S.solve(S.Eq(q**2, r**2), q) == [r]
@check
def seg_add():
    "III3: B=A+t(C-A): |AB|=t|AC|, |BC|=(1-t)|AC|, sum |AC|"
    P = A + t * (C - A); l = dot(C - A, C - A)
    return Z(dot(P - A, P - A) - t**2 * l) and Z(dot(C - P, C - P) - (1 - t)**2 * l)
@check
def angle_layoff():
    "III4: unit w=x e+y f with w.e=c, y>0 is unique: x=c, y=sqrt(1-c^2); 1-c^2>0 by Lagrange"
    c = R("c"); y = S.symbols("y", positive=True)
    lag = Z(dot(U, U) * dot(W, W) - dot(U, W)**2 - dot(U.cross(W), U.cross(W)))
    v = S.sqrt(1 - c**2)
    # c^2+y^2=1 factors as (y-v)(y+v)=0, and y+v>0
    return lag and Z(S.expand((y - v) * (y + v)) - (c**2 + y**2 - 1))
@check
def sas():
    "III5: |BC|^2 and (A-B).(C-B) are functions of |AB|,|AC|,(B-A).(C-A) alone"
    p, q, k = dot(B - A, B - A), dot(C - A, C - A), dot(B - A, C - A)
    return Z(dot(C - B, C - B) - (p + q - 2 * k)) and Z(dot(A - B, C - B) - (p - k))
@check
def parallel():
    "IV: lines A+sU, B+tW of a plane with independent directions meet (Cramer)"
    a, b, u, w = (M[:2, :] for M in (A, B, U, W))
    d = u[0] * w[1] - u[1] * w[0]; r = b - a
    s0 = (r[0] * w[1] - r[1] * w[0]) / d; t0 = (r[0] * u[1] - r[1] * u[0]) / d
    return all(Z(S.together(e)) for e in a + s0 * u - b - t0 * w)
@check
def rational_plane_fails():
    "the plane over the rationals fails III1: the diagonal of the unit square laid off on the axis needs x^2=2"
    x = S.symbols("x")
    return S.Poly(x**2 - 2, x, domain="QQ").is_irreducible and dot(S.Matrix([1, 1]), S.Matrix([1, 1])) == 2
@check
def completeness_needs_v1():
    "V2 rests on V1: on pairs (a,b) in lexicographic order, a line extending b=0, n(0,1)<(1,0) for every n"
    n = S.symbols("n", integer=True, positive=True)
    e, one = (n * 0, n * 1), (S.Integer(1), S.Integer(0))
    return bool(e[0] < one[0])                             # first components decide, whatever n
@check
def examples():
    "whole model on exact rational examples: rotated copies of triangles (samples, a guard against misformulation)"
    d = lambda p, q: (p[0]-q[0])**2 + (p[1]-q[1])**2
    def cos2(o, p, q):
        k = (p[0]-o[0])*(q[0]-o[0]) + (p[1]-o[1])*(q[1]-o[1])
        return (k > 0) - (k < 0), k * k / (d(o, p) * d(o, q))
    n = 0
    for m in (Q(1, 2), Q(2, 3), Q(-3, 5)):
        c, z = (1 - m*m) / (1 + m*m), 2*m / (1 + m*m)
        for sg in (1, -1):
            f = lambda p: (c*p[0] - sg*z*p[1] + 7, z*p[0] + sg*c*p[1] - Q(1, 3))
            for T in itertools.combinations([(Q(i), Q(j)) for i in range(3) for j in range(3)], 3):
                a, b, e = T
                if (b[0]-a[0])*(e[1]-a[1]) == (b[1]-a[1])*(e[0]-a[0]): continue
                a1, b1, e1 = map(f, T); n += 1
                if not (d(a, b) == d(a1, b1) and d(a, e) == d(a1, e1) and cos2(a, b, e) == cos2(a1, b1, e1)
                        and cos2(b, a, e) == cos2(b1, a1, e1) and cos2(e, a, b) == cos2(e1, a1, b1)): return False
    return n == 6 * 76                                      # 84 triples, 8 of them collinear

if __name__ == "__main__":
    for i, f in enumerate(K, 1):
        try: ok = f()
        except Exception as x: ok = False; f.__doc__ += f" [{x!r}]"
        print(f"K{i:02d} {'PASS' if ok else 'FAIL'} {f.__doc__}")
