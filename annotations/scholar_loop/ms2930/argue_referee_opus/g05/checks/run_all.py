"""Referee's checks for g05 (p. 88).  None of the first reader's code is used.
An arrangement is a dict letter -> Fraction; one more letter goes on a used point, on a midpoint, below or above all.
Formulas: ('p', name, args) ('n',f) ('a',f,g) ('o',f,g) ('i',f,g) ('A',x,f) ('E',x,f); 'R' is the fixed relation."""
import itertools, random
from fractions import Fraction as Q

def spots(s):
    v = sorted(set(s.values()))
    if not v: return [Q(0)]
    return v + [(p + q) / 2 for p, q in zip(v, v[1:])] + [v[0] - 1, v[-1] + 1]
def val(f, s, sp=spots):
    t = f[0]
    if t == 'p':
        assert f[1] == 'R'; return s[f[2][0]] < s[f[2][1]]
    if t == 'n': return not val(f[1], s, sp)
    if t == 'a': return val(f[1], s, sp) and val(f[2], s, sp)
    if t == 'o': return val(f[1], s, sp) or val(f[2], s, sp)
    if t == 'i': return (not val(f[1], s, sp)) or val(f[2], s, sp)
    r = {k: v for k, v in s.items() if k != f[1]}
    g = (val(f[2], {**r, f[1]: p}, sp) for p in sp(r))
    return all(g) if t == 'A' else any(g)
def ranks(L):                                         # all weak orders of L, straight from the definition
    for t in itertools.product(range(len(L)), repeat=len(L)):
        if set(t) == set(range(len(set(t)))): yield {c: Q(i) for c, i in zip(L, t)}
def canon(s):
    v = sorted(set(s.values())); return tuple(sorted((k, v.index(x)) for k, x in s.items()))
def free(f):
    if f[0] == 'p': return set(f[2])
    if f[0] in 'AE': return free(f[2]) - {f[1]}
    return set().union(*map(free, f[1:]))
def sub(f, m):                                        # letters by letters; bound names are never in m or its values here
    if f[0] == 'p': return ('p', f[1], tuple(m.get(x, x) for x in f[2]))
    if f[0] in 'AE': return (f[0], f[1], sub(f[2], {k: v for k, v in m.items() if k != f[1]}))
    return (f[0],) + tuple(sub(x, m) for x in f[1:])
N = [0]
def new(p):
    N[0] += 1; return f"{p}{N[0]}"
def fresh(f):                                         # rename every bound letter to a new one
    if f[0] == 'p': return f
    if f[0] in 'AE':
        z = new('z'); return (f[0], z, fresh(sub(f[2], {f[1]: z})))
    return (f[0],) + tuple(map(fresh, f[1:]))
def put(f, r):                                        # replace formula variables: r[name] = (argument letters, body)
    if f[0] == 'p':
        if f[1] not in r: return f
        a, b = r[f[1]]; b = fresh(b); t = [new('t') for _ in a]
        return sub(sub(b, dict(zip(a, t))), dict(zip(t, f[2])))
    if f[0] in 'AE': return (f[0], f[1], put(f[2], r))
    return (f[0],) + tuple(put(x, r) for x in f[1:])
def true(f): return all(val(f, s) for s in ranks(sorted(free(f))))
R = lambda x, y: ('p', 'R', (x, y))
def rnd(g, d, L, names=(('R', 2),), q=2):
    if d == 0:
        n, k = g.choice(names); return ('p', n, tuple(g.choice(L) for _ in range(k)))
    u = g.random()
    if q and u < .45:
        z = new('z'); return (g.choice('AE'), z, rnd(g, d - 1, L + [z, z], names, q - 1))
    if u < .6: return ('n', rnd(g, d - 1, L, names, q))
    return (g.choice('aoi'), rnd(g, d - 1, L, names, q), rnd(g, d - 1, L, names, q))

IRR = ('A', 'x', ('n', R('x', 'x')))
TR = ('A', 'x', ('A', 'y', ('A', 'z', ('i', ('a', R('x', 'y'), R('y', 'z')), R('x', 'z')))))
SER = ('A', 'x', ('E', 'y', R('x', 'y')))
CON = ('E', 'x', ('A', 'y', ('n', R('x', 'y'))))
F = ('i', ('a', IRR, TR), CON)

def J01():
    return [val(x, {}) for x in (IRR, TR, SER, CON, F)] == [True] * 3 + [False] * 2, "S14: premises true, consequent and F false at the empty arrangement (own evaluator)"
def J02():
    n = 0
    for k in range(1, 6):
        L = 'abcde'[:k]
        for s in ranks(L):
            up = [{**s, 'q': p} for p in spots(s)]
            for r in range(k):                        # all proper sub-lists
                for V in itertools.combinations(L, r):
                    c = {x: s[x] for x in V}; n += 1
                    if {canon({x: t[x] for x in V + ('q',)}) for t in up} != {canon({**c, 'q': p}) for p in spots(c)}: return False, str(s)
    return True, f"S7: exhaustive for up to five letters, {n} pairs of arrangement and sub-list"
def J03():
    n = 0; at = [('p', 'R', t) for t in itertools.product('abxy', repeat=2)]; lit = at + [('n', f) for f in at]
    big = [s for s in ranks('abc')] + [{'a': Q(0), 'b': Q(2), 'c': Q(1), 'd': Q(3), 'e': Q(-1)}, {'a': Q(1), 'b': Q(1), 'c': Q(1), 'd': Q(0), 'e': Q(2)}]
    small = [s for s in ranks('ab')]
    for q1, q2 in itertools.product('AE', repeat=2):
        for f, h in itertools.combinations(lit, 2):
            for j in 'ao':
                w = (q1, 'x', (q2, 'y', (j, f, h))); T = {canon(s): val(w, s) for s in small}
                for s in big:
                    n += 1
                    if val(w, s) != T[canon({k: s[k] for k in 'ab'})]: return False, str(w)
    return True, f"S8: every two-quantifier formula with a two-literal matrix over a, b, x, y: letters left out do not matter ({n} cases)"
def J04():
    g = random.Random(1); n = 0
    for _ in range(1500):
        f = rnd(g, 4, ['a', 'b', 'c'])
        for s in ranks('abc'):
            if s['a'] == s['b']:
                n += 1
                if len({val(sub(f, m), s) for m in ({}, {'a': 'b'}, {'b': 'a'}, {'a': 'b', 'b': 'a'})}) > 1: return False, str(f)
    return True, f"S9: a for b, b for a and both at once, in formulas that contain BOTH letters ({n} cases; K05 has only one of the two)"
def J05():
    g = random.Random(2); n = 0
    for _ in range(1200):
        b = rnd(g, 3, ['u', 'u', 'a', 'b'])           # A(u) := b, with a itself among the parameters
        inst = sub(b, {'u': 'a'})
        for f in (('i', ('A', 'u', b), inst), ('i', inst, ('E', 'u', b))):
            n += 1
            if not true(f): return False, str(f)
    return True, f"S10: both quantifier axioms when a also occurs in the formula put for A ({n} instances; K06 leaves this case out)"
def J06():
    C = ('i', ('p', 'A', ('a',)), ('p', 'A', ('a',)))
    r = {'A': (('u',), R('u', 'a'))}
    commute = put(sub(C, {'a': 'b'}), r) == sub(put(C, r), {'a': 'b'})
    D = ('n', ('p', 'A', ('a',))); one = true(put(D, r)); two = true(put(sub(D, {'a': 'b'}), r))
    # repair: name the a inside the replacement a*, substitute there, name it back
    r1 = {'A': (('u',), R('u', 'a*'))}
    ok = put(sub(C, {'a': 'b'}), r1) == sub(put(C, r1), {'a': 'b'}) and sub(put(sub(C, {'a': 'b'}), r1), {'a*': 'a'}) == put(sub(C, {'a': 'b'}), r)
    return (not commute) and one and (not two) and ok, "S12: for A(u):=R(u,a), 'b for a, then replace' is not 'replace, then b for a' (not A(a): true everywhere, not A(b): not), so S9 alone is not enough; a fresh letter mends it"
def J07():
    g = random.Random(3); n = 0
    for _ in range(1500):
        f = rnd(g, 4, ['a', 'b'])
        for s in ranks('ab'):
            n += 1
            if val(f, s) != val(fresh(f), s): return False, str(f)
    return True, f"renaming of bound letters (rule of p. 59, no case of its own in S10-S13) keeps every value ({n} cases)"

NAMES = (('A', 1), ('B', 1), ('C', 2), ('P', 0))
def derive(g):
    """a pool of formulas really derived in the calculus, with formula variables; returns [(formula, rule)]"""
    A = lambda *x: ('p', 'A', x)
    P, B1 = ('p', 'P', ()), ('p', 'B', ('a',))
    im = lambda x, y: ('i', x, y)
    pool = [(im(('A', 'x', A('x')), A('a')), 'ax'), (im(A('a'), ('E', 'x', A('x'))), 'ax'), (im(A('a'), A('a')), 'ax'),
            (('o', ('p', 'C', ('a', 'b')), ('n', ('p', 'C', ('a', 'b')))), 'ax'), (im(('a', P, B1), B1), 'ax'), (im(B1, im(P, B1)), 'ax')]
    size = lambda f: 1 if f[0] == 'p' else (size(f[2]) + 1 if f[0] in 'AE' else 1 + sum(map(size, f[1:])))
    for _ in range(60):
        f, _r = g.choice(pool); k = g.choice(['ind', 'var', 'all', 'ex', 'mp', 'chain', 'bound']); h = None
        if k == 'ind': h = sub(f, {g.choice('ab'): g.choice('ab')})
        if k == 'var':
            v, ar = g.choice(NAMES); us = tuple('uv'[:ar]); h = put(f, {v: (us, rnd(g, g.choice((0, 1)), list(us) * 2 + ['a', 'b'], NAMES, 1))})
        if k == 'all' and f[0] == 'i':
            c = g.choice('ab')
            if c not in free(f[1]): z = new('z'); h = im(f[1], ('A', z, sub(f[2], {c: z})))
        if k == 'ex' and f[0] == 'i':
            c = g.choice('ab')
            if c not in free(f[2]): z = new('z'); h = im(('E', z, sub(f[1], {c: z})), f[2])
        if k == 'mp':
            c = [e for e, _ in pool if e[0] == 'i' and e[1] == f]
            if c: h = g.choice(c)[2]
            else:                                     # f, f -> (P -> f) (identity), hence P -> f
                h = im(P, f)
        if k == 'chain' and f[0] == 'i':
            c = [e for e, _ in pool if e[0] == 'i' and e[1] == f[2] and e != f]
            if c: h = im(f[1], g.choice(c)[2])
        if k == 'bound': h = fresh(f)
        if h and size(h) < 16: pool.append((h, k))
    return pool
def J08():
    g = random.Random(4); n = 0; seen = {}
    for _ in range(60):
        for f, k in derive(g)[6:]:
            r = {v: (tuple('uv'[:ar]), rnd(g, 1, list('uv'[:ar]) * 2 + ['a', 'b'], q=1)) for v, ar in NAMES}
            n += 1; seen[k] = seen.get(k, 0) + 1
            if not true(put(f, r)): return False, f"{k} {f}"
    return min(seen.get(k, 0) for k in ('ind', 'var', 'all', 'ex', 'mp', 'chain', 'bound')) > 0, f"S13: formulas really derived (rules used {seen}) are true at every arrangement after a random replacement that may contain a, b"
def J09():
    def m(f, d, rel, s=None):
        s = s or {}; t = f[0]
        if t == 'p': return (s[f[2][0]], s[f[2][1]]) in rel
        if t == 'n': return not m(f[1], d, rel, s)
        if t == 'a': return m(f[1], d, rel, s) and m(f[2], d, rel, s)
        if t == 'i': return (not m(f[1], d, rel, s)) or m(f[2], d, rel, s)
        g = (m(f[2], d, rel, {**s, f[1]: i}) for i in range(d)); return all(g) if t == 'A' else any(g)
    bad = {'F': 0, 'eq': 0, 'noTR': 0, 'noIRR': 0}
    for d in (1, 2, 3):
        P = list(itertools.product(range(d), repeat=2))
        for b in range(2 ** len(P)):
            rel = {p for i, p in enumerate(P) if b >> i & 1}
            i, t, s, c = (m(x, d, rel) for x in (IRR, TR, SER, CON))
            bad['F'] += i and t and not c; bad['eq'] += ((not (i and t)) or c) != (not (i and t and s))
            bad['noTR'] += i and not c; bad['noIRR'] += t and not c
    return bad['F'] == bad['eq'] == 0 and bad['noTR'] > 0 and bad['noIRR'] > 0, f"S5 and pp. 86-87 on all relations over 1..3 things: F and the equivalence hold, and neither premise can be dropped"
def J10():
    nosame = lambda s: [p for p in spots(s) if p not in s.values()] or [Q(0)]
    inst = ('i', ('a', ('n', R('a', 'a')), ('n', R('a', 'a'))), ('E', 'x', ('a', ('n', R('x', 'a')), ('n', R('a', 'x')))))
    return val(inst, {'a': Q(0)}) and not val(inst, {'a': Q(0)}, nosame), "S6/S10: if a new letter could not share a place, A(a)->(Ex)A(x) would fail; the 'on a place' clause is needed"

if __name__ == "__main__":
    for i in range(1, 11):
        r, w = globals()[f"J{i:02d}"](); print(f"J{i:02d} {'PASS' if r else 'FAIL'} {w}")
