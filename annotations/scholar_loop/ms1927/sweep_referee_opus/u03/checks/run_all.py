"""Referee's own checks; uses none of the first reader's code.  One line a check."""
import itertools
from fractions import Fraction as F

def report(k, ok, text): print(f"{k} {'PASS' if ok else 'FAIL'} {text}")

# polynomials over Q in an infinitely large T: tuples of coefficients, order by the leading one
def norm(f):
    f = list(f)
    while f and f[-1] == 0: f.pop()
    return tuple(f)
def pad(f, n): return tuple(f) + (F(0),) * (n - len(f))
def padd(f, g):
    n = max(len(f), len(g)); return norm(x + y for x, y in zip(pad(f, n), pad(g, n)))
def scal(c, f): return norm(F(c) * x for x in f)
def pmul(f, g):
    r = [F(0)] * (len(f) + len(g))
    for i, x in enumerate(f):
        for j, y in enumerate(g): r[i + j] += x * y
    return norm(r)
def pos(f): return bool(f) and f[-1] > 0
P1, T = (F(1),), (F(0), F(1))
MAG = [P1, T, (F(1, 3),), (F(-5), F(2)), (F(1), F(0), F(1, 7))]

# --- J01, J02: a structure in which EVERY number but 1 is a successor (axioms 1-3 of page 5)
# numbers (0,n) n>=1 and (1,k) k any integer
ONE = (0, 1)
def suc(x): return (x[0], x[1] + 1)
def add(x, y): return y if y[0] == 1 else (x[0], x[1] + y[1])
def mul(x, y):
    if x[0] == 1: return x
    return (y[0], x[1] * y[1])
def act(x, a): return scal(x[1], a) if x[0] == 0 else padd(pmul(T, pmul(a, a)), scal(x[1], a))
N = [(0, n) for n in range(1, 7)] + [(1, k) for k in range(-6, 7)]
ax = all(suc(x) != ONE for x in N) and len({suc(x) for x in N}) == len(N)
ax = ax and all(x == ONE or suc((x[0], x[1] - 1)) == x for x in N)
rec = all(add(x, ONE) == suc(x) and add(x, suc(y)) == suc(add(x, y)) and mul(x, ONE) == x
          and mul(x, suc(y)) == add(mul(x, y), x) for x in N for y in N)
rm = all(act(ONE, a) == a and act(suc(x), a) == padd(act(x, a), a) and pos(act(x, a)) for x in N for a in MAG)
report("J01", ax and rec and rm, "structure with number axioms 1)-3), recursion for +, . and multiples, positive values (sample)")
Z, two = (1, 0), (0, 2)
f1 = padd(act(ONE, P1), act(Z, P1)) != act(add(ONE, Z), P1)
f2 = act(Z, padd(P1, P1)) != padd(act(Z, P1), act(Z, P1))
f3 = act(Z, act(two, P1)) != act(mul(Z, two), P1)
report("J02", f1 and f2 and f3, f"in it 1), 2) and p(qa)=(pq)a all fail: {f1} {f2} {f3}; magnitudes there are non-Archimedean")

# --- J03: with Archimedean values a number with predecessors for ever is impossible
def steps_down(v, a):
    k = 0
    while v > 0: v -= a; k += 1
    return k
ok = all(steps_down(v, a) <= v // a + 1 for v in map(F, (1, 7, 50, "99/7")) for a in map(F, (1, "1/3", "5/2")))
report("J03", ok, "values v, v-a, v-2a, ... of predecessors stop being positive after at most v/a+1 steps (illustrates the hand argument)")

# --- J04: which half of 3) is regrouping, if a.b is a written b times (pages 6 and 57)
def times(a, b): return [a] * b                     # keeps the groups
def groups(p, q): return times(["1"] * p, q)        # the figure p.q, with its groups: q groups of p
def multiple_of_multiple(p, q): return times(["1"] * q, p)   # p(q alpha): p groups of q
R = range(1, 7)
a1 = all(multiple_of_multiple(p, q) == groups(q, p) for p in R for q in R)
bad = sum(multiple_of_multiple(p, q) != groups(p, q) for p in R for q in R)
report("J04", a1 and bad == 30, f"p(q alpha) has the grouping of q.p always, that of p.q only for p=q ({bad} of 36 differ)")

# --- J05: law 1) with a two-place sum: fewest single uses of associativity
def comb(n):
    t = "x"
    for _ in range(n - 1): t = (t, "x")
    return t
def rot(t):
    if t == "x": return
    l, r = t
    if l != "x": yield (l[0], (l[1], r))
    if r != "x": yield ((l, r[0]), r[1])
    for u in rot(l): yield (u, r)
    for u in rot(r): yield (l, u)
def dist(s, goal, nxt):
    seen, front, d = {s}, [s], 0
    while goal not in seen:
        new = []
        for w in front:
            for v in nxt(w):
                if v not in seen: seen.add(v); new.append(v)
        front, d = new, d + 1
    return d
tab = {(p, q): dist((comb(p), comb(q)), comb(p + q), rot) for p in range(1, 5) for q in range(1, 6) if p + q <= 8}
report("J05", all(d == q - 1 for (p, q), d in tab.items()),
       f"p a + q a = (p+q)a costs exactly q-1 uses of associativity ({len(tab)} pairs, p+q<=8): it grows as in 2)")

# --- J06: law 2), exchanges of adjacent blocks
def swaps(w):
    n = len(w)
    for i, j, k in itertools.combinations(range(n + 1), 3): yield w[:i] + w[j:k] + w[i:j] + w[k:]
d6 = [dist("ab" * p, "a" * p + "b" * p, swaps) for p in range(1, 6)]
report("J06", d6 == [0, 1, 2, 3, 4], f"exchanges needed for 2), p=1..5: {d6}")

# --- J07: 1) and 2) hold everywhere, recursion for the product holds, 3) fails
# numbers: positive integer polynomials in X; x.a = phi(x)*a with phi additive, X^2 -> T^3, X -> T, 1 -> 1
def phi(x):
    x = pad(x, 3); return norm((x[0], x[1], F(0), x[2]))
nums = [norm(map(F, c)) for c in itertools.product(range(-1, 3), repeat=3)]
nums = [x for x in nums if pos(x)]
small = [x for x in nums if len(x) <= 2]
A = lambda x, a: pmul(phi(x), a)
base = all(A(P1, a) == a and pos(A(x, a)) and A(padd(x, P1), a) == padd(A(x, a), a) for x in nums for a in MAG)
e1 = all(A(padd(x, y), a) == padd(A(x, a), A(y, a)) for x in nums for y in nums for a in MAG)
e2 = all(A(x, padd(a, b)) == padd(A(x, a), A(x, b)) for x in nums for a in MAG for b in MAG)
rp = all(pmul(x, padd(y, P1)) == padd(pmul(x, y), x) for x in small for y in small)
pred = all(x == P1 or pos(padd(x, (F(-1),))) for x in nums)
e3 = A(T, A(T, P1)) == A(pmul(T, T), P1)
report("J07", base and e1 and e2 and rp and pred and not e3,
       "structure with number axioms 1)-3), recursion, laws 1) and 2), in which 3) fails: 1), 2) do not bring 3) with them")

# --- J08: standard multiples in all associative tables on 1, 2, 3 elements
def mult(t, p, a):
    r = a
    for _ in range(p - 1): r = t[r][a]
    return r
com = non = nonfail = 0; good = True
for n in (1, 2, 3):
    E = range(n)
    for c in itertools.product(E, repeat=n * n):
        t = [c[i * n:(i + 1) * n] for i in E]
        if any(t[t[x][y]][z] != t[x][t[y][z]] for x in E for y in E for z in E): continue
        M = {(p, a): mult(t, p, a) for p in range(1, 26) for a in E}
        Q = range(1, 6)
        l1 = all(t[M[p, a]][M[q, a]] == M[p + q, a] for p in Q for q in Q for a in E)
        l3 = all(M[p, M[q, a]] == M[p * q, a] for p in Q for q in Q for a in E)
        l2 = all(M[p, t[a][b]] == t[M[p, a]][M[p, b]] for p in Q for a in E for b in E)
        if all(t[x][y] == t[y][x] for x in E for y in E): com += 1; good &= l1 and l2 and l3
        else: non += 1; nonfail += not l2; good &= l1 and l3
report("J08", good and com > 0, f"ordinary p,q<=5: 1)-3) hold in all {com} commutative associative tables of size <=3; "
       f"of {non} non-commutative ones all keep 1), 3), and {nonfail} break 2)")

# --- J09: R030, sum and product of measures for ratios u+v*sqrt2, through three units
def sgn(u, v):
    if u >= 0 and v >= 0: return int(u > 0 or v > 0)
    if u <= 0 and v <= 0: return -1
    s = u * u - 2 * v * v
    return (1 if s > 0 else -1) * (1 if u > 0 else -1)
def m2(x, y): return (x[0] * y[0] + 2 * x[1] * y[1], x[0] * y[1] + x[1] * y[0])
def s2(x, y): return (x[0] + y[0], x[1] + y[1])
PA = [(p, m) for p in range(1, 13) for m in range(1, 13)]
def meas(b, a): return frozenset((p, m) for p, m in PA if sgn(m * b[0] - p * a[0], m * b[1] - p * a[1]) > 0)
vals = [(F(1), F(0)), (F(3, 5), F(0)), (F(0), F(1)), (F(-1), F(1)), (F(2), F(1, 2))]
units = [(F(1), F(0)), (F(2, 7), F(0)), (F(1), F(1))]
ok = True
for r in vals:
    for s in vals:
        S, Pr = set(), set()
        for a in units:
            b, g = m2(r, a), m2(s, a); eta = m2(s, b)
            ok &= meas(b, a) == meas(r, units[0]) and meas(eta, b) == meas(s, units[0])
            S.add(meas(s2(b, g), a)); Pr.add(meas(eta, a))
        ok &= S == {meas(s2(r, s), units[0])} and Pr == {meas(m2(r, s), units[0])}
report("J09", ok, "R030: b+c and the eta of the definition give one sum and one product for 3 units, 25 pairs of measures, pairs up to 12")
