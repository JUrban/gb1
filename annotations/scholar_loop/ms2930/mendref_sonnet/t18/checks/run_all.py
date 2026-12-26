"""Referee's own checks. J01-J09 use none of the first reader's code. All are finite tests, not proofs."""
from fractions import Fraction as Fr
from itertools import product, combinations

n_ = [0]
def out(ok, txt):
    n_[0] += 1
    print(f"J{n_[0]:02d} {'PASS' if ok else 'FAIL'} {txt}")

def lt(x, y): return y[1] * x[0] < y[0] * x[1]          # r16, r17
def eq(x, y): return y[1] * x[0] == y[0] * x[1]         # r18
def add(x, y): return (y[1] * x[0] + y[0] * x[1], x[1] * y[1])
def mul(x, y): return (x[0] * y[0], x[1] * y[1])
G = list(product(range(1, 7), repeat=2))

# F1-F7 on all fractions with members 1..6
ok = all(eq(x, x) for x in G)
ok &= all([lt(x, y), eq(x, y), lt(y, x)].count(True) == 1 and eq(x, y) == eq(y, x) for x in G for y in G)
for x in G:
    for y in G:
        for z in G:
            if eq(x, y) and eq(y, z): ok &= eq(x, z)
            if lt(x, y) and lt(y, z): ok &= lt(x, z)
            if eq(x, y) and lt(y, z): ok &= lt(x, z)
            if lt(x, y) and eq(y, z): ok &= lt(x, z)
out(ok, "F1-F7 on all 36 fractions with members 1..6, all triples")

H = list(product(range(1, 13), repeat=2))
ok = all(lt(x, (x[0] + y[0], x[1] + y[1])) and lt((x[0] + y[0], x[1] + y[1]), y) for x in H for y in H if lt(x, y))
ok &= all(lt(x, (2 * x[0], x[1])) and lt((x[0], 2 * x[1]), x) and lt(x, (x[0] + 1, 1)) for x in H)
ok &= all(lt((m, 1), (p, 1)) == (m < p) and eq((m, 1), (p, 1)) == (m == p) for m in range(1, 40) for p in range(1, 40))
out(ok, "F8-F12 on fractions with members 1..12 (F12 to 39)")

K = list(product(range(1, 5), repeat=2))
ok = True
for x, y in product(K, K):
    ok &= add(x, y) == add(y, x) and mul(x, y) == mul(y, x)
    ok &= 0 not in add(x, y) and 0 not in mul(x, y)
    for z in K:
        for op in (add, mul):
            if eq(x, z): ok &= eq(op(x, y), op(z, y)) and eq(op(y, x), op(y, z))
            if lt(x, z): ok &= lt(op(x, y), op(z, y)) and lt(op(y, x), op(y, z))
out(ok, "F13-F16 in BOTH arguments, closure, x+y and y+x the same pair (members 1..4): the missing half is true")

def bad(x, y): return x if y == (1, 1) else (x[0] + x[1], x[1])
left = all(eq(bad(x, y), bad(z, y)) for x in K for y in K for z in K if eq(x, z))
right = all(eq(bad(y, x), bad(y, z)) for x in K for y in K for z in K if eq(x, z))
out(left and not right, "left congruence alone (all F13 says) does not give 'respects ~': an operation with left but not right")

zs = list(product(range(0, 4), repeat=2))
ok = eq((1, 1), (0, 0)) and eq((0, 0), (2, 1)) and not eq((1, 1), (2, 1))
ok &= not any(lt(y, (0, n)) for y in zs for n in range(1, 4)) and not any(lt((m, 0), y) for y in zs for m in range(1, 4))
out(ok, "F17: (0,0) breaks transitivity of ~; nothing below (0,n), nothing above (m,0)")

# Step 1 on hereditary sets: 0 empty, (a) = {a}; Z(x) by closure; sum and product by the recursion theorem
E = frozenset()
def S(a): return frozenset([a])
W = [E]
for _ in range(60): W.append(S(W[-1]))
def Z(x):
    todo, got = [x], set()
    while todo:
        y = todo.pop()
        if y not in got:
            got.add(y); todo.extend(y)
    return got
def rec(a, step, n):
    """f on Z(n) built as in proofs.md 2.4"""
    k = W.index(n); f = {E: a}
    for i in range(k):
        assert W[i + 1] not in f
        f[W[i + 1]] = step(f[W[i]])
    return f
ok = all(Z(W[i]) == set(W[:i + 1]) for i in range(20))
ok &= all((W[a] in Z(E)) == (a == 0) for a in range(10))
ok &= all((W[a] in Z(W[b + 1])) == (W[a] in Z(W[b]) or a == b + 1) for a in range(12) for b in range(11))
for a in range(6):
    for b in range(6):
        s = rec(W[a], S, W[b])
        ok &= s[W[b]] == W[a + b] and set(s) == Z(W[b])
        p = rec(E, lambda y: rec(y, S, W[b])[W[b]], W[a])     # b.a: z = y + b from 0
        ok &= p[W[a]] == W[a * b]
out(ok, "Step 1 on sets: Z(n), membership equations; recursion gives a+b (z=(y)) and b.a (z=y+b), a,b<6")

# cuts.  C2 uses only downward closure and equivalents: all pairs of closed sets in a finite universe
U = list(product(range(1, 4), repeat=2))
closed = []
for mask in range(1 << len(U)):
    X = {U[i] for i in range(len(U)) if mask >> i & 1}
    if all(y in X for x in X for y in U if lt(y, x) or eq(y, x)):
        closed.append(X)
out(all(X <= Y or Y <= X for X in closed for Y in closed) and len(closed) > 5,
    f"C2: all {len(closed)} closed sets of fractions with members 1..3 are comparable")

# C3-C5 on a sample: the cut below x, as a predicate on fractions with members 1..30
M = list(product(range(1, 31), repeat=2))
def below(x): return frozenset(y for y in M if lt(y, x))
ok = all((lt(x, y) or eq(x, y)) == (below(x) <= below(y)) for x in G for y in G)
ok &= all((1, 7) in below(x) and (7, 1) not in below(x) and x not in below(x) for x in G)
for x in G:
    for y in G:
        if lt(y, x):
            med = (x[0] + y[0], x[1] + y[1]); ok &= lt(y, med) and lt(med, x)
U5 = set()
for k in range(1, 200): U5 |= {y for y in M if lt(y, (k, k + 1))}
ok &= U5 == set(below((1, 1)))
out(ok, "C3-C5 on a sample: order of cuts below x is the order of x; union of cuts below k/(k+1) is the cut below 1")

def props(P):
    one, some = True, any(P(y) for y in G)
    two = any(not P(y) for y in H)
    three = all(P(y) for x in G if P(x) for y in G if lt(y, x))
    def bigger(x):
        return any(P(y) and lt(x, y) for y in [(x[0] * k + d, x[1] * k) for k in range(2, 30) for d in (1,)])
    four = all(bigger(x) for x in G if P(x))
    return (some, two, three, four)
sets = [lambda y: False, lambda y: True, lambda y: lt((1, 1), y) and lt(y, (2, 1)), lambda y: not lt((1, 1), y)]
out(all(props(P) == tuple(j != i for j in range(4)) for i, P in enumerate(sets)),
    "C6: the four witness sets each fail exactly their own property (sample)")

# J10: the 16 statements the first reader's run_all does not compare (it only asks that a closed theorem exists)
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'proof', 'checks'))
from fractions_cuts import *
def get(k): return next(TH[x].c for x in TH if x.split()[0] == k)
a, b, c, d, e, f = 'abcdef'
def lo(m, n, p, q): return lt_k(mul_k(q, m), mul_k(p, n))
from kernel import lt as lt_k, mul as mul_k, add as add_k, eq as eq_k
def el(m, n, p, q): return eq_k(mul_k(q, m), mul_k(p, n))
six = nz(a, b, c, d, e, f)
def sm_(m, n, p, q): return (add_k(mul_k(q, m), mul_k(p, n)), mul_k(n, q))
def pr_(m, n, p, q): return (mul_k(m, p), mul_k(n, q))
ex = {
 'F7': All('a b c d', And(Or(lo(a,b,c,d), el(a,b,c,d), lo(c,d,a,b)), Not(And(lo(a,b,c,d), el(a,b,c,d))), Not(And(lo(a,b,c,d), lo(c,d,a,b))), Not(And(el(a,b,c,d), lo(c,d,a,b))))),
 'F8': All('a b c d', Imp(lo(a,b,c,d), And(lo(a,b,add_k(a,c),add_k(b,d)), lo(add_k(a,c),add_k(b,d),c,d)))),
 'F9': All('a b', Imp(nz(a,b), And(nz(add_k(a,a),b), lo(a,b,add_k(a,a),b)))),
 'F10': All('a b', Imp(nz(a,b), And(nz(a,add_k(b,b)), lo(a,add_k(b,b),a,b)))),
 'F11': All('a b', Imp(nz(a,b), lo(a,b,('S', a), ('S', ('0',))))),
}
one_ = ('S', ('0',)); two_ = ('S', one_)
ex['F12'] = All('a b', And(Iff(lo(a,one_,b,one_), lt_k(a,b)), Iff(el(a,one_,b,one_), eq_k(a,b))))
for key, op, R in (('F13', sm_, el), ('F14', sm_, lo), ('F15', pr_, el), ('F16', pr_, lo)):
    ex[key] = All('a b c d e f', Imp(six, R(a,b,e,f), R(*op(a,b,c,d), *op(e,f,c,d))))
ex['F17'] = And(el(one_,one_,('0',),('0',)), el(('0',),('0',),two_,one_), Not(el(one_,one_,two_,one_)))
def below_(x, y): return lambda m, n: And(nz(m, n), lo(m, n, x, y))
inc = All('e f', Imp(below_(a,b)('e','f'), below_(c,d)('e','f')))
ex['C4'] = All('a b c d', Imp(nz(a,b,c,d), Iff(Or(lo(a,b,c,d), el(a,b,c,d)), inc)))
def props_k(X, i):
    k = [Ex('a b', X('a','b')), Ex('a b', And(nz('a','b'), Not(X('a','b')))),
         All('a b c d', Imp(X('c','d'), nz('a','b'), lo('a','b','c','d'), X('a','b'))),
         All('a b', Imp(X('a','b'), Ex('c d', And(X('c','d'), lo('a','b','c','d')))))]
    k[i] = Not(k[i])
    return And(All('a b', Imp(X('a','b'), nz('a','b'))), *k)
Xs = [lambda m, n: F, lambda m, n: nz(m, n),
      lambda m, n: And(nz(m, n), lo(one_, one_, m, n), lo(m, n, two_, one_)),
      lambda m, n: And(nz(m, n), Not(lo(one_, one_, m, n)))]
for i, lab in enumerate(('C6a', 'C6b', 'C6c', 'C6d')):
    ex[lab] = props_k(Xs[i], i)
wrong = [k for k, v in ex.items() if get(k) != v]
out(not wrong and len(ex) == 16, f"{len(ex)} theorems F7-F17, C4, C6 state what their labels say (written out here): differing {wrong}")
