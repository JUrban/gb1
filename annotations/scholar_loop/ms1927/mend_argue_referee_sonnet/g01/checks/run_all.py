"""Referee's own checks for item g01. Finite instances only. No code taken from proof/checks."""
import itertools, random
from fractions import Fraction as F

random.seed(7)
RES = []


def out(n, ok, t):
    RES.append(ok)
    print(n, "PASS" if ok else "FAIL", t)


# ---- J01: page 92 procedure, end piece computed from the proof tree (not typed in)
# formula: ('eq',s,t) ('imp',A,B) ('all',v,A); term: 0, ('s',t), variable name
X = ('all', 'x', ('eq', 'x', 0))
Y = ('all', 'y', ('eq', ('s', 'y'), 0))
E = ('eq', 0, 0)
L1 = ('imp', X, ('eq', ('s', 'a'), 0))
L2 = ('imp', X, Y)
L3 = ('imp', Y, ('eq', ('s', 0), 0))
L4 = ('imp', E, ('imp', L2, ('imp', L3, E)))


def mp(p, q):
    assert q[0] == 'imp' and q[1] == p
    return q[2]


class N:
    def __init__(s, f, how, kids=(), term=None):
        s.f, s.how, s.kids, s.term = f, how, kids, term


n1 = N(L1, 'qax', term=('s', 'a'))
n2 = N(L2, 'rule', (n1,))
n3 = N(L3, 'qax', term=0)
n4 = N(L4, 'taut')
e1 = N(E, 'eqax')
m1 = N(mp(e1.f, n4.f), 'mp', (e1, n4))
m2 = N(mp(n2.f, m1.f), 'mp', (n2, m1))
m3 = N(mp(n3.f, m2.f), 'mp', (n3, m2))


def endpiece(n):
    yield n
    if n.how != 'rule':           # stop above an obstacle
        for k in n.kids:
            yield from endpiece(k)


terms = sorted({x.term for x in endpiece(m3) if x.how == 'qax'}, key=str)


def val(t, env):
    if t == 0:
        return 0
    if isinstance(t, str):
        return env[t]
    return val(t[1], env) + 1


def ev(f, env, L):
    if f[0] == 'eq':
        return val(f[1], env) == val(f[2], env)
    if f[0] == 'imp':
        return (not ev(f[1], env, L)) or ev(f[2], env, L)
    return all(ev(f[2], {**env, f[1]: d}, L) for d in L)


ob_premises = [ev(L1, {'a': z}, [val(z, {})]) for z in terms]   # A* -> B*(z_i) wanted in place of the rule
out("J01", m3.f == E and terms == [0] and ob_premises == [False],
    "5-line proof of 0=0: computed end piece has the single term 0; the formula A*->B*(0) that must replace the obstacle is false, so no work above can prove it")

# ---- J02: same, other lists: {0,0'} repairs this example; (x)(Ey)(y=x') fails for every finite list
ok = all(ev(L1, {'a': z}, [0, 1]) for z in (0, 1))
ok &= all(any(not any(y == z + 1 for y in L) for z in L) for r in range(1, 10) for L in itertools.combinations(range(9), r))
out("J02", ok, "list {0,0'} repairs the first example; for (x)(Ey)(y=x') each of all 511 lists below 9 has a false member")

# ---- J03: M+X=N and M.X=E on cuts with exact membership, also irrational bounds
def lt(q, c):                  # q < c where c = (kind, r): r itself or sqrt(r)
    kind, r = c
    return q < r if kind == 'q' else (q < 0 or q * q < r)


cuts = [('q', F(1)), ('q', F(2, 3)), ('q', F(5, 2)), ('r', F(2)), ('r', F(3)), ('r', F(7)), ('r', F(1, 2))]


def approx(c):
    lo, hi = F(0), F(100)
    for _ in range(60):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if lt(m, c) else (lo, m)
    return lo, hi


grid = [F(p, q) for p in range(1, 40) for q in range(1, 9)]
ok, n = True, 0
for M, Nn in itertools.permutations(cuts, 2):
    if not approx(M)[1] < approx(Nn)[0]:
        continue
    for w in grid:
        if not lt(w, Nn) or lt(w, M):
            continue
        d = F(1)
        while not lt(w + d, Nn):
            d /= 2
        w1 = w + d
        x = approx(M)[0]
        x -= min(x, d) / 4
        while lt(x + d, M):
            x += d / 4
        v = x + d
        ok &= x > 0 and lt(x, M) and not lt(v, M) and w1 - v > 0 and x + (w1 - v) == w and lt(w1, Nn)
        n += 1
for M in cuts:
    for e in (F(1, 9), F(1, 2), F(19, 20)):
        e1_ = (1 + e) / 2
        x = approx(M)[0]
        y = x / e1_
        ok &= lt(x, M) and not lt(y, M) and e / x < 1 / y and x * (e / x) == e
out("J03", ok and n > 100, f"solving M+X=N and M.X=E as in the proof, {n} cases of N inside M+X, rational and square-root bounds")

# ---- J04: nested epsilon with a parameter bound by the outer one; unfolding vs kappa; the two epsilon axioms
D = range(3)


def kap(S):
    return min(S) if S else 0


ok = True
for _ in range(4000):
    A = {(a, b) for a in D for b in D if random.random() < .4}
    C = {(c, a) for c in D for a in D if random.random() < .4}
    P = {a for a in D if random.random() < .5}
    K = lambda a, holds: (holds(a) if any(holds(b) for b in D) else a == 0) and all(not holds(c) for c in D if c < a)
    inner = lambda a: kap([c for c in D if (c, a) in C])
    t = kap([a for a in D if (a, inner(a)) in A])
    Aunf = lambda a: any(K(c, lambda z: (z, a) in C) and (a, c) in A for c in D)
    ok &= (t in P) == any(K(a, Aunf) and a in P for a in D)
    ok &= all((b, inner(b)) not in A or (t, inner(t)) in A for b in D)
subs = [frozenset(c) for r in range(4) for c in itertools.combinations(D, r)]
ok &= all(S == T and kap(S) == kap(T) or S != T for S in subs for T in subs) and all(not S or kap(S) in S for S in subs)
out("J04", ok, "eps_a A(a, eps_c C(c,a)): unfolding inner-first agrees with the value of kappa, choice axiom holds (4000 random relations on 3 numbers)")


# ---- J05: S10 as cited: restriction 1 is only a prohibition; with uniqueness it gives no set W
def ordinals(mem):
    T = range(len(mem))

    def ok_(a):
        M = mem[a]
        return (all(mem[y] <= M for y in M) and all(p == q or p in mem[q] or q in mem[p] for p in M for q in M)
                and all(any(not (mem[m] & set(b)) for m in b) for r in range(1, len(M) + 1) for b in itertools.combinations(M, r)))
    return frozenset(a for a in T if ok_(a))


found = None
for n in (2, 3, 4):
    ex = [frozenset(c) for r in range(n + 1) for c in itertools.combinations(range(n), r)]
    for mem in itertools.permutations(ex, n):
        O = ordinals(mem)
        if len(O) >= 2 and any(O <= m for m in mem) and O not in mem:
            found = (mem, O)
            break
    if found:
        break
out("J05", found is not None,
    "an extensional world has a set holding all its ordinals and no set of just these: W needs axiom 2 (p.54), not restriction 1 and uniqueness"
    + (f" [{[sorted(m) for m in found[0]]}, ordinals {sorted(found[1])}]" if found else ""))

# ---- J06: the null-set world of S11 does not satisfy 1b (adjoining a thing to a set)
El = lambda x, y: False
Dn = [0]
adj = all(any(all(El(z, b) == (El(z, a) or z == x) for z in Dn) for b in Dn) for a in Dn for x in Dn if not El(x, a))
out("J06", not adj, "the one-thing world satisfies the restrictions only as permissions and already violates 1b: it says nothing about the axioms of pp.53-54")
