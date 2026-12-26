"""Referee's checks.  J01-J09 use none of the first reader's code; J10-J12 examine his checker."""
import sys, os, random, itertools as it
from fractions import Fraction as Q
HERE = os.path.dirname(os.path.abspath(__file__)); n_ = [0]; random.seed(18)
def out(ok, s): n_[0] += 1; print(f"J{n_[0]:02d} {'PASS' if ok else 'FAIL'} {s}")
# numbers as sets; order by membership in Z(b), computed as least closed set; operations by recursion on the sets
num = [frozenset()]
for _ in range(40): num.append(frozenset([num[-1]]))
def Zs(x):
    M = {x}; todo = [x]
    while todo:
        for e in todo.pop():
            if e not in M: M.add(e); todo.append(e)
    return M
def pred(x): return next(iter(x))
def plus(a, n): return a if not n else frozenset([plus(a, pred(n))])
def times(b, n): return num[0] if not n else plus(times(b, pred(n)), b)
idx = {x: i for i, x in enumerate(num)}
out(all(idx[plus(num[i], num[j])] == i + j for i in range(9) for j in range(9)) and all(idx[times(num[i], num[j])] == i * j for i in range(7) for j in range(6))
    and all((num[i] in Zs(num[j])) == (i <= j) for i in range(20) for j in range(20)), "sum, product, <= built on the sets 0,(0),((0)).. are the usual ones")
def le_(a, b): return a in Zs(b)
def Ls(m, n, p, q): x, y = times(num[q], num[m]), times(num[p], num[n]); return le_(x, y) and x != y
def Es(m, n, p, q): return times(num[q], num[m]) == times(num[p], num[n])
def L(x, y): return y[1] * x[0] < y[0] * x[1]
def E(x, y): return y[1] * x[0] == y[0] * x[1]
G5 = list(it.product(range(1, 6), repeat=2))
out(all(Ls(*x, *y) == L(x, y) == (Q(*x) < Q(*y)) and Es(*x, *y) == E(x, y) == (Q(*x) == Q(*y)) for x in G5 for y in G5), "< and ~ on the sets agree with the rationals, members 1..5")
def laws(x, y, z):
    s = lambda a, b: (b[1] * a[0] + b[0] * a[1], a[1] * b[1]); p = lambda a, b: (a[0] * b[0], a[1] * b[1])
    ok = E(x, x) and E(x, y) == E(y, x) and L(x, y) + E(x, y) + L(y, x) == 1
    if E(x, y): ok &= (not E(y, z) or E(x, z)) and (not L(y, z) or L(x, z)) and (not L(z, y) or L(z, x)) and E(s(x, z), s(y, z)) and E(p(x, z), p(y, z))
    if L(x, y): ok &= (not L(y, z) or L(x, z)) and L(s(x, z), s(y, z)) and L(p(x, z), p(y, z)) and L(x, (x[0] + y[0], x[1] + y[1])) and L((x[0] + y[0], x[1] + y[1]), y)
    return ok and L(x, (2 * x[0], x[1])) and L((x[0], 2 * x[1]), x) and L(x, (x[0] + 1, 1))
out(all(laws(*t) for t in it.product(G5, repeat=3)), "F1-F11, F13-F16: all triples of fractions with members 1..5")
def big():
    x = (random.randint(1, 10**9), random.randint(1, 10**9)); k = random.randint(1, 99); l = random.randint(1, 99); r = random.random()
    y = (k * x[0], k * x[1]) if r < .5 else (x[0] + random.randint(0, 2), x[1] + random.randint(0, 2))
    return x, y, (l * y[0], l * y[1]) if random.random() < .5 else (y[0] + 1, y[1])
out(all(laws(*big()) for _ in range(20000)), "the same for 20000 triples of large, close or equivalent fractions")
out(all(L((m, 1), (p, 1)) == (m < p) and E((m, 1), (p, 1)) == (m == p) for m in range(30) for p in range(30)) and E((1, 1), (0, 0)) and E((0, 0), (2, 1)) and not E((1, 1), (2, 1)), "F12, F17")
# cuts: on the grid of fractions with members 1..3 every subset
G = list(it.product(range(1, 4), repeat=2)); subs = [frozenset(c) for k in range(10) for c in it.combinations(G, k)]
low = lambda C: all(x in C for y in C for x in G if L(x, y)); equ = lambda C: all(x in C for y in C for x in G if E(x, y))
landau = lambda C: all(L(x, y) for x in C for y in G if y not in C)
out(all(landau(C) == (low(C) and equ(C)) for C in subs), "'each member lies below each non-member' = property (3) + closed under ~, all 512 subsets of a grid")
D = [C for C in subs if low(C)]; DE = [C for C in D if equ(C)]
out(all(A <= B or B <= A for A in DE for B in DE) and any(not (A <= B or B <= A) for A in D for B in D), "C2 on the grid: chain with closure under ~ (C1); without it C2 fails, so C1 and hence (4) is needed")
# real cuts given by predicates: x<1, x^2<2, x^2<3, x<3/2, x^3<5 and the four examples of C6
H = list(it.product(range(1, 41), repeat=2)); one, two = (1, 1), (2, 1)
cuts = [lambda x: L(x, one), lambda x: x[0]**2 < 2 * x[1]**2, lambda x: x[0]**2 < 3 * x[1]**2, lambda x: L(x, (3, 2)), lambda x: x[0]**3 < 5 * x[1]**3]
def props(C, W=range(1, 200)):
    M = [x for x in H if C(x)]
    greatest = [x for x in M if x[0] <= 6 and x[1] <= 6 and not any(C((k * x[0] + 1, k * x[1])) for k in W)]
    mx = max(M, key=lambda x: Q(*x), default=None)
    return bool(M), len(M) < len(H), mx is None or all(C(x) for x in H if L(x, mx)), not greatest
want = [(0, 1, 1, 1), (1, 0, 1, 1), (1, 1, 0, 1), (1, 1, 1, 0)]
ex = [lambda x: False, lambda x: True, lambda x: L(one, x) and L(x, two), lambda x: not L(one, x)]
out(all(all(props(C)) for C in cuts) and [tuple(map(int, props(C))) for C in ex] == want, "five cuts have all four properties; the four sets of C6 lack exactly the one named (members to 40)")
odd = lambda x: L(x, one) or x == one
out(tuple(map(int, props(odd))) == (1, 1, 1, 0) and not odd((2, 2)), "C1 fails without (4): the fractions below 1 with (1,1) alone")
# ---- the first reader's checker
sys.path.insert(0, os.path.join(HERE, "..", "proof", "checks")); sys.dont_write_bytecode = True
import kernel as KN
seen = []; T0 = KN.T; ind = [0]
def T1(H, c): t = T0(H, c); seen.append(t); return t
KN.T = T1; I0 = KN.induct
def I1(*a): ind[0] += 1; return I0(*a)
KN.induct = I1
import arith; a0 = ind[0]
import fractions_cuts as FC
def walk(A, bad):             # first place of I and K holds a bare variable; i stands nowhere else
    if isinstance(A, str): bad.append(A) if A == 'i' else None; return
    if A[0] == 'b': return
    if A[0] == 'P' and A[1] in 'IK':
        if not (isinstance(A[2], str) or A[2][0] == 'b'): bad.append(A)
        for x in A[3:]: walk(x, bad)
        return
    for x in A[(2 if A[0] == 'P' else 1):]: walk(x, bad)
bad = []
for t in seen:
    for f in list(t.H) + [t.c]: walk(f, bad)
out(not bad and a0 > 0 and ind[0] == a0, f"in {len(seen)} steps the index i of C5 stands only as index and no induction ({a0} uses) falls in fractions_cuts.py: C5 holds for any index domain")
def ev(t, e):
    if isinstance(t, str): return e[t]
    if t[0] == '0': return 0
    if t[0] == 'S': return ev(t[1], e) + 1
    x, y = ev(t[1], e), ev(t[2], e); return x + y if t[0] == '+' else x * y
def rt(d):
    r = random.random()
    if d == 0 or r < .3: return random.choice(['a', 'b', 'c', ('0',)])
    return ('S', rt(d - 1)) if r < .5 else (random.choice('+*'), rt(d - 1), rt(d - 1))
def nv(p, e):
    s = 0
    for mon, k in p:
        for v in mon: k *= e[v]
        s += k
    return s
def nev(A, e):
    if A == KN.F: return False
    if A[0] == '->': return True
    x, y = nv(A[1], e), nv(A[2], e); return x == y if A[0] == '=' else x < y if A[0] == '<' else x <= y
ok = KN.STAGE == 2
for _ in range(4000):
    h = random.choice(['=', '<', 'le']); s, t = rt(3), rt(3); N = KN.norm((h, s, t))
    for _ in range(6):
        e = {v: random.randint(0, 4) for v in 'abc'}; x, y = ev(s, e), ev(t, e)
        ok &= nev(N, e) == (x == y if h == '=' else x < y if h == '<' else x <= y)
out(ok, "his normal form keeps the truth value: 4000 random equations and inequalities at 6 places each")
def closed(A, d=0):
    if isinstance(A, str): return False
    if A[0] == 'b': return A[1] < d
    if A[0] in ('all', 'ex'): return closed(A[1], d + 1)
    return all(closed(x, d) for x in A[(2 if A[0] == 'P' else 1):])
fc = [k for k in FC.TH if k[0] in 'FC' and k[1].isdigit()]
out(len(fc) == 26 - 0 and all(closed(t.c) and not t.H for t in FC.TH.values()) and len(KN.AXIOMS) == 9, f"his {len(FC.TH)} statements ({len(fc)} on fractions and cuts) are closed, without hypotheses, from 9 equations and induction")
