"""Referee's own checks (finite instances only). Uses no code of the first reader."""
import itertools, sys
from fractions import Fraction as F

RES = []


def out(name, ok, text):
    print(name, "PASS" if ok else "FAIL", text)
    RES.append(bool(ok))


subsets = lambda D: [frozenset(c) for r in range(len(D) + 1) for c in itertools.combinations(D, r)]
els = lambda y: {i for i in range(y.bit_length()) if y >> i & 1}

# J01: difference cut X={u-v: u in N, v not in M}, cuts at rationals, on a grid: both inclusions of M+X=N
G = [F(i, 24) for i in range(1, 97)]
ok = True
for m, n in itertools.combinations([F(1, 3), F(1), F(3, 2), F(5, 2), F(3)], 2):
    X = {u - v for u in G if u < n for v in G if v >= m and u > v}
    sums = {x + z for x in G if x < m for z in X}
    ok &= all(s < n for s in sums)                      # M+X inside N
    ok &= all(w in sums for w in G if F(1, 6) <= w < n - F(1, 6))  # N inside M+X, away from both edges of the grid
    ok &= all(z < n - m for z in X)
out("J01", ok, "M+X=N with X of differences: both inclusions on a grid of fractions (rational cuts)")

# J02: X={x: x<1/y, y not in M}: both inclusions of M.X=E on samples
ok = True
for m in [F(1, 2), F(1), F(7, 3)]:
    for e in [F(1, 9), F(1, 2), F(19, 20)]:
        x = m * (1 + e) / 2                      # in M, with x/e1 = x*2/(1+e) = m not in M
        t = e / x
        ok &= x < m and t < 1 / m                # e = x.t, t in X
    ok &= all((m * F(i, 100)) * ((1 / m) * F(j, 100)) < 1 for i in range(1, 100) for j in range(1, 100))
out("J02", ok, "M.X=E: both inclusions on sample rational cuts")


# J03/J04: the digit model of S12
def repsets(M, bound=256):
    return [c for c in range(bound) if all(len(els(c) & els(y)) == 1 for y in els(M))]


M = 1  # the set whose one element is the null set: its members are pairwise disjoint
out("J03", els(M) == {0} and repsets(M) == [],
    "S12 as written is false: {null set} has disjoint members and no set of representatives in the digit model")
ok = all(repsets(M) for M in range(256)
         if 0 not in els(M) and all(a & b == 0 for a, b in itertools.combinations(els(M), 2)))
out("J04", ok, "with the clause 'no member is the null set' choice holds in the digit model (M below 256)")

# J05: translation B(eps(u)) -> (Ec)(K(c,u) & B) placed at the TOP, when u is bound inside B
D = range(3)
K = lambda c, u: c == u                                     # Sol in c for every u
truth = all(a == next(c for c in D if K(c, a)) for a in D)  # (a)(a = eps_b(b=a)): holds
top = [any(K(c, a) and all(x == c for x in D) for c in D) for a in D]   # (Ec)(K(c,a) & (x)(x=c)), a free
out("J05", truth and not any(top),
    "replacing eps(u) at the top of a formula that binds u turns the provable (a)(a=eps_b(b=a)) false")

# J06: the repair: replace inside the binder; all total-and-unique K and all P on up to 3 things
ok = True
for n in (1, 2, 3):
    D = range(n)
    pairs = list(itertools.product(D, D))
    for f in itertools.product(D, repeat=n):              # every K with Sol is the graph of some f
        K = {(f[u], u) for u in D}
        for P in subsets(pairs):
            local_all = all(any((c, u) in K and (c, u) in P for c in D) for u in D)
            ok &= local_all == all((f[u], u) in P for u in D)
            # quantifier axiom (x)P(x,u) -> P(eps(u),u) stays true after the local replacement
            ok &= all((not all((x, u) in P for x in D)) or any((c, u) in K and (c, u) in P for c in D) for u in D)
out("J06", ok, "replacement inside the binder agrees with the choice function and keeps the quantifier axiom (up to 3)")

# J07: the five-line figure against page 92, verified line by line, then reduced with the end-piece list {0}
Imp = lambda a, b: ("imp", a, b)
eq = lambda s, t: ("eq", s, t)
l1 = Imp(("all", "x", eq("x", 0)), eq(("S", "a"), 0))
l2 = Imp(("all", "x", eq("x", 0)), ("all", "y", eq(("S", "y"), 0)))
l3 = Imp(("all", "y", eq(("S", "y"), 0)), eq(("S", 0), 0))
t = eq(0, 0)
l4 = Imp(t, Imp(l2, Imp(l3, t)))


def sub(f, v, s):
    if f == v: return s
    if isinstance(f, tuple):
        if f[0] == "all" and f[1] == v: return f
        return tuple(sub(g, v, s) for g in f)
    return f


ax1 = l1[1][0] == "all" and l1[2] == sub(l1[1][2], "x", ("S", "a"))
rule = l2[1] == l1[1] and l2[2] == ("all", "y", sub(l1[2], "a", "y"))
ax3 = l3[2] == sub(l3[1][2], "y", 0)
mp = l4[1] == t and l4[2][1] == l2 and l4[2][2][1] == l3 and l4[2][2][2] == t


def val(f, L):
    if f[0] == "imp": return (not val(f[1], L)) or val(f[2], L)
    if f[0] == "all": return all(val(sub(f[2], f[1], z), L) for z in L)
    num = lambda s: s if isinstance(s, int) else num(s[1]) + 1
    return num(f[1]) == num(f[2])


bad = [val(sub(l1, "a", z), [0]) for z in [0]]
out("J07", ax1 and rule and ax3 and mp and bad == [False] and all(val(sub(l1, "a", z), [0, 1]) for z in [0, 1]),
    "the figure is a proof; with list {0} line 1 reduces to a false formula; list {0,1} repairs this one example")

# J08: a'=a' -> (Ey)(y=a'), rule of all: every finite list fails at a := its greatest term
ok = all(not any(y == max(L) + 1 for y in L) for L in subsets(range(10)) if L)
out("J08", ok, "no finite list serves (x)(Ey)(y=x'): all non-empty lists from below 10")


# J09: page 116 laws with d given by d(a,0)=a, d(a,b')=pred d(a,b)
def d(a, b):
    for _ in range(b): a = max(a - 1, 0)
    return a


R = range(12)
ok = all(d(0, c) == 0 for c in R)
for a in R:
    for b in R:
        lt, gt = d(b, a) != 0, d(a, b) != 0
        ok &= (not d(a, b)) or a == b + d(a, b)
        ok &= d(a + 1, b + 1) == d(a, b) and lt + gt + (a == b) == 1
        ok &= (not d(a + 1, b)) or d(a + 1, b) == d(a, b) + 1 or d(a, b) == 0
        for c in R:
            ok &= d(a + c, b + c) == d(a, b) and d(d(a, b), c) == d(a, b + c)
out("J09", ok, "laws of the difference and trichotomy as listed on page 116, numbers below 12")

# J10: kappa: least number with A else 0 has the lecture's choice properties, incl. the two of page 98
ok = True
D = range(8)
for A in subsets(list(D)):
    Ka = [a for a in D if (not A or (a in A and not any(c in A for c in range(a)))) and (A or a == 0)]
    ok &= len(Ka) == 1
    k = Ka[0]
    ok &= all(k in A and k <= b for b in A) and (k == 0 or k in A)
out("J10", ok, "K_A has one solution; A b -> A k, k <= b; k unequal 0 -> A k (all sets below 8)")

sys.exit(0 if all(RES) else 1)
