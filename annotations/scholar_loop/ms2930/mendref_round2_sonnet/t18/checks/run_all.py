"""Referee's checks.  J01-J07 use no code of the first reader; J08 and J09 read his theorems to compare them."""
import os, sys, random, itertools
from fractions import Fraction as Q
n_ = [0]
def out(ok, t): n_[0] += 1; print(f"J{n_[0]:02d} {'PASS' if ok else 'FAIL'} {t}")

# numbers built as on the pages: 0 = empty set, (a) = {a}
W = [frozenset()]
for i in range(9): W.append(frozenset([W[-1]]))
def Z(b):          # least set containing b and, with y, every element of y
    s, todo = {b}, [b]
    while todo:
        for e in todo.pop():
            if e not in s: s.add(e); todo.append(e)
    return s
out(all(W[a] != W[0] for a in range(1, 10)) and len(set(W)) == 10 and all((W[a] in Z(W[b])) == (a <= b) for a in range(10) for b in range(10)),
    "sets 0,(0),...: (a)!=0, successor one-to-one, a in Z(b) iff a<=b (a,b<10)")
def add(a, n): return a if n == 0 else add(a, n - 1) + 1
def mul(b, n): return 0 if n == 0 else add(mul(b, n - 1), b)
out(all(add(a, b) == a + b and mul(a, b) == a * b for a in range(12) for b in range(12)), "recursions of r03 and r07-r08 give sum and product (<12)")

G = list(itertools.product(range(1, 6), repeat=2))
def L(x, y): return y[1] * x[0] < y[0] * x[1]
def E(x, y): return y[1] * x[0] == y[0] * x[1]
ok = all(E(x, x) and [L(x, y), E(x, y), L(y, x)].count(True) == 1 and (L(x, y) == (Q(*x) < Q(*y))) for x in G for y in G)
ok &= all((not (E(x, y) and E(y, z)) or E(x, z)) and (not (L(x, y) and (L(y, z) or E(y, z))) or L(x, z)) and (not (E(x, y) and L(y, z)) or L(x, z)) for x in G for y in G for z in G)
ok &= all(not L(x, y) or (L(x, (x[0] + y[0], x[1] + y[1])) and L((x[0] + y[0], x[1] + y[1]), y)) for x in G for y in G)
ok &= all(L((m, n + n), (m, n)) and L((m, n), (m + m, n)) and L((m, n), (m + 1, 1)) for m, n in G)
out(ok, "F1-F11 on all fractions with members 1-5")
def S(x, y): return (y[1] * x[0] + y[0] * x[1], x[1] * y[1])
def P(x, y): return (x[0] * y[0], x[1] * y[1])
H = list(itertools.product(range(1, 4), repeat=2))
out(all(0 not in f(x, y) and (not (R1(x, z) and R2(y, w)) or (E if R1 is E and R2 is E else L)(f(x, y), f(z, w)))
        for f in (S, P) for R1 in (E, L) for R2 in (E, L) for x in H for y in H for z in H for w in H),
    "F13-F16 with both members replaced at once, members 1-3")

# cuts: universe = fractions k/12 (finite stand-in); bounded-denominator model of the hand lemmas
U = [(a, b) for a in range(1, 7) for b in range(1, 7)]
vals = sorted({Q(*x) for x in U})
segs = [frozenset(x for x in U if Q(*x) < v) for v in vals]     # initial segments closed under ~
ok = all(c <= d or d <= c for c in segs for d in segs)
def below(x, N): return {(a, b) for a in range(1, N) for b in range(1, N) if L((a, b), x)}
ok &= all((L(x, y) or E(x, y)) == (below(x, 30) <= below(y, 30)) for x in G for y in G)
out(ok, "C2 on initial segments; C4 on fractions 1-5 with cuts truncated at members < 30")

# the two one-sided claims of F17
R = list(itertools.product(range(0, 8), repeat=2))
out(E((1, 1), (0, 0)) and E((0, 0), (2, 1)) and not E((1, 1), (2, 1)) and not any(L(y, (0, n)) for y in R for n in range(8)) and not any(L((m, 0), y) for y in R for m in range(8)),
    "F17: (0,0) breaks transitivity; nothing below (0,n), nothing above (m,0) (members < 8)")

# the nine starting statements alone, without induction, do not give 0+n=n:
# model: the naturals plus one extra chain w+k (k in Z), with 0+(w+k) = w+k+1
N_ = lambda k: (0, k)
def s(x): return (x[0], x[1] + 1)
def pl(a, b):
    if b[0] == 0: return (a[0], a[1] + b[1]) if a[0] == 0 else (1, a[1] + b[1])
    if a == (0, 0): return (1, b[1] + 1)
    return (1, a[1] + b[1])
D = [(0, k) for k in range(8)] + [(1, k) for k in range(-8, 9)]
out(all(pl(a, N_(0)) == a and pl(a, s(b)) == s(pl(a, b)) and s(a) != N_(0) for a in D for b in D) and pl(N_(0), (1, 0)) != (1, 0),
    "without induction: a model of S!=0, S one-to-one, the two sum equations in which 0+n != n (sum part only)")

# compare the first reader's theorems that his run_all never compares with a statement
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'proof', 'checks'))
import kernel as KN
from fractions_cuts import *
def get(k): return next(t for n, t in TH.items() if n.split()[0] == k)
NZ = lambda *v: KN.And(*[KN.Not(KN.eq(x, KN.Z)) for x in v])
def Lt(a, b, c, d): return KN.lt(KN.mul(d, a), KN.mul(c, b))
def Eq(a, b, c, d): return KN.eq(KN.mul(d, a), KN.mul(c, b))
m, n, p, q = 'mnpq'; o = KN.S(KN.Z); mp, nq = KN.add(m, p), KN.add(n, q)
want = {
 'F8': KN.All('m n p q', KN.Imp(Lt(m, n, p, q), KN.And(Lt(m, n, mp, nq), Lt(mp, nq, p, q)))),
 'F9': KN.All('m n', KN.Imp(NZ(m, n), KN.And(NZ(KN.add(m, m), n), Lt(m, n, KN.add(m, m), n)))),
 'F10': KN.All('m n', KN.Imp(NZ(m, n), KN.And(NZ(m, KN.add(n, n)), Lt(m, KN.add(n, n), m, n)))),
 'F11': KN.All('m n', KN.Imp(NZ(m, n), Lt(m, n, KN.S(m), o))),
 'F12': KN.All('m p', KN.And(KN.Iff(Lt(m, o, p, o), KN.lt(m, p)), KN.Iff(Eq(m, o, p, o), KN.eq(m, p))))}
bad = [k for k, f in want.items() if get(k).H or get(k).c != f]
out(not bad, f"F8-F12 as proved are the statements of answer.md: differences {bad}")
# random soundness test of the checker's atom normal forms (stage 2), on which every taut step rests
random.seed(1)
def term(d):
    r = random.random()
    if d > 2 or r < .35: return random.choice(['a', 'b', 'c', KN.Z])
    if r < .55: return KN.S(term(d + 1))
    return (KN.add if r < .8 else KN.mul)(term(d + 1), term(d + 1))
def val(t, e):
    if isinstance(t, str): return e[t]
    if t == KN.Z: return 0
    if t[0] == 'S': return val(t[1], e) + 1
    a, b = val(t[1], e), val(t[2], e); return a + b if t[0] == '+' else a * b
KN.STAGE = 2; seen = {}; bad = 0
envs = [dict(zip('abc', v)) for v in itertools.product(range(4), repeat=3)]
for _ in range(20000):
    A = (random.choice(['=', '<']), term(0), term(0))
    tv = tuple((val(A[1], e) == val(A[2], e)) if A[0] == '=' else (val(A[1], e) < val(A[2], e)) for e in envs)
    N = KN.norm(A)
    if N == KN.F: bad += any(tv)
    elif N == ('->', KN.F, KN.F): bad += not all(tv)
    else: bad += seen.setdefault(N, tv) != tv
out(bad == 0, f"20000 random atoms: atoms the checker identifies have equal truth values (a,b,c<4); violations {bad}")
