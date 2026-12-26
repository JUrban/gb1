"""Referee's own checks for R249; nothing is imported from proof/."""
import itertools, random
from fractions import Fraction as Q
from math import isqrt
n_ = [0]
def out(ok, txt):
    n_[0] += 1; print(f"J{n_[0]:02d} {'PASS' if ok else 'FAIL'} {txt}")
# ---- numbers as sets 0,(0),((0)),...
E0 = frozenset()
def suc(x): return frozenset([x])
num = [E0]
for _ in range(60): num.append(suc(num[-1]))
idx = {x: i for i, x in enumerate(num)}
def closed(M): return all(e in M for y in M for e in y)
W = num[:9]
CL = [frozenset(M) for k in range(10) for M in itertools.combinations(W, k) if closed(M)]
def Z(x): return frozenset.intersection(*[M for M in CL if x in M])
ZZ = [Z(x) for x in W]
out(ZZ[0] == {E0} and all(ZZ[i+1] == ZZ[i] | {W[i+1]} and W[i+1] not in ZZ[i] for i in range(8)),
    "Z(0)={0}, Z(Sb)=Z(b)+{Sb}, Sb not in Z(b), on the sets, b<=7, all closed subsets of 9 numbers")
# recursion as functions made of pairs (page 106 r07-r12), sum and product read off as second members
def rec(a, step, k):
    f = {E0: a}; y = E0
    for _ in range(k): f[suc(y)] = step(f[y]); y = suc(y)
    return f
SUM = {a: rec(num[a], suc, 25) for a in range(26)}
def plus(x, y): return SUM[idx[x]][y] if idx[x] < 26 and idx[y] < 26 else num[idx[x] + idx[y]]
ok = all(idx[SUM[a][num[k]]] == a + k for a in range(26) for k in range(26))
for b in range(6):
    f = rec(E0, lambda y: SUM[idx[y]][num[b]], 5); ok &= all(idx[f[num[k]]] == b * k for k in range(6))
out(ok, "sum (<=25) and product (<=5) by the recursion theorem on the sets themselves")
le = lambda i, j: W[i] in ZZ[j]
lt = lambda i, j: le(i, j) and W[i] != W[j]
out(all(lt(i, j) == (i < j) and le(i, j) == (i <= j) for i in range(9) for j in range(9)), "order of r12, r13 on the sets is the usual one, <=8")
# ---- fractions with the relations of r17, r18
L = lambda x, y: y[1] * x[0] < y[0] * x[1]
E = lambda x, y: y[1] * x[0] == y[0] * x[1]
G = [(m, n) for m in range(1, 8) for n in range(1, 8)]
out(all(E(x, x) for x in G) and all(L(x, y) + E(x, y) + L(y, x) == 1 and E(x, y) == E(y, x) for x in G for y in G), "F1, F2, F7 for members <=7")
bad = 0
for x in G:
    for y in G:
        a, b = L(x, y), E(x, y)
        if not (a or b): continue
        for z in G:
            c, d = L(y, z), E(y, z)
            if b and d and not E(x, z): bad += 1
            if ((a and c) or (b and c) or (a and d)) and not L(x, z): bad += 1
out(bad == 0, "F3 to F6 for all triples of fractions with members <=7")
med = lambda x, y: (x[0] + y[0], x[1] + y[1])
out(all(L(x, med(x, y)) and L(med(x, y), y) for x in G for y in G if L(x, y))
    and all(L((m, n), (2*m, n)) and L((m, 2*n), (m, n)) and L((m, n), (m+1, 1)) for m, n in G)
    and all(L((m, 1), (p, 1)) == (m < p) and E((m, 1), (p, 1)) == (m == p) for m in range(1, 30) for p in range(1, 30)), "F8 to F12")
add = lambda x, y: (y[1]*x[0] + y[0]*x[1], x[1]*y[1])
mul = lambda x, y: (x[0]*y[0], x[1]*y[1])
H = [(m, n) for m in range(1, 6) for n in range(1, 6)]
out(all(R(op(x, y), op(z, y)) == R(x, z) for R in (L, E) for op in (add, mul) for x in H for y in H for z in H)
    and all(Q(*add(x, y)) == Q(*x) + Q(*y) for x in H for y in H), "F13 to F16 (in both directions), members <=5")
random.seed(1); B = lambda: random.randint(1, 10**12)
ok = True
for _ in range(20000):
    x, y, z = (B(), B()), (B(), B()), (B(), B())
    k, l = random.randint(1, 10**6), random.randint(1, 10**6); g = (x[0]*k, x[1]*k)
    ok &= E(x, g) and L(x, y) == L(g, y) and L(x, y) + E(x, y) + L(y, x) == 1 and (not (L(x, y) and L(y, z)) or L(x, z))
out(ok, "20000 random triples of large fractions: transitivity, trichotomy, equivalents")
G0 = [(m, n) for m in range(3) for n in range(3)]
out(E((1, 1), (0, 0)) and E((0, 0), (2, 1)) and not E((1, 1), (2, 1)), "F17: with 0 admitted ~ is not transitive, at the triple named")
# ---- the lemma C2 and what it needs, on all sets of fractions with members <=3
P3 = [(m, n) for m in range(1, 4) for n in range(1, 4)]
subs = [frozenset(s) for k in range(10) for s in itertools.combinations(P3, k)]
down = [s for s in subs if all(x in s for y in s for x in P3 if L(x, y))]
sat = [s for s in down if all(x in s for y in s for x in P3 if E(x, y))]
out(all(s <= t or t <= s for s in sat for t in sat) and any(not (s <= t or t <= s) for s in down for t in down),
    f"C2: {len(sat)} downward closed sets with equivalents are a chain; the {len(down)} with (3) alone are not, so C1 and thus (4) is needed")
# ---- cuts given by a decidable membership; (4) by an explicit greater member
def grid(k): return [(m, n) for m in range(1, k) for n in range(1, k)]
GR = grid(13)
def below(u): return lambda x: L(x, u)
def root(d): return lambda x: x[0]**2 < d * x[1]**2
def up_root(d):
    def f(x):           # a member above x: t = floor of 10^k*sqrt(d), k large enough
        N = 10 * x[1]**2 * (d + 1) * 10; return (isqrt(d * N * N - 1), N)
    return f
cuts = [(below(u), (lambda u: lambda x: med(x, u))(u), (u[0], 2*u[1]), u) for u in grid(5)]
cuts += [(root(d), up_root(d), (1, 1), (d, 1)) for d in (2, 3, 5, 6, 7)]
ok = True
for C, w, i, o in cuts:
    T = [x for x in GR if C(x)]
    ok &= C(i) and not C(o) and all(C(x) for y in T for x in GR if L(x, y)) and all(C(w(x)) and L(x, w(x)) for x in T)
out(ok, f"C3: {len(cuts)} sets (below a fraction, and below five roots) have the four properties on members <=12, with a greater member in each case")
S = [frozenset(x for x in GR if C(x)) for C, *_ in cuts]
out(all(s <= t or t <= s for s in S for t in S) and all((y in s) for s in S for x in s for y in GR if E(x, y)), "C1 and C2 for these cuts")
K = grid(6)
def inc(u, r):          # is the cut below u part of the cut below r; decided by a witness: r itself
    return not (L(r, u))
ok = all((L(u, r) or E(u, r)) == inc(u, r) and (not L(r, u) or (L(r, u) and not L(r, r))) for u in K for r in K)
ok &= all(not (L(u, r) or E(u, r)) or all(L(x, r) for x in GR if L(x, u)) for u in K for r in K)
out(ok, "C4: inclusion on the grid when u<=r, and r itself separates the cuts when r<u")
# ---- C5: union of the cuts below k/(k+1), all part of the cut below 1, is the cut below 1, and no smaller cut includes them
inU = lambda x: any(L(x, (k, k + 1)) for k in range(1, 2 * x[1] + 3))
out(all(inU(x) == L(x, (1, 1)) for x in grid(25)), "C5: union of the cuts below k/(k+1) is the cut below 1 (members <=24)")
# ---- C6: which property each of the four sets lacks
D = GR
def props(C, w, viol3, inn, outt):
    a = inn is not None and C(inn); b = outt is not None and not C(outt)
    c = viol3 is None and all(C(x) for y in D if C(y) for x in D if L(x, y))
    d = w is not None and all(C(w(x)) and L(x, w(x)) for x in D if C(x)); return (a, b, c, d)
r = [props(lambda x: False, lambda x: x, None, None, (1, 1)), props(lambda x: True, lambda x: (2*x[0], x[1]), None, (1, 1), None),
     props(lambda x: L((1, 1), x) and L(x, (2, 1)), lambda x: med(x, (2, 1)), (1, 1), (3, 2), (1, 1)),
     props(lambda x: not L((1, 1), x), None, None, (1, 1), (2, 1))]
top = not any(not L((1, 1), y) and L((1, 1), y) for y in D)
out(all([i == j for j in range(4)] == [not v for v in r[i]] for i in range(4)) and top, "C6: each of the four sets lacks exactly the property named (members <=12)")
# ---- the bracket (F4, F8, F10) of C3 taken alone
R = lambda x, y: True
ok = all(R(x, med(x, y)) and R(med(x, y), y) for x in H for y in H) and all(R((m, 2*n), (m, n)) for m, n in H) and not any(not R(x, (1, 1)) for x in H)
out(ok, "C3: a relation that always holds satisfies F4, F8, F10, and then everything is below u: property (2) needs x not< x (F7 with F1)")
out(not any(L(x, x) for x in G), "x not< x, by which C3 (2) is closed: u is not below itself")
print(f"-- {n_[0]} checks")
