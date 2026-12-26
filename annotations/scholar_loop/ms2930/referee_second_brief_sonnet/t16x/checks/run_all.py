"""Referee's checks. Own evaluator over finite domains; no code of the first reader is imported."""
import itertools, random

N = 0
def J(ok, text):
    global N
    N += 1
    print(f"J{N:02d} {'PASS' if ok else 'FAIL'} {text}")

# formulas: ('P',t) ('R',s,t) ('C',) ('H',t..) ('n',f) ('&',f,g) ('v',f,g) ('>',f,g) ('=',f,g) ('A',x,f) ('E',x,f)
BOUND = set('xyzw')
BIN = ('&', 'v', '>', '=')

def ev(f, M, env):
    n, P, R, C = M
    k = f[0]
    if k == 'P': return P[env[f[1]]]
    if k == 'R': return R[env[f[1]]][env[f[2]]]
    if k == 'C': return C
    if k == 'n': return not ev(f[1], M, env)
    if k == '&': return ev(f[1], M, env) and ev(f[2], M, env)
    if k == 'v': return ev(f[1], M, env) or ev(f[2], M, env)
    if k == '>': return (not ev(f[1], M, env)) or ev(f[2], M, env)
    if k == '=': return ev(f[1], M, env) == ev(f[2], M, env)
    g = (ev(f[2], M, {**env, f[1]: d}) for d in range(n))
    return all(g) if k == 'A' else any(g)

def is_formula(f, over=()):
    k = f[0]
    if k in ('A', 'E'): return f[1] not in over and is_formula(f[2], over + (f[1],))
    if k in ('n',) + BIN: return all(is_formula(g, over) for g in f[1:])
    return all(t in over for t in f[1:] if t in BOUND)

def models(n, sample=None, seed=1):
    vec = list(itertools.product((False, True), repeat=n))
    if sample is None:
        for P in vec:
            for R in itertools.product(vec, repeat=n):
                for C in (False, True):
                    yield (n, P, R, C)
    else:
        r = random.Random(seed)
        for _ in range(sample):
            yield (n, r.choice(vec), tuple(r.choice(vec) for _ in range(n)), r.random() < .5)

MODELS = list(models(1)) + list(models(2, 30, 3)) + list(models(3, 8))

def equivalent(F, G, ms=MODELS):
    for M in ms:
        for a, b in itertools.product(range(M[0]), repeat=2):
            env = {'a': a, 'b': b}
            if ev(F, M, env) != ev(G, M, env): return False
    return True

def sub(f, m):
    k = f[0]
    if k in ('A', 'E'): return (k, f[1], sub(f[2], {u: v for u, v in m.items() if u != f[1]}))
    if k in ('n',) + BIN: return (k,) + tuple(sub(g, m) for g in f[1:])
    return (k,) + tuple(m.get(t, t) for t in f[1:])

def fill(K, A, params, mask=None, count=None):
    """put A(args) for H(args); with a random mask only at some places (the others get A, part of the context)"""
    k = K[0]
    if k == 'H': return sub(A, dict(zip(params, K[1:])))
    if k in ('A', 'E'): return (k, K[1], fill(K[2], A, params))
    if k in ('n',) + BIN: return (k,) + tuple(fill(g, A, params) for g in K[1:])
    return K

def rand(r, d, arity, free, bound):
    if d == 0 or r.random() < .2:
        w = r.choice(('H', 'H', 'H', 'P', 'R', 'C'))
        if w == 'H': return ('H',) + tuple(r.choice(free) for _ in range(arity))
        if w == 'P': return ('P', r.choice(free))
        if w == 'R': return ('R', r.choice(free), r.choice(free))
        return ('C',)
    k = r.choice(('n',) + BIN + ('A', 'E', 'A', 'E'))
    if k == 'n': return (k, rand(r, d - 1, arity, free, bound))
    if k in ('A', 'E'):
        if not bound: return ('n', rand(r, d - 1, arity, free, bound))
        return (k, bound[0], rand(r, d - 1, arity, free + [bound[0]] * 2, bound[1:]))
    return (k, rand(r, d - 1, arity, free, bound), rand(r, max(0, d - 2), arity, free, bound))

Pa = ('P', 'a')
PAIRS1 = [(('n', ('n', Pa)), Pa),
          (('n', ('A', 'z', ('n', ('R', 'z', 'a')))), ('E', 'z', ('R', 'z', 'a'))),
          (('A', 'z', ('&', ('R', 'a', 'z'), ('P', 'z'))), ('&', ('A', 'z', ('R', 'a', 'z')), ('A', 'z', ('P', 'z')))),
          (('v', Pa, ('&', Pa, ('R', 'b', 'a'))), Pa)]
PAIRS2 = [(('>', ('R', 'a', 'b'), Pa), ('v', ('n', ('R', 'a', 'b')), Pa)),
          (('E', 'z', ('&', ('R', 'a', 'z'), ('R', 'z', 'b'))), ('E', 'z', ('&', ('R', 'z', 'b'), ('R', 'a', 'z'))))]

J(all(equivalent(A, B) for A, B in PAIRS1 + PAIRS2), "the premises A~B used below hold in all structures of 1 thing, 30 samples of 2 and 8 of 3")

def run(pairs, params, count, seed):
    r = random.Random(seed); done = 0; bad = 0; under = 0
    while done < count:
        K = rand(r, 4, len(params), ['a', 'b'], ['x', 'y'])
        if 'H' not in str(K): continue
        A, B = r.choice(pairs)
        F, G = fill(K, A, params), fill(K, B, params)
        if not (is_formula(F) and is_formula(G)): continue
        done += 1
        under += any(f"'H', '{v}'" in str(K) or f", '{v}')" in str(K) for v in 'xy')
        bad += not equivalent(F, G)
    return done, bad, under

d, bad, under = run(PAIRS1, ('a',), 500, 5)
J(bad == 0 and under > 50, f"theorem, H with one argument: {d} random contexts, {under} with a bound letter as argument, {bad} counterexamples")
d, bad, under = run(PAIRS2, ('a', 'b'), 400, 6)
J(bad == 0 and under > 50, f"theorem, H with two arguments: {d} random contexts, {under} with a bound letter as argument, {bad} counterexamples")

# every context of up to two quantifiers/signs over H(t), exhaustively
def layer(fs, side):
    out = list(fs) + [('n', f) for f in fs] + [(o, f, g) for o in BIN for f in fs for g in side] + [(o, g, f) for o in BIN for f in fs for g in side]
    out += [(q, x, sub(f, {a: x})) for q in 'AE' for a, x in (('a', 'x'), ('b', 'y')) for f in fs if f"'{x}'" not in str(f)]
    return list(dict.fromkeys(out))
base = [('H', 'a'), ('H', 'b'), ('C',)]
small = list(models(1)) + list(models(2, 14, 4))
A, B = PAIRS1[1]
cnt = bad = 0
for K in layer(layer(base, base), base):
    F, G = fill(K, A, ('a',)), fill(K, B, ('a',))
    if 'H' in str(K) and is_formula(F) and is_formula(G):
        cnt += 1; bad += not equivalent(F, G, small)
J(bad == 0 and cnt > 500, f"theorem, {cnt} contexts of depth <= 2 over H(a),H(b),C (one member of an outer binary sign atomic), 8 structures of 1 and 14 of 2 things: {bad} counterexamples")

# the lemma of steps 7, 8: equivalence valid for every a gives equivalence of (x) and of (Ex)
r = random.Random(9); got = bad = 0
while got < 150:
    F1, G1 = rand(r, 2, 0, ['a', 'b'], ['y']), rand(r, 2, 0, ['a', 'b'], ['y'])
    F1, G1 = sub(F1, {}), sub(G1, {})
    if "'H'" in str(F1) + str(G1) or F1 == G1 or not equivalent(F1, G1, small): continue
    got += 1
    for q in 'AE':
        bad += not equivalent((q, 'x', sub(F1, {'a': 'x'})), (q, 'x', sub(G1, {'a': 'x'})), small)
J(bad == 0, f"lemma of steps 7 and 8 on {got} pairs of distinct equivalent formulas, both quantifiers: {bad} failures")

# control: the semantic test does find counterexamples when the premise is not A~B
d, bad, under = run([(Pa, ('n', Pa))], ('a',), 200, 5)
J(bad > 50, f'control: with A = P(a), B = ~P(a) the same test finds {bad} counterexamples among {d} contexts')

# step 7's stated reason for 'x not in G1(a)' is not enough by itself
K1x = ('H', 'x'); B_bad = ('E', 'x', ('R', 'x', 'a'))
G1a = fill(sub(K1x, {'x': 'c'}), B_bad, ('a',))
J("'x'" in str(G1a) and not is_formula(('A', 'x', fill(K1x, B_bad, ('a',)))),
  "step 7: with K=(x)H(x), B=(Ex)R(x,a), x is in G1(c) although c was put for x in K1; only 'K[B] is a formula' excludes it")

# condition: without it (bound letter in B) the replacement fails
A_, B_ = ('E', 'y', ('R', 'y', 'a')), B_bad
F = ('A', 'x', fill(('H', 'x'), A_, ('a',))); G = ('A', 'x', fill(('H', 'x'), B_, ('a',)))
J(equivalent(A_, B_) and not equivalent(F, G, small) and not is_formula(G), "condition 2: A~B holds, K[A]~K[B] fails in 2 things, K[B] is no formula")

# the first reader's K02 and K03 cannot fail
rr = random.Random(2)
k02 = all(t[2*x+u] == t[2*y+v] for t in [tuple(rr.random() for _ in range(4)) for _ in range(200)]
          for x, y, u, v in itertools.product((0, 1), repeat=4) if x == y and u == v)
un = list(itertools.product((0, 1), repeat=2))
k03 = len(un) == 4 and all((t[2*f[0]+g[0]], t[2*f[1]+g[1]]) in un for t in itertools.product((0, 1), repeat=4) for f in un for g in un)
J(k02 and k03, "K02 is true even of 200 tables of random reals; K03's list 'un' is all four unary functions, so its test is automatic")
