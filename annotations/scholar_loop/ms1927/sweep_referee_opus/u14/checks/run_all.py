"""Referee's checks for R139; uses none of the first reader's code.
A: Kripke models for MINIMAL logic (absurdity F is an ordinary upward closed atom), growing and possibly
   empty domains, all models on 4 rooted frames (at most 3 worlds) with at most 3 things.
B: a backward search in a cut-free sequent calculus for minimal logic, which finds its own proofs."""
import sys
from itertools import product

F = ('F',)
def E(t): return ('E', t)
def I(a, b): return ('>', a, b)
def N(a): return I(a, F)
X = E('x')
EX, ALL = ('ex', 'x', X), ('all', 'x', X)
NONE, EXN = ('all', 'x', N(X)), ('ex', 'x', N(X))

# ---------- A: models
FRAMES = [((0,),), ((0, 1), (1,)), ((0, 1, 2), (1, 2), (2,)), ((0, 1, 2), (1,), (2,))]  # up-sets of the worlds

def monotone(up, top):
    n = len(up)
    return [s for s in product(range(top + 1), repeat=n) if all(s[w] <= s[v] for w in range(n) for v in up[w])]

def models():
    for up in FRAMES:
        things, fs = monotone(up, 2), monotone(up, 1)      # 0 absent, 1 present, 2 present with E
        for k in range(4):
            for st in product(things, repeat=k):
                for f in fs:
                    yield up, st, f
MODELS = list(models())

def force(m, w, g, env):
    up, st, f = m
    k = g[0]
    if k == 'F': return f[w] == 1
    if k == 'E': return st[env[g[1]]][w] == 2
    if k == '>': return all(not force(m, v, g[1], env) or force(m, v, g[2], env) for v in up[w])
    if k == 'ex': return any(st[d][w] and force(m, w, g[2], {**env, g[1]: d}) for d in range(len(st)))
    return all(force(m, v, g[2], {**env, g[1]: d}) for v in up[w] for d in range(len(st)) if st[d][v])

def valid(prem, goal, param=False):
    """no model, no world 0, (no thing a present there) with all premises forced and the goal not"""
    for m in MODELS:
        envs = [{'a': d} for d in range(len(m[1])) if m[1][d][0]] if param else [{}]
        for env in envs:
            if all(force(m, 0, p, env) for p in prem) and not force(m, 0, goal, env): return False
    return True

# ---------- B: search
def sub(g, v, t):
    if g[0] == 'F': return g
    if g[0] == 'E': return E(t) if g[1] == v else g
    if g[0] == '>': return I(sub(g[1], v, t), sub(g[2], v, t))
    return g if g[1] == v else (g[0], g[1], sub(g[2], v, t))

def prove(hyps, goal, terms, depth):
    """hyps: frozenset; terms: parameters in use (none at the start, so no thing is presupposed)"""
    if goal in hyps: return True
    if depth == 0: return False
    new = 'p%d' % len(terms)
    if goal[0] == '>': return prove(hyps | {goal[1]}, goal[2], terms, depth - 1)
    if goal[0] == 'all': return prove(hyps, sub(goal[2], goal[1], new), terms + (new,), depth - 1)
    for h in hyps:
        if h[0] == 'ex' and not any(sub(h[2], h[1], t) in hyps for t in terms):
            return prove(hyps | {sub(h[2], h[1], new)}, goal, terms + (new,), depth - 1)
    if goal[0] == 'ex' and any(prove(hyps, sub(goal[2], goal[1], t), terms, depth - 1) for t in terms): return True
    for h in hyps:
        if h[0] == 'all':
            for t in terms:
                i = sub(h[2], h[1], t)
                if i not in hyps and prove(hyps | {i}, goal, terms, depth - 1): return True
        if h[0] == '>' and h[2] not in hyps and prove(hyps, h[1], terms, depth - 1) \
                and prove(hyps | {h[2]}, goal, terms, depth - 1): return True
    return False
def found(g): return prove(frozenset(), g, (), 8)

res = []
def rep(ok, text):
    res.append(ok); print("J%02d %s %s" % (len(res), "PASS" if ok else "FAIL", text))

G = [("1a", I(EX, N(N(EX)))), ("1b", I(EX, N(NONE))), ("2a", I(N(EX), N(EX))),
     ("2b", I(NONE, N(EX))), ("3", I(ALL, N(EXN)))]
for l, g in G: rep(valid([], g), "%s: no countermodel among %d minimal-logic models" % (l, len(MODELS)))
for l, g in G: rep(found(g), "%s: own search finds a cut-free proof in minimal logic" % l)
A, NA = E('a'), N(E('a'))
rep(valid([EX, N(EX)], F) and not valid([EX], F) and not valid([N(EX)], F),
    "1a, inner step: absurdity follows from h and n, from neither alone")
rep(valid([NONE, A], F, True) and not valid([NONE], F, True) and not valid([A], F, True),
    "1b and 2b, inner step: absurdity follows from n and E(a), from neither alone")
rep(valid([ALL, NA], F, True) and not valid([ALL], F, True) and not valid([NA], F, True),
    "3, inner step: absurdity follows from u and not-E(a), from neither alone")
rep(found(I(N(EX), NONE)) and found(I(NONE, N(EX))), "the two writings of impossibility are equivalent in minimal logic")
bad = [I(N(N(EX)), EX), I(N(NONE), EX), I(N(EXN), ALL), I(N(ALL), EXN), I(ALL, EX)]
rep(not any(valid([], g) for g in bad), "control: the converses of 1a, 1b, 3, and not-all->exists-not, all->exists have countermodels")
rep(not any(found(g) for g in bad), "control: the search finds no proof of those five")
print("%d of %d pass" % (sum(res), len(res)))
sys.exit(0 if all(res) else 1)
