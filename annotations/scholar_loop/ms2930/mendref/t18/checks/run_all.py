"""Own checks of the referee; nothing of the first reader's code is used."""
from itertools import product, combinations
from fractions import Fraction as Q
NO = [0]
def out(ok, txt):
    NO[0] += 1; print(f"J{NO[0]:02d} {'PASS' if ok else 'FAIL'} {txt}")
def lt(x, y): return y[1] * x[0] < y[0] * x[1]        # (m,n)<(p,q): q.m < p.n
def eq(x, y): return y[1] * x[0] == y[0] * x[1]
def imp(a, b): return (not a) or b

# --- numbers as sets 0, (0), ((0)), ...; functions as sets of pairs
num = [frozenset()]
for _ in range(40): num.append(frozenset([num[-1]]))
val = {x: i for i, x in enumerate(num)}
def Zs(x):                                             # least set with x and all elements of its members
    M, todo = set(), [x]
    while todo:
        y = todo.pop()
        if y not in M: M.add(y); todo += list(y)
    return M
def rec(start, step, n):                               # the function on Z(n) as a set of pairs, built along y -> (y)
    g = {(num[0], start)}; y = num[0]
    while y != n:
        v = next(b for a, b in g if a == y); y2 = frozenset([y]); g.add((y2, step(v))); y = y2
    return g
def at(g, x):
    r = [b for a, b in g if a == x]; assert len(r) == 1; return r[0]
def plus(a, n): return at(rec(a, lambda y: frozenset([y]), n), n)
def times(b, n): return at(rec(num[0], lambda y: plus(y, b), n), n)
S = lambda x: frozenset([x])
R = range(6)
ok = all(plus(num[a], num[0]) == num[a] and times(num[a], num[0]) == num[0] for a in R)
ok &= all(plus(num[a], S(num[n])) == S(plus(num[a], num[n])) for a in R for n in R)
ok &= all(times(num[a], S(num[n])) == plus(times(num[a], num[n]), num[a]) for a in R for n in R)
ok &= all(val[plus(num[a], num[n])] == a + n and val[times(num[a], num[n])] == a * n for a in R for n in R)
out(ok, "step 1.2: sum and product built as sets of pairs over 0,(0),((0)),.. fulfil the four recursion equations (<6)")
ok = Zs(num[0]) == {num[0]} and all(Zs(num[b + 1]) == Zs(num[b]) | {num[b + 1]} and num[b + 1] not in Zs(num[b]) for b in range(30))
out(ok, "step 1.3: Z(0)={0}, Z(Sb)=Z(b)+{Sb}, b<30, Z computed as a closure")

# --- fractions
G = [(m, n) for m in range(1, 7) for n in range(1, 7)]
out(all(lt(x, y) == (Q(*x) < Q(*y)) and eq(x, y) == (Q(*x) == Q(*y)) for x in G for y in G), "r17, r18 agree with the order of the rational numbers (members 1..6)")
ok = all(eq(x, x) for x in G) and all(imp(eq(x, y), eq(y, x)) for x in G for y in G)
ok &= all(lt(x, y) + eq(x, y) + lt(y, x) == 1 for x in G for y in G)
out(ok, "F1, F2, F7, all pairs, members 1..6")
bad = [0] * 4
for x, y, z in product(G, repeat=3):
    a, b, c, d = lt(x, y), eq(x, y), lt(y, z), eq(y, z)
    if a or b:
        if b and d and not eq(x, z): bad[0] += 1
        if a and c and not lt(x, z): bad[1] += 1
        if b and c and not lt(x, z): bad[2] += 1
        if a and d and not lt(x, z): bad[3] += 1
out(bad == [0] * 4, "F3 to F6, all 46656 triples, members 1..6")
def chain(m, n, p, q, r, s):                           # the chain written in answer.md for F3, link by link
    A, B, C, D = q * (s * m), s * (p * n), n * (r * q), q * (r * n)
    return imp(q * m == p * n, A == B) and imp(s * p == r * q, B == C) and C == D
out(all(chain(*t) for t in product(range(5), repeat=6)), "F3: each link of the chain from its own premise (0..4)")
med = lambda x, y: (x[0] + y[0], x[1] + y[1])
out(all(imp(lt(x, y), lt(x, med(x, y)) and lt(med(x, y), y)) for x in G for y in G), "F8")
ok = all(lt(x, (2 * x[0], x[1])) and lt((x[0], 2 * x[1]), x) and lt(x, (x[0] + 1, 1)) for x in product(range(1, 40), repeat=2))
ok &= all(lt((m, 1), (p, 1)) == (m < p) and eq((m, 1), (p, 1)) == (m == p) for m in range(30) for p in range(30))
out(ok, "F9 to F12")
su = lambda x, y: (y[1] * x[0] + y[0] * x[1], x[1] * y[1])
pr = lambda x, y: (x[0] * y[0], x[1] * y[1])
H = [(m, n) for m in range(1, 5) for n in range(1, 5)]
ok = all(imp(R_(x, z), R_(o(x, y), o(z, y)) and R_(o(y, x), o(y, z))) for R_ in (lt, eq) for o in (su, pr) for x, y, z in product(H, repeat=3))
ok &= all(o(x, y) == o(y, x) for o in (su, pr) for x in G for y in G)
out(ok, "F13 to F16 in either argument; sum and product are commutative as pairs, which gives the second argument")
N = [(m, n) for m in range(7) for n in range(7)]
ok = eq((1, 1), (0, 0)) and eq((0, 0), (2, 1)) and not eq((1, 1), (2, 1))
ok &= not any(lt(y, (0, n)) for n in range(1, 7) for y in N) and not any(lt((m, 0), y) for m in range(1, 7) for y in N)
out(ok, "F17: (0,0) breaks F3; nothing below (0,n), nothing above (m,0), the pairs with a 0 among the comparands included")

# --- cuts: X is a set of cells  (0,1) {1} (1,2) {2} ... (K,oo); a cell is a set of rational numbers
def cells(k):
    n = 2 * k + 1; full = (1 << n) - 1
    def pr4(X):
        mem = [i for i in range(n) if X >> i & 1]
        return (X != 0, X != full, all(X >> j & 1 for i in mem for j in range(i)), all(i % 2 == 0 or X >> (i + 1) for i in mem))
    return n, full, pr4
n, full, pr4 = cells(4)
allX = {X: pr4(X) for X in range(full + 1)}
cuts = [X for X, t in allX.items() if all(t)]
sub = lambda X, Y: X & ~Y == 0
out(len(cuts) == 4 and all(sub(X, Y) or sub(Y, X) for X in cuts for Y in cuts), "C2 on a model of 9 cells, all 512 sets searched for cuts")
below = {}                                             # the cut below each of several fractions, computed from lt
def rep(i): return (i // 2 + 1, 1) if i % 2 else (i + 1, 2)   # one fraction in each cell
ok = all((i % 2 == 1) == (Q(*rep(i)).denominator == 1) for i in range(n))
for i in range(1, n, 2):
    below[i] = sum(1 << j for j in range(n) if lt(rep(j), rep(i))); ok &= all(pr4(below[i]))
ok &= all((lt(rep(i), rep(j)) or eq(rep(i), rep(j))) == sub(below[i], below[j]) for i in below for j in below)
out(ok, "C3, C4: the cuts below 1, 2, 3, 4 in that model")
ok = True; cnt = 0
for k in range(1, len(cuts) + 1):
    for fam in combinations(cuts, k):
        W = 0
        for X in fam: W |= X
        cnt += 1; ok &= all(pr4(W)) and all(sub(W, E) for E in allX if all(sub(X, E) for X in fam))
out(ok, f"C5: {cnt} non-empty families, union a cut and least among all sets")
miss = {tuple(i for i in range(4) if not t[i]) for t in allX.values()}
out(all((i,) in miss for i in range(4)), "C6: for each of the four a set that lacks it alone")

# --- what C1, C2, C3 lean on: arbitrary sets of pairs, tested on the exact premises
P6 = [(1, 2), (2, 4), (3, 6), (1, 1), (2, 2), (2, 1)]
I = range(6)
LT = [[lt(a, b) for b in P6] for a in P6]; EQ = [[eq(a, b) for b in P6] for a in P6]
def down(X): return all(not LT[i][j] or X >> i & 1 for j in I if X >> j & 1 for i in I)
def equi(X): return all(not EQ[i][j] or X >> i & 1 for j in I if X >> j & 1 for i in I)
D_ = [X for X in range(64) if down(X)]
good = all(sub(X, Y) or sub(Y, X) for X in D_ for Y in D_ if equi(Y))
need = any(not sub(X, Y) and not sub(Y, X) for X in D_ for Y in D_)
out(good and need, "C2: (3) for both and C1 for D alone suffice; without C1 two such sets need not be comparable")
one = [X for X in D_ if all(not X >> j & 1 or any(X >> i & 1 and LT[j][i] for i in I) or all(X >> i & 1 for i in I if EQ[i][j]) for j in I)]
out(all(equi(X) for X in one) and any(not equi(X) for X in D_), "C1: a greater member gives the equivalents by (3); (3) alone does not")
# Landau's form of the middle property: every member is smaller than every fraction that is not a member
land = [X for X in range(64) if all(LT[i][j] for i in I if X >> i & 1 for j in I if not X >> j & 1)]
out(set(land) == {X for X in range(64) if down(X) and equi(X)}, "the form 'each member below each non-member' amounts to (3) with C1")
print(f"-- {NO[0]} checks")
