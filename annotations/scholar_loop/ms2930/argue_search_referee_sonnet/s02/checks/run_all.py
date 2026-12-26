"""Referee checks, own code.  A pair is a tuple ('p',x,y); classes are frozensets."""
import itertools, random

random.seed(11)
N = 0


def check(ok, text):
    global N
    N += 1
    print(f"J{N:02d} {'PASS' if ok else 'FAIL'} {text}")


def P(x, y): return ('p', x, y)
def prod(m, n): return frozenset(P(a, b) for a in m for b in n)
def dom(r): return frozenset(t[1] for t in r if isinstance(t, tuple))
def p13(r): return frozenset(P(t[1][1], t[2]) for t in r if isinstance(t[1], tuple))
def r13(r, m): return frozenset(t for t in r if isinstance(t[1], tuple) and P(t[1][1], t[2]) in m)
def r23(r, m): return frozenset(t for t in r if isinstance(t[1], tuple) and P(t[1][2], t[2]) in m)


# composition, converse, from product, restriction, re-bracketing, domain only: exhaustive on 2 things
D = [0, 1]
pairs = [P(a, b) for a in D for b in D]
rels = [frozenset(p for i, p in enumerate(pairs) if k >> i & 1) for k in range(16)]
I = frozenset(P(x, x) for x in D)
F = r13(prod(prod(D, D), D), I)
S = r23(prod(prod(D, D), D), I)


def comp(R, Q, Z): return p13(r23(prod(R, Z), Q))


ok = all(comp(R, Q, D) == {P(a, d) for _, a, b in R for _, c, d in Q if b == c} for R in rels for Q in rels)
ok &= all(dom(comp(S, R, D) & F) == {P(b, a) for _, a, b in R} for R in rels)
check(ok, "S11/S12: composition (all 256 pairs) and converse (all 16) on two things")

# S8: in a structure with disjoint sorts, the class {(0,(0,0))} meets the premise of IV 2) and has no set for its range
zero, one = ('set', frozenset()), ('set', frozenset([('set', frozenset())]))
z = P(zero, zero)
R = prod([zero], prod([zero], [zero]))
dom_ok = dom(R) == one[1] and len(R) == 1
is_set = lambda t: t[0] == 'set'
check(dom_ok and {t[2] for t in R} == {z} and not is_set(z),
      "S8: premise of IV 2) holds for {0}x({0}x{0}) with a=(0); range is {(0,0)}, so IV 2) as worded forces (0,0) to be an A-thing")

# S13 with a thing parameter: two pairs q=(q,q), r=(r,r) (II allows them); swapping them preserves Phi
atoms = ['a', 'q', 'r']
SELF = ('q', 'r')


def mk(x, y):
    if x == y and x in SELF:
        return x
    return P(x, y)


V = list(atoms)
for _ in range(2):
    V = list(dict.fromkeys(V + [mk(x, y) for x in V for y in V]))


def sw(t):
    if t == 'q': return 'r'
    if t == 'r': return 'q'
    if isinstance(t, tuple): return mk(sw(t[1]), sw(t[2]))
    return t


small = V[:12]
phi_inj = len({mk(x, y) for x in small for y in small}) == len(small) ** 2
auto = all(sw(mk(x, y)) == mk(sw(x), sw(y)) for x in small for y in small)
inv = lambda C: frozenset(map(sw, C)) == C
unitA = frozenset(['a'])
ident = frozenset(mk(x, x) for x in small + [sw(x) for x in small])
base = [unitA, ident, frozenset(small) | frozenset(map(sw, small))]
closed = True
for m in base:
    for n in base:
        closed &= inv(m | n) and inv(m & n) and inv(m - n) and inv(frozenset(mk(x, y) for x in m for y in n))
check(phi_inj and auto and closed and not inv(frozenset(['q'])),
      "S13: swap q<->r keeps Phi one-one and commutes with it; invariant classes stay invariant under the operations tried; {q} is not invariant, so 'x = q' gets no class from III")

# silent premise: a = b & a eta M -> b eta M (p. 112 r05).  '=' an axiomatised congruence for Phi only
cls = {'a': 'e', 'a2': 'e', 't': 't'}
things = list(cls)
Phi = lambda x, y, c: c[0] == cls[x] and c[1] == cls[y]          # one pair object per pair of =-classes
pairobj = sorted({(cls[x], cls[y]) for x in things for y in things})
M = frozenset(['a'])
VxM = frozenset(c for c in pairobj for t in things for m in M if Phi(t, m, c))
P1 = frozenset(c for c in pairobj for t in things for x in things if cls[t] == cls[x] and Phi(t, x, c))
got = frozenset(t for t in things for x in things for c in P1 & VxM if Phi(t, x, c))
check(got == {'a', 'a2'} and got != M,
      "S13: without a=b & a eta M -> b eta M the compiled class of 'x eta M' is not M (M={a}, a=a2): the law is used and not named")

