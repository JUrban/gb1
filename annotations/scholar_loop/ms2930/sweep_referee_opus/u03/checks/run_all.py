"""Referee's own checks for R289 (p. 123, r12-r13). Standard library only; no code of the first reader is used.

Values are computed as whole truth vectors: one bit for each pair (interpretation, assignment of x, y).
"""
import itertools, random
from functools import lru_cache

# ---------- all interpretations of two two-place signs R, T on domains 1 and 2, all assignments of x, y ----------
POINTS = []
for d in (1, 2):
    cells = list(itertools.product(range(d), repeat=2))
    rel = [frozenset(c for i, c in enumerate(cells) if m >> i & 1) for m in range(1 << len(cells))]
    for r in rel:
        for t in rel:
            for x in range(d):
                for y in range(d):
                    POINTS.append((d, r, t, x, y))
INDEX = {p: i for i, p in enumerate(POINTS)}
FULL = (1 << len(POINTS)) - 1

def vec(test):
    return sum(1 << i for i, p in enumerate(POINTS) if test(*p))

# masks for the quantifiers: the block of points that differ from p only in x (only in y)
def blocks(k):
    seen = {}
    for i, p in enumerate(POINTS):
        seen.setdefault(p[:k] + p[k + 1:], []).append(i)
    return [sum(1 << i for i in b) for b in seen.values()]
BLOCK = {'x': blocks(3), 'y': blocks(4)}

def atoms_in(first, second):
    """vectors of the atoms when the sign R means `first` and T means `second` (0 = the r, 1 = the t of a point)"""
    out = {('eq', 'x', 'y'): vec(lambda d, r, t, x, y: x == y)}
    for sign, which in (('R', first), ('T', second)):
        for a in 'xy':
            for b in 'xy':
                out[(sign, a, b)] = vec(lambda d, r, t, x, y: ({'x': x, 'y': y}[a], {'x': x, 'y': y}[b]) in (r, t)[which])
    return out
PLAIN, SWAPPED = atoms_in(0, 1), atoms_in(1, 0)
BOTH_R = atoms_in(0, 0)

def value(f, atoms, memo):
    if f in memo: return memo[f]
    k = f[0]
    if k in ('R', 'T', 'eq'): out = atoms[f]
    elif k == 'not': out = FULL ^ value(f[1], atoms, memo)
    elif k in ('and', 'or', 'imp', 'iff'):
        a, b = value(f[1], atoms, memo), value(f[2], atoms, memo)
        out = {'and': a & b, 'or': a | b, 'imp': (FULL ^ a) | b, 'iff': FULL ^ a ^ b}[k]
    else:
        a, out = value(f[2], atoms, memo), 0
        for m in BLOCK[f[1]]:
            if (a & m) == m if k == 'all' else a & m: out |= m
    memo[f] = out
    return out

def rename(f, m):
    if f[0] in ('R', 'T'): return (m[f[0]],) + f[1:]
    if f[0] == 'eq': return f
    if f[0] == 'not': return ('not', rename(f[1], m))
    if f[0] in ('all', 'ex'): return (f[0], f[1], rename(f[2], m))
    return (f[0], rename(f[1], m), rename(f[2], m))

def signs(f):
    if f[0] in ('R', 'T'): return {f[0]}
    if f[0] == 'eq': return set()
    if f[0] == 'not': return signs(f[1])
    if f[0] in ('all', 'ex'): return signs(f[2])
    return signs(f[1]) | signs(f[2])

def free(f):
    if f[0] in ('R', 'T', 'eq'): return set(f[1:])
    if f[0] == 'not': return free(f[1])
    if f[0] in ('all', 'ex'): return free(f[2]) - {f[1]}
    return free(f[1]) | free(f[2])

def grow(fs):
    out = list(fs) + [('not', f) for f in fs]
    out += [(q, v, f) for q in ('all', 'ex') for v in 'xy' for f in fs]
    out += [(o, f, g) for o in ('and', 'or', 'imp', 'iff') for f in fs for g in fs]
    return out
AT = [('R', 'x', 'y'), ('R', 'y', 'x'), ('R', 'x', 'x'), ('T', 'x', 'y'), ('eq', 'x', 'y')]
L1 = grow(AT)
L2 = grow(L1)
MP, MS = {}, {}

def report(name, ok, text):
    print('%s %s %s' % (name, 'PASS' if ok else 'FAIL', text))

# J01 the lemma, with the hardest renaming: R and T change places
swap = {'R': 'T', 'T': 'R'}
ok = all(value(f, PLAIN, MP) == value(rename(f, swap), SWAPPED, MS) for f in L2)
report('J01', ok, 'lemma of step 1: all %d formulas of at most 2 building steps over 5 atoms, R and T exchanged, all %d '
       'pairs (interpretation, assignment) on domains 1-2' % (len(L2), len(POINTS)))

# J02 statement (b): systems of one and two closed axioms; models found axiom by axiom
closed = [f for f in L2 if not free(f)]
rng = random.Random(289)
pairs = [(f, g) for f in closed[:60] for g in closed[:60]] + [tuple(rng.sample(closed, 2)) for _ in range(4000)]
ok = True
for f, g in pairs:
    F = ('and', rename(f, swap), rename(g, swap))
    ok &= value(F, SWAPPED, MS) == value(f, PLAIN, MP) & value(g, PLAIN, MP)
report('J02', ok, 'statement (b): F(S) true exactly where both axioms hold, %d systems of two closed axioms (partly '
       'a seeded sample), domains 1-2' % len(pairs))

# J03 the new variables must be different from one another
f = ('ex', 'x', ('ex', 'y', ('and', ('R', 'x', 'y'), ('not', ('T', 'x', 'y')))))
one = rename(f, {'R': 'R', 'T': 'R'})
ok = value(f, PLAIN, MP) != 0 and value(one, BOTH_R, {}) == 0
report('J03', ok, 'one variable for two basic predicates would spoil the lemma: (Ex)(Ey)(R & not T) has models, its '
       'image has none')

# J04 statement (a), "free signs are just these variables": a basic predicate that no axiom mentions
ax = ('all', 'x', ('not', ('R', 'x', 'x')))
pad = ('all', 'x', ('all', 'y', ('imp', ('T', 'x', 'y'), ('T', 'x', 'y'))))
ok = signs(ax) == {'R'} and signs(('and', ax, pad)) == {'R', 'T'} \
    and value(ax, PLAIN, MP) == value(('and', ax, pad), PLAIN, MP)
report('J04', ok, 'if no axiom mentions T, F has only the variable of R; adding (x)(y)(T(x,y)->T(x,y)) puts it in and '
       'keeps the models')

# J05 an axiom with free variables holds for all values iff its generalisation does
ok, n = True, 0
struct = {}
for i, p in enumerate(POINTS): struct.setdefault(p[:3], []).append(i)
masks = [sum(1 << i for i in b) for b in struct.values()]
for f in L1:
    a, c = value(f, PLAIN, MP), value(('all', 'x', ('all', 'y', f)), PLAIN, MP)
    for m in masks:
        ok &= ((a & m) == m) == ((c & m) == m) and (c & m) in (0, m)
        n += 1
report('J05', ok, 'generalising an axiom: %d cases, all formulas of at most 1 building step, all interpretations on '
       'domains 1-2' % n)

# ---------- the infinite list: P holds of everything, so only = matters ----------
def true_in(f, v, size):
    """value when P holds of all things; size None = infinitely many (used things and one unused suffice, by symmetry)"""
    k = f[0]
    if k == 'P': return True
    if k == 'eq': return v[f[1]] == v[f[2]]
    if k == 'not': return not true_in(f[1], v, size)
    if k == 'and': return true_in(f[1], v, size) and true_in(f[2], v, size)
    used = sorted(set(v.values()))
    if size is None: things = used + [max(used, default=-1) + 1]
    else: things = range(size)
    return any(true_in(f[2], {**v, f[1]: a}, size) for a in things)

def depth(f):
    if f[0] in ('P', 'eq'): return 0
    if f[0] == 'not': return depth(f[1])
    if f[0] == 'and': return max(depth(f[1]), depth(f[2]))
    return 1 + depth(f[2])

def rand_closed(q, vs, r):
    """random formula of quantifier depth at most q whose free variables are among vs"""
    c = r.random()
    if q and (not vs or c < 0.45):
        x = r.choice('xyzu')
        return ('ex', x, rand_closed(q - 1, sorted(set(vs) | {x}), r))
    if c < 0.65: return ('not', rand_closed(q, vs, r))
    if c < 0.8 and q: return ('and', rand_closed(q, vs, r), rand_closed(q, vs, r))
    if c < 0.85: return ('P', r.choice(vs))
    return ('eq', r.choice(vs), r.choice(vs))

def atleast(n):
    xs = ['v%d' % i for i in range(n)]
    f = ('P', xs[0])
    for x in xs[1:]: f = ('and', f, ('P', x))
    for a, b in itertools.combinations(xs, 2): f = ('and', f, ('not', ('eq', a, b)))
    for x in reversed(xs): f = ('ex', x, f)
    return f

# J06 closed formulas of depth q do not tell q things from infinitely many
r = random.Random(123)
ok, n, trues = True, 0, 0
while n < 6000:
    f = rand_closed(4, [], r)
    q = depth(f)
    a = true_in(f, {}, None)
    ok &= all(true_in(f, {}, s) == a for s in (q, q + 1))
    n += 1; trues += a
ok &= 0 < trues < n
report('J06', ok, 'infinite list: %d seeded random closed formulas of depth q <= 4 have the same value on q, q+1 and '
       'infinitely many things, P holding of all (%d true)' % (n, trues))

# J07 the bound is sharp, and A_(q+1) separates
ok = all(true_in(atleast(q), {}, None) and true_in(atleast(q), {}, q) and not true_in(atleast(q), {}, q - 1)
         for q in range(1, 6))
report('J07', ok, 'A_q (depth q) is true on q and on infinitely many things, false on q-1, q = 1..5: q things satisfy '
       'A_1..A_q and not A_(q+1)')

# J08 the counting step of the induction, for all sizes up to 9
@lru_cache(None)
def same(m, k, used, rounds):
    """can the second player answer `rounds` more choices, `used` different things being chosen on each side"""
    if rounds == 0: return True
    if used < m or used < k:
        if used >= m or used >= k: return False
        return same(m, k, used, rounds - 1) and same(m, k, used + 1, rounds - 1)
    return same(m, k, used, rounds - 1)
ok = all(same(m, k, 0, q) == (m == k or min(m, k) >= q) for q in range(1, 7) for m in range(1, 10) for k in range(1, 10))
report('J08', ok, 'bare sets of m and k things agree for q rounds exactly if m = k or both have at least q, q = 1..6, '
       'm, k = 1..9')
