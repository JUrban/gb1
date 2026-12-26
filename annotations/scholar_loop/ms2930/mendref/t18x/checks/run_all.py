"""Own checks of the referee; uses nothing of the first reader's code."""
import itertools, random
from fractions import Fraction as Fr
n_ = [0]
def out(ok, t):
    n_[0] += 1; print(f"J{n_[0]:02d} {'PASS' if ok else 'FAIL'} {t}")
def L(x, y): return y[1] * x[0] < y[0] * x[1]
def E(x, y): return y[1] * x[0] == y[0] * x[1]
rng = random.Random(7)

# numbers as sets 0,(0),((0)),...
def S(x): return frozenset([x])
W = [frozenset()]
for _ in range(12): W.append(S(W[-1]))
def Z(x):                       # least set containing x and closed under elements
    got, todo = set(), [x]
    while todo:
        y = todo.pop()
        if y not in got: got.add(y); todo += list(y)
    return got
def recur(start, step, n):      # value at n of the function given by the recursion, on the sets themselves
    v = start; k = W[0]
    while k != n: v, k = step(v), S(k)
    return v
add = lambda a, n: recur(a, S, n)
mul = lambda b, n: recur(W[0], lambda y: add(y, b), n)
idx = {w: i for i, w in enumerate(W)}
ok = all(Z(W[i + 1]) == Z(W[i]) | {W[i + 1]} and W[i + 1] not in Z(W[i]) for i in range(12)) and Z(W[0]) == {W[0]}
ok &= all(idx[add(W[i], W[j])] == i + j for i in range(6) for j in range(6))
ok &= all(idx[mul(W[i], W[j])] == i * j for i in range(4) for j in range(4))
ok &= all((W[i] in Z(W[j])) == (i <= j) for i in range(13) for j in range(13))
out(ok, "Z, sum, product and <= computed on the sets 0,(0),((0)),... themselves")

box = [(m, n) for m in range(1, 7) for n in range(1, 7)]
ok = True
for x, y, z in itertools.product(box, repeat=3):
    if E(x, y) and E(y, z): ok &= E(x, z)
    if L(x, y) and L(y, z): ok &= L(x, z)
    if E(x, y) and L(y, z): ok &= L(x, z)
    if L(x, y) and E(y, z): ok &= L(x, z)
out(ok, "F3-F6 for all triples of fractions with members 1..6")
ok = all(E(x, x) and E(x, y) == E(y, x) and L(x, y) + E(x, y) + L(y, x) == 1 for x in box for y in box)
out(ok, "F1, F2, F7 for members 1..6")
med = lambda x, y: (x[0] + y[0], x[1] + y[1])
ok = all(L(x, med(x, y)) and L(med(x, y), y) for x in box for y in box if L(x, y))
ok &= all(L(x, (2 * x[0], x[1])) and L((x[0], 2 * x[1]), x) and L(x, (x[0] + 1, 1)) for x in box)
ok &= all(L((m, 1), (p, 1)) == (m < p) and E((m, 1), (p, 1)) == (m == p) for m in range(20) for p in range(20))
out(ok, "F8-F12 for members 1..6")
sm = lambda x, y: (y[1] * x[0] + y[0] * x[1], x[1] * y[1])
pr = lambda x, y: (x[0] * y[0], x[1] * y[1])
b4 = [x for x in box if max(x) < 6]
ok = all((not R(x, z)) or (R(sm(x, y), sm(z, y)) and R(pr(x, y), pr(z, y))) for R in (E, L) for x in b4 for y in b4 for z in b4)
out(ok, "F13-F16 for members 1..5")
ok = True
for _ in range(20000):
    B = 10 ** 9; x, y, w = [(rng.randint(1, B), rng.randint(1, B)) for _ in range(3)]
    x, y, w = sorted((x, y, w), key=lambda t: Fr(*t))
    k = rng.randint(1, B); x2 = (k * x[0], k * x[1])
    ok &= L(x, y) and L(y, w) and L(x, w) and E(x, x2) and L(x2, y) and L(x, med(x, y)) and L(med(x, y), y) and L(sm(x, w), sm(y, w)) and L(pr(x2, w), pr(y, w))
out(ok, "the same laws on 20000 random triples with members up to 10^9")
al = [(m, n) for m in range(5) for n in range(5)]
def trans(D): return all(E(x, z) for x in D for y in D if E(x, y) for z in D if E(y, z))
out(not trans(al) and trans([x for x in al if x != (0, 0)]),
    "F17: ~ not transitive with (0,0) admitted; transitive (members 0..4) as soon as only (0,0) is excluded")

# C1 / C2
big = [(m, n) for m in range(1, 13) for n in range(1, 13)]
o = (1, 1)
Dset = lambda x: L(x, o) or x == (1, 1)
Cset = lambda x: L(x, o) or x == (2, 2)
def p3(X): return all(X(x) for y in big if X(y) for x in big if L(x, y))
c, d = (2, 2), (1, 1)
ok = p3(Cset) and p3(Dset) and Cset(c) and not Dset(c) and Dset(d) and E(c, d) and not L(d, c) and not Cset(d)
out(ok, "C2 without C1: C={<1}+(2,2), D={<1}+(1,1) have (1),(2),(3) (box 12), F7 holds, neither contains the other")
def entails(prem, concl, k):
    return all(concl(*v) for v in itertools.product((0, 1), repeat=k) if all(f(*v) for f in prem))
# atoms: xC xD yC yD  x<y x~y y<x
base = [lambda a, b, c, d, l, e, g: a and not b and d, lambda a, b, c, d, l, e, g: l + e + g == 1]
three = [lambda a, b, c, d, l, e, g: not (g and a) or c, lambda a, b, c, d, l, e, g: not (l and d) or b]
c1D = [lambda a, b, c, d, l, e, g: not (e and d) or b]
yC = lambda a, b, c, d, l, e, g: c
ok = entails(base + three + c1D, yC, 7) and not entails(base + three, yC, 7) and not entails(base + c1D, yC, 7) and not entails(base, yC, 7)
out(ok, "C2: x in C, not in D, y in D gives y in C from F7, (3) for C and D and C1 for D; not without (3), not without C1")

below = lambda u: (lambda x: L(x, u))
b8 = [(m, n) for m in range(1, 8) for n in range(1, 8)]
ok = all((L(x, y) or E(x, y)) == all(L(z, y) for z in b8 if L(z, x)) for x in b8 for y in b8)
out(ok, "C4 for members 1..7 (the inclusion tried inside that box)")
# C3 and cuts without a rational bound: {x : x*x < k}
ok = True
for u in b8:
    X = below(u); ok &= X((u[0], 2 * u[1])) and not X(u)
    for x in b8:
        if X(x): w = med(x, u); ok &= X(w) and L(x, w)
def sq(k): return lambda x: x[0] ** 2 < k * x[1] ** 2
for k in (2, 3, 5):
    X = sq(k); ok &= X((1, 1)) and not X((k, 1)) and p3(X)
    for x in big:
        if X(x): w = (k * x[1] + k * x[0], x[0] + k * x[1]); ok &= X(w) and L(x, w)
        # w = k(m+n)/(m+kn) lies between m/n and the root of k
out(ok, "C3 on members 1..7; the cuts below the roots of 2, 3, 5 have the four properties (members 1..12, explicit larger member)")

# C5: all relations on 4 points, sampled, every bounded family of two cuts and the family of all parts of a cut
pts = range(4); prs = [(i, j) for i in pts for j in pts]; bad = seen = 0
for _ in range(9000):
    bits = rng.getrandbits(16)
    up = [0] * 4; dn = [0] * 4
    for k, (i, j) in enumerate(prs):
        if bits >> k & 1: up[i] |= 1 << j; dn[j] |= 1 << i
    def cut(c): return 0 < c < 15 and all(not (c >> i & 1) or (dn[i] & ~c == 0 and up[i] & c) for i in pts)
    cuts = [c for c in range(16) if cut(c)]
    for D in cuts:
        inside = [c for c in cuts if c & ~D == 0]
        for k in range(1, len(inside) + 1):
            for fam in itertools.combinations(inside, k):
                u = 0
                for c in fam: u |= c
                seen += 1; bad += not cut(u) or any(u & ~e for e in cuts if all(c & ~e == 0 for c in fam))
out(bad == 0 and seen > 1000, f"C5 on 9000 sampled relations on 4 points: {bad} failures in {seen} bounded families")
# C6
def props(X, wit_in, wit_out, upw, bad3=None, top=None):
    q1 = wit_in is not None and X(wit_in)
    q2 = wit_out is not None and not X(wit_out)
    q3 = p3(X) if bad3 is None else not (X(bad3[1]) and L(*bad3) and not X(bad3[0]))
    q4 = all(X(upw(x)) and L(x, upw(x)) for x in big if X(x)) if top is None else not (X(top) and not any(X(x) and L(top, x) for x in big))
    return [bool(q) for q in (q1, q2, q3, q4)]
tw = (2, 1)
r = [props(lambda x: False, None, o, None), props(lambda x: True, o, None, lambda x: (2 * x[0], x[1])),
     props(lambda x: L(o, x) and L(x, tw), (3, 2), o, lambda x: med(x, tw), bad3=(o, (3, 2))),
     props(lambda x: not L(o, x), o, tw, None, top=o)]
out(r == [[i != j for j in range(4)] for i in range(4)], "C6: each of the four sets lacks exactly its one property (members 1..12, explicit witnesses)")
print(f"-- {n_[0]} checks")
