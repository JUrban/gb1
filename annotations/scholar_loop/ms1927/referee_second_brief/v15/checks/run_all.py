"""Referee's own checks, exact integer / rational arithmetic, no code of the first reader.
Finite samples unless the label says 'identity'."""
import itertools as I
from fractions import Fraction as F
from math import isqrt, gcd

sub = lambda a, b: tuple(x - y for x, y in zip(a, b))
add = lambda a, b: tuple(x + y for x, y in zip(a, b))
mul = lambda k, a: tuple(k * x for x in a)
dot = lambda a, b: sum(x * y for x, y in zip(a, b))
sgn = lambda x: (x > 0) - (x < 0)
cr = lambda a, b: a[0] * b[1] - a[1] * b[0]
def cross(a, b): return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])
def indep(u, v): return dot(u, u) * dot(v, v) != dot(u, v) ** 2
def ang(o, p, q):
    "sign and square of the cosine: equal exactly when the angle numbers are equal"
    u, v = sub(p, o), sub(q, o); k = dot(u, v)
    return sgn(k), F(k * k, dot(u, u) * dot(v, v))
def prim(d):
    g = 0
    for x in d: g = gcd(g, x)
    d = tuple(x // g for x in d)
    return max(d, mul(-1, d))
J = []
def check(f): J.append(f); return f

def sas_on(pts):
    seen, n = {}, 0
    for a, b, c in I.permutations(pts, 3):
        if not indep(sub(b, a), sub(c, a)): continue
        key = (dot(sub(b, a), sub(b, a)), dot(sub(c, a), sub(c, a)), ang(a, b, c))
        val = (dot(sub(c, b), sub(c, b)), ang(b, a, c), ang(c, a, b))
        if seen.setdefault(key, val) != val: return False, n
        n += 1
    return n > len(seen) > 1, n

@check
def j1():
    "III 5, plane: all triangles of the 5x5 grid; equal data at A always give equal side and equal angles at B, C"
    return sas_on(list(I.product(range(5), repeat=2)))[0]
@check
def j2():
    "III 5, space: the same for all triangles of the 3x3x3 grid"
    return sas_on(list(I.product(range(3), repeat=3)))[0]
@check
def j3():
    "II 4: all triangles of the 3x3 grid, all lines ax+by=c missing the corners (|a|,|b|<=3, half-integer c too): 0 or 2 sides cut"
    P = list(I.product(range(3), repeat=2)); n = 0
    for T in I.combinations(P, 3):
        if cr(sub(T[1], T[0]), sub(T[2], T[0])) == 0: continue
        for a, b in I.product(range(-3, 4), repeat=2):
            if (a, b) == (0, 0): continue
            for c2 in range(-24, 25):
                f = [2 * (a * p[0] + b * p[1]) - c2 for p in T]
                if 0 in f: continue
                cut = 0
                for x, y in ((0, 1), (0, 2), (1, 2)):          # solve for t, test 0<t<1
                    if f[x] != f[y] and 0 < F(f[x], f[x] - f[y]) < 1: cut += 1
                if cut not in (0, 2): return False
                n += cut == 2
    return n > 0
@check
def j4():
    "III 4: for all primitive e, w with entries <=6: among directions on w's side of e, only w has w's angle number"
    D = [d for d in I.product(range(-6, 7), repeat=2) if gcd(*d) == 1]
    for e in [d for d in D if max(map(abs, d)) <= 3]:
        seen = set()
        for w in D:
            s = cr(e, w)
            if s == 0: continue
            k = (sgn(s), ang((0, 0), e, w))
            if k in seen: return False
            seen.add(k)
    return True
@check
def j5():
    "III 4, existence, one angle: 45 degrees laid off by the formula xe+yf has the right angle number for every grid direction e, entries <=5"
    # direction of e turned by the angle of (1,0),(1,1): (e - f), (e + f) with f normal to e, for all small e
    for e in I.product(range(-5, 6), repeat=2):
        if e == (0, 0): continue
        f = (-e[1], e[0])
        if ang((0, 0), e, add(e, f)) != ang((0, 0), (1, 0), (1, 1)): return False
    return True
@check
def j6():
    "I 1-2 in space (K01 covers the plane only): in the 3x3x3 grid any two points of a line give the same line"
    P = list(I.product(range(3), repeat=3)); L = {}
    for a, b in I.combinations(P, 2):
        d = prim(sub(b, a)); L.setdefault((d, cross(a, d)), set()).update((a, b))
    return all(sum(1 for l in L.values() if a in l and b in l) == 1 for a, b in I.combinations(P, 2))
@check
def j7():
    "I 7: two planes through 0 with different primitive normals (entries <=2) have a further common point; same plane iff same normal"
    N = {prim(n) for n in I.product(range(-2, 3), repeat=3) if any(n)}
    return all(any(cross(a, b)) and dot(a, cross(a, b)) == 0 == dot(b, cross(a, b)) for a, b in I.combinations(N, 2))
@check
def j8():
    "IV in space (K12 has two coordinates only): lines u, w in the plane with normal u x w: the triple product decides meeting"
    V = [v for v in I.product((-1, 0, 1, 2), repeat=3) if any(v)][::3]
    for u, w in I.combinations(V, 2):
        n = cross(u, w)
        if not any(n): continue
        for s, t in I.product((-2, 1, 3), repeat=2):
            r = add(mul(s, u), mul(t, w))                    # difference of two points of the plane
            s0 = F(dot(cross(r, w), n), dot(n, n)); t0 = F(dot(cross(r, u), n), dot(n, n))
            if add(mul(s0, u), mul(-t0, w)) != r: return False
    return True
@check
def j9():
    "V 2 (a), order lemma: on the integers 0..12, if a<b and a'<=b' laid off one after the other then a+a'<b+b'; k small steps never pass k large ones"
    return all(a + c < b + d for a, b, c, d in I.product(range(1, 13), repeat=4) if a < b and c <= d) and \
        all(k * a < k * b for a in range(1, 13) for b in range(a + 1, 13) for k in range(1, 40))
@check
def j10():
    "V 2 (a) uses V 1 just where it says: in pairs ordered lexicographically P=(0,1) after r=(0,0): n copies stay below (1,0) and P is before (1/n,0), n<=500"
    return all((0, n) < (1, 0) and (0, 1) < (F(1, n), 0) for n in range(1, 501))
@check
def j11():
    "V 2, pairs: R^2 -> R^3 keeps betweenness and congruence and adds a point, so the extension must be read as plane geometry; there Pasch fails for the line D,(0,0,1)"
    A, B, C, Dm, P = (0, 0, 0), (2, 0, 0), (0, 2, 0), (1, 0, 0), (0, 0, 1)
    d = sub(P, Dm)                                           # points Dm+t d with third coordinate 0: only t=0
    only_D = d[2] != 0 and Dm[2] == 0
    on = lambda X, Y, Z: not indep(sub(Y, X), sub(Z, X))
    return only_D and not on(A, C, Dm) and not on(B, C, Dm) and on(A, B, Dm)
@check
def j12():
    "V 2 (d): 'suitable' planes exist: a plane through Q (normal entries <=3) meets the three coordinate planes through Q in at least two lines (or is one of them)"
    E = [(1, 0, 0), (0, 1, 0), (0, 0, 1)]
    for n in I.product(range(-3, 4), repeat=3):
        if not any(n): continue
        l = [cross(n, e) for e in E]
        if len({prim(x) for x in l if any(x)}) < 2: return False
    return True
@check
def j13():
    "closing K14: in series in an infinitely small z, 1+z^2 has a root (to order 12), so distances exist in a plane with infinitely small segments"
    N = 13; a = [F(0)] * N; a[0] = F(1); s = [F(0)] * N; s[0], s[2] = F(1), F(1)
    for k in range(1, N): a[k] = (s[k] - sum(a[i] * a[k - i] for i in range(1, k))) / 2
    return all(sum(a[i] * a[k - i] for i in range(k + 1)) == s[k] for k in range(N)) and a[2] == F(1, 2)
@check
def j14():
    "III 1 needs roots: 2 is no square of a fraction with denominator <= 2000"
    return all(isqrt(2 * q * q) ** 2 != 2 * q * q for q in range(1, 2001))

if __name__ == "__main__":
    ok = 0
    for i, f in enumerate(J, 1):
        try: r = bool(f())
        except Exception as x: r = False; f.__doc__ += f" [{x!r}]"
        ok += r
        print(f"J{i:02d} {'PASS' if r else 'FAIL'} {f.__doc__}")
    print(f"{ok} of {len(J)} pass")
