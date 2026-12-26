import sys, os, random, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kernel import *
import ast
P, N = ast.literal_eval(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'proof.txt')).read()); res = []
def K(ok, s): res.append(ok); print(f"K{len(res):02d} {'PASS' if ok else 'FAIL'} {s}")
def terms(x, kind):
    if x[0] == kind: yield x
    for y in x[1:]:
        if isinstance(y, tuple): yield from terms(y, kind)
B = ('b', 0)

K(check(P) is None, f"every one of the {len(P)} lines is an axiom, a recursion equation, a substitution or a propositional consequence of earlier lines")

g = eps(('~', ('A', B)))
goal = imp(an(('A', O), imp(('A', p(g)), ('A', S(p(g))))), ('A', V('b')))
K(P[N['INDUCTION']][0] == goal, "the last line is A0 & (Ae -> Ae') -> Ab, with e = delta(eps_a not-Aa): induction, with one instance of the step")
K(P[N['LEMMA1']][0] == imp(ne(t(V('x')), O), ne(t(S(V('x'))), O)) and P[N['LEMMA2']][0] == ne(t(V('b')), O)
  and P[N['R27a']][0] == imp(ne(V('a'), O), ne(D(V('a'), p(V('a'))), O)), "lemma 1, lemma 2 and row r27 are the lines stated in answer.md")

SPEC = {'p': ('p0', 'pS', 1), 'D': ('D0', 'DS', 2), 'c': ('c0', 'cS', 1), 't': ('t0', 'tS', 1), 'f': ('f0', 'fS', 1)}
order, ok = [], True
for h, (z, s, pos) in SPEC.items():               # h(..0..) = a ; h(..n'..) = b(h(..n..), n, parameters)
    L0, R0 = AXIOMS[z][1:]; L, R = AXIOMS[s][1:]
    par = [q for i, q in enumerate(L[1:], 1) if i != pos]; var = L[pos][1]
    ok &= L[0] == L0[0] == h and L0[pos] == O and L[pos] == S(var) and var[0] == 'v' and all(q[0] == 'v' for q in par)
    rec = L[:pos] + (var,) + L[pos + 1:]
    ok &= all(q == rec for q in terms(R, h)) and not list(terms(R0, h))
    ok &= {q for side in (R, R0) for q in terms(side, 'v')} <= set(par) | {var}
    for k in SPEC:
        if k != h and k not in order: ok &= not list(terms(R, k)) and not list(terms(R0, k))
    ok &= not any(True for side in (L, R, L0, R0) for k in ('eps', 'A') for _ in terms(side, k)); order.append(h)
K(ok, "the five recursions have the form of page 82, each uses only earlier functions, none contains eps or a predicate")

used = sorted({r[1] for _, r in P if r[0] == 'eps'}); bodies = {r[2] for _, r in P if r[0] == 'eps'}
K(used == [1, 2], f"of the axioms for eps only (I) and (II) are used, for {len(bodies)} formulas")

def ev(x, env, A, st=()):
    h = x[0]
    if h == 'v': return env[x[1]]
    if h == 'b': return st[-1 - x[1]]
    if h == '0': return 0
    if h == 'eps': return next((k for k in range(14) if ev(x[1], env, A, st + (k,))), 0)
    if h == '->': return not ev(x[1], env, A, st) or ev(x[2], env, A, st)
    if h == '&': return ev(x[1], env, A, st) and ev(x[2], env, A, st)
    q = [ev(y, env, A, st) for y in x[1:]]
    return {'S': lambda: q[0] + 1, 'p': lambda: max(q[0] - 1, 0), 'D': lambda: max(q[0] - q[1], 0),
            'c': lambda: q[1] if q[0] else q[2], 't': lambda: T(q[0]), 'f': lambda: Fn(q[0]),
            '=': lambda: q[0] == q[1], 'A': lambda: q[0] in A, '~': lambda: not q[0]}[h]()
def T(n):
    r = 1
    for i in range(n): r = (1 if (i + 2) - (i + 1) else 0) if r else 0
    return r
def Fn(n):
    r = 0
    for i in range(n): r = r + 1 if T(r + 1) else 0
    return r
random.seed(1); bad = 0; cnt = 0
for F, _ in P:
    vs = sorted({q[1] for q in terms(F, 'v')})
    for _ in range(12):
        A = {k for k in range(12) if random.random() < .7}; env = {q: random.randrange(5) for q in vs}
        cnt += 1; bad += not ev(F, env, A)
K(bad == 0, f"all lines are true of the numbers, eps read as the least number ({cnt} random evaluations; guards against a wrong axiom)")

# numbers with one element w (ledger L89)
W = 'w'; s = lambda q: W if q == W else q + 1; pr = lambda q: W if q == W else max(q - 1, 0)
dd = lambda q, r: 0 if r == W else W if q == W else max(q - r, 0); ph = lambda c, q, r: r if c == 0 else q
M = list(range(12)) + [W]; tt = lambda q: 0 if q == W else 1
fine = all(dd(q, 0) == q and dd(q, s(r)) == pr(dd(q, r)) and pr(s(q)) == q and (q == 0 or q == s(pr(q))) for q in M for r in M)
fine &= all(ph(s(c), q, r) == q and ph(0, q, r) == r for c in M for q in M for r in M)
fine &= all(tt(s(q)) == ph(tt(q), ph(dd(s(s(q)), s(q)), 1, 0), 0) for q in M) and tt(0) == 1
S7 = list(range(7)) + [W]
fine &= all(any(all(dd(q, r) == 0 for r in X) for q in X) for k in range(1, 9) for X in itertools.combinations(S7, k))
K(fine, "model with one element w: the recursions of delta, difference, case function and t hold, and the sets (up to 6 and w) have a least element; induction fails for t /= 0")
K(not any(v == ph(tt(s(v)), s(v), 0) for v in list(range(2000)) + [W]), "in that model the recursion of f has no solution at w: f is what excludes it")

rej = 0; idx = [i for i, (F, r) in enumerate(P) if r[0] == 'tau']
for i in idx:                                     # each negated conclusion must be refused
    Q = P[:i] + [(no(P[i][0]), P[i][1])]; rej += not follows([P[j][0] for j in P[i][1][1]], no(P[i][0]))
less = {k: v for k, v in AXIOMS.items() if k != 'fS'}
K(rej == len(idx) and check(P, use_eps=(1,)) is not None and check(P, axioms=less) is not None,
  f"control: the checker refuses the negation of each of the {len(idx)} propositional steps, and the derivation without (II) or without f")

def rnd(k): 
    if k == 0: return ('A', V(random.choice('abcd')))
    h = random.choice(['~', '&', '->']); return (h, rnd(k - 1)) if h == '~' else (h, rnd(k - 1), rnd(random.randrange(k)))
def tv(F, v): return v[F[1][1]] if F[0] == 'A' else not tv(F[1], v) if F[0] == '~' else \
    (tv(F[1], v) and tv(F[2], v)) if F[0] == '&' else (not tv(F[1], v) or tv(F[2], v))
same = 0; yes = 0
for _ in range(1500):
    X, Y, Z = rnd(3), rnd(2), rnd(3)
    truth = all(tv(Z, v) for c in itertools.product([0, 1], repeat=4) for v in [dict(zip('abcd', c))] if tv(X, v) and tv(Y, v))
    same += truth == follows([X, Y], Z); yes += truth
K(same == 1500 and 100 < yes < 1400, f"control: the propositional test agrees with truth tables on 1500 random cases ({yes} valid)")
