import os
import sys
from itertools import product, combinations

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nd import check

N = 0


def K(text, fn):
    global N
    N += 1
    try:
        ok = fn()
    except Exception as e:  # a failed step of a derivation lands here
        ok = False
        text += ' [%r]' % (e,)
    print('K%02d %s %s' % (N, 'PASS' if ok else 'FAIL', text))


def at(p, *t):
    return ('at', p) + t


def eq(a, b):
    return ('=', a, b)


def AND(a, b):
    return ('and', a, b)


def IMP(a, b):
    return ('imp', a, b)


def ALL(x, a):
    return ('all', x, a)


def EX(x, a):
    return ('ex', x, a)


def NOT(a):
    return ('not', a)


BOT = ('bot',)


def phi(t):
    return ('fn', 'phi', t)


def O(t):
    return at('O', t)


def T(t):
    return at('T', t)


# ---------------- R073: Dedekind, theorem 2 ----------------
TH = ALL('x', IMP(O('x'), T(phi('x'))))            # the thought of an object is a thought
PART = ALL('y', IMP(T('y'), O('y')))               # thoughts are objects of thought
INJ = ALL('x', ALL('y', IMP(AND(AND(O('x'), O('y')), eq(phi('x'), phi('y'))), eq('x', 'y'))))
NONT = EX('x', AND(O('x'), NOT(T('x'))))           # some object is no thought
MAPS = ALL('x', IMP(O('x'), O(phi('x'))))
MISS = EX('z', AND(O('z'), ALL('x', IMP(O('x'), NOT(eq(phi('x'), 'z'))))))
INF = AND(MAPS, AND(INJ, MISS))

p073 = [
    ('th', TH, 'prem', ()), ('pt', PART, 'prem', ()), ('inj', INJ, 'prem', ()), ('nt', NONT, 'prem', ()),
    ('h', O('u'), 'ass', ()),
    ('1', IMP(O('u'), T(phi('u'))), 'allE', ('th', 'u')),
    ('2', T(phi('u')), 'impE', ('1', 'h')),
    ('3', IMP(T(phi('u')), O(phi('u'))), 'allE', ('pt', phi('u'))),
    ('4', O(phi('u')), 'impE', ('3', '2')),
    ('5', IMP(O('u'), O(phi('u'))), 'impI', ('h', '4')),
    ('maps', MAPS, 'allI', ('5', 'u')),
    ('w', AND(O('c'), NOT(T('c'))), 'ass', ()),
    ('oc', O('c'), 'andE1', ('w',)), ('ntc', NOT(T('c')), 'andE2', ('w',)),
    ('h2', O('v'), 'ass', ()),
    ('e', eq(phi('v'), 'c'), 'ass', ()),
    ('6', IMP(O('v'), T(phi('v'))), 'allE', ('th', 'v')),
    ('7', T(phi('v')), 'impE', ('6', 'h2')),
    ('8', T('c'), 'eqE', ('e', '7', 'z', T('z'))),
    ('9', BOT, 'notE', ('ntc', '8')),
    ('10', NOT(eq(phi('v'), 'c')), 'notI', ('e', '9')),
    ('11', IMP(O('v'), NOT(eq(phi('v'), 'c'))), 'impI', ('h2', '10')),
    ('12', ALL('x', IMP(O('x'), NOT(eq(phi('x'), 'c')))), 'allI', ('11', 'v')),
    ('13', AND(O('c'), ALL('x', IMP(O('x'), NOT(eq(phi('x'), 'c'))))), 'andI', ('oc', '12')),
    ('14', MISS, 'exI', ('13', 'c')),
    ('miss', MISS, 'exE', ('nt', 'w', '14', 'c')),
    ('15', AND(INJ, MISS), 'andI', ('inj', 'miss')),
    ('16', INF, 'andI', ('maps', '15')),
]
K('R073 derivation: phi maps the objects one-one into themselves and misses one (%d lines)' % len(p073),
  lambda: check([TH, PART, INJ, NONT], p073, INF) > 0)


def models(d, drop=None):
    D = range(d)
    for o in product((0, 1), repeat=d):
        for t in product((0, 1), repeat=d):
            for f in product(D, repeat=d):
                ax = {
                    'th': all(t[f[x]] for x in D if o[x]),
                    'part': all(o[y] for y in D if t[y]),
                    'inj': all(x == y for x in D for y in D if o[x] and o[y] and f[x] == f[y]),
                    'nont': any(o[x] and not t[x] for x in D),
                }
                if all(v for k, v in ax.items() if k != drop):
                    yield o, t, f


K('R073 premises have no model on 1..4 things (only infinite totalities satisfy them)',
  lambda: all(next(models(d), None) is None for d in range(1, 5)))
K('R073 each of the four premises is needed: dropping any one leaves a finite model',
  lambda: all(any(next(models(d, x), None) is not None for d in range(1, 4)) for x in ('th', 'part', 'inj', 'nont')))

# page 38: a, phi a, phi phi a, ... are different.  Base and step of the induction.
BASE = ALL('a', ALL('y', IMP(AND(AND(O('a'), NOT(T('a'))), O('y')), NOT(eq('a', phi('y'))))))
pb = [
    ('th', TH, 'prem', ()),
    ('h', AND(AND(O('a'), NOT(T('a'))), O('y')), 'ass', ()),
    ('1', AND(O('a'), NOT(T('a'))), 'andE1', ('h',)), ('na', NOT(T('a')), 'andE2', ('1',)),
    ('oy', O('y'), 'andE2', ('h',)),
    ('e', eq('a', phi('y')), 'ass', ()),
    ('r', eq('a', 'a'), 'eqI', ()),
    ('sy', eq(phi('y'), 'a'), 'eqE', ('e', 'r', 'z', eq('z', 'a'))),
    ('2', IMP(O('y'), T(phi('y'))), 'allE', ('th', 'y')),
    ('3', T(phi('y')), 'impE', ('2', 'oy')),
    ('4', T('a'), 'eqE', ('sy', '3', 'z', T('z'))),
    ('5', BOT, 'notE', ('na', '4')),
    ('6', NOT(eq('a', phi('y'))), 'notI', ('e', '5')),
    ('7', IMP(AND(AND(O('a'), NOT(T('a'))), O('y')), NOT(eq('a', phi('y')))), 'impI', ('h', '6')),
    ('8', ALL('y', IMP(AND(AND(O('a'), NOT(T('a'))), O('y')), NOT(eq('a', phi('y'))))), 'allI', ('7', 'y')),
    ('9', BASE, 'allI', ('8', 'a')),
]
STEPF = ALL('x', ALL('y', IMP(AND(AND(O('x'), O('y')), NOT(eq('x', 'y'))), NOT(eq(phi('x'), phi('y'))))))
hyp = AND(AND(O('s'), O('t')), NOT(eq('s', 't')))
oo = AND(O('s'), O('t'))
ps = [
    ('inj', INJ, 'prem', ()),
    ('h', hyp, 'ass', ()),
    ('1', oo, 'andE1', ('h',)), ('ne', NOT(eq('s', 't')), 'andE2', ('h',)),
    ('e', eq(phi('s'), phi('t')), 'ass', ()),
    ('2', ALL('y', IMP(AND(AND(O('s'), O('y')), eq(phi('s'), phi('y'))), eq('s', 'y'))), 'allE', ('inj', 's')),
    ('3', IMP(AND(oo, eq(phi('s'), phi('t'))), eq('s', 't')), 'allE', ('2', 't')),
    ('4', AND(oo, eq(phi('s'), phi('t'))), 'andI', ('1', 'e')),
    ('5', eq('s', 't'), 'impE', ('3', '4')),
    ('6', BOT, 'notE', ('ne', '5')),
    ('7', NOT(eq(phi('s'), phi('t'))), 'notI', ('e', '6')),
    ('8', IMP(hyp, NOT(eq(phi('s'), phi('t')))), 'impI', ('h', '7')),
    ('9', ALL('y', IMP(AND(AND(O('s'), O('y')), NOT(eq('s', 'y'))), NOT(eq(phi('s'), phi('y'))))), 'allI', ('8', 't')),
    ('10', STEPF, 'allI', ('9', 's')),
]
K('page 38 distinct thoughts: derivation of the base (a is no value of phi)', lambda: check([TH], pb, BASE) > 0)
K('page 38 distinct thoughts: derivation of the step (different objects, different thoughts)',
  lambda: check([INJ], ps, STEPF) > 0)


# ---------------- R077: two wordings of "exactly one" ----------------
def P(t):
    return at('P', t)


def IFF(a, b):
    return AND(IMP(a, b), IMP(b, a))


A = EX('x', ALL('y', IFF(P('y'), eq('y', 'x'))))
UNI = ALL('x', ALL('y', IMP(AND(P('x'), P('y')), eq('x', 'y'))))
B = AND(EX('x', P('x')), UNI)
p077 = [
    # left to right
    ('a', A, 'ass', ()),
    ('w', ALL('y', IFF(P('y'), eq('y', 'c'))), 'ass', ()),
    ('1', IFF(P('c'), eq('c', 'c')), 'allE', ('w', 'c')),
    ('2', IMP(eq('c', 'c'), P('c')), 'andE2', ('1',)),
    ('r', eq('c', 'c'), 'eqI', ()),
    ('3', P('c'), 'impE', ('2', 'r')),
    ('4', EX('x', P('x')), 'exI', ('3', 'c')),
    ('h', AND(P('u'), P('v')), 'ass', ()),
    ('pu', P('u'), 'andE1', ('h',)), ('pv', P('v'), 'andE2', ('h',)),
    ('5', IFF(P('u'), eq('u', 'c')), 'allE', ('w', 'u')),
    ('6', IMP(P('u'), eq('u', 'c')), 'andE1', ('5',)),
    ('uc', eq('u', 'c'), 'impE', ('6', 'pu')),
    ('7', IFF(P('v'), eq('v', 'c')), 'allE', ('w', 'v')),
    ('8', IMP(P('v'), eq('v', 'c')), 'andE1', ('7',)),
    ('vc', eq('v', 'c'), 'impE', ('8', 'pv')),
    ('rv', eq('v', 'v'), 'eqI', ()),
    ('cv', eq('c', 'v'), 'eqE', ('vc', 'rv', 'z', eq('z', 'v'))),
    ('uv', eq('u', 'v'), 'eqE', ('cv', 'uc', 'z', eq('u', 'z'))),
    ('9', IMP(AND(P('u'), P('v')), eq('u', 'v')), 'impI', ('h', 'uv')),
    ('10', ALL('y', IMP(AND(P('u'), P('y')), eq('u', 'y'))), 'allI', ('9', 'v')),
    ('11', UNI, 'allI', ('10', 'u')),
    ('12', B, 'andI', ('4', '11')),
    ('13', B, 'exE', ('a', 'w', '12', 'c')),
    ('LR', IMP(A, B), 'impI', ('a', '13')),
    # right to left
    ('b', B, 'ass', ()),
    ('ex', EX('x', P('x')), 'andE1', ('b',)), ('un', UNI, 'andE2', ('b',)),
    ('d', P('d'), 'ass', ()),
    ('py', P('y'), 'ass', ()),
    ('23', ALL('y', IMP(AND(P('t'), P('y')), eq('t', 'y'))), 'allE', ('un', 't')),
    ('24', IMP(AND(P('t'), P('d')), eq('t', 'd')), 'allE', ('23', 'd')),
    ('t', P('t'), 'ass', ()),
    ('25', AND(P('t'), P('d')), 'andI', ('t', 'd')),
    ('26', eq('t', 'd'), 'impE', ('24', '25')),
    ('27', IMP(P('t'), eq('t', 'd')), 'impI', ('t', '26')),
    ('q', eq('t', 'd'), 'ass', ()),
    ('rt', eq('t', 't'), 'eqI', ()),
    ('dt', eq('d', 't'), 'eqE', ('q', 'rt', 'z', eq('z', 't'))),
    ('28', P('t'), 'eqE', ('dt', 'd', 'z', P('z'))),
    ('29', IMP(eq('t', 'd'), P('t')), 'impI', ('q', '28')),
    ('30', IFF(P('t'), eq('t', 'd')), 'andI', ('27', '29')),
    ('31', ALL('y', IFF(P('y'), eq('y', 'd'))), 'allI', ('30', 't')),
    ('32', A, 'exI', ('31', 'd')),
    ('33', A, 'exE', ('ex', 'd', '32', 'd')),
    ('RL', IMP(B, A), 'impI', ('b', '33')),
    ('end', IFF(A, B), 'andI', ('LR', 'RL')),
]
K('R077 derivation of the formula of the table, both directions (%d lines)' % len(p077),
  lambda: check([], p077, IFF(A, B)) > 0)


def subsets(s):
    s = list(s)
    return [frozenset(c) for r in range(len(s) + 1) for c in combinations(s, r)]


U = range(6)
SUB = subsets(U)


def next_after(p, q):  # page 36: some x under Q, and P(y) iff y != x and Q(y)
    return any(p == q - {x} for x in q)


def numbered():
    cls = [{s for s in SUB if not s}]
    for _ in U:
        sizes = {len(p) for p in cls[-1]}  # "P has the number n": up to equinumerosity
        cls.append({q for q in SUB if any(next_after(p, q) for p in SUB if len(p) in sizes)})
    return cls


K('R077 0, 1, ..., 6-numbered by the recursion are exactly the concepts with that many things (6 things)',
  lambda: all(c == {s for s in SUB if len(s) == k} for k, c in enumerate(numbered())))


def injections(a, b):
    a = sorted(a)
    for img in product(sorted(b), repeat=len(a)):
        if len(set(img)) == len(a):
            yield dict(zip(a, img))


# ---------------- R081 ----------------
V = subsets(range(5))
K('R081 L1 one-valued and one-one: P, Q less or plus one thing stay equinumerous (all cases, 5 things)',
  lambda: all((len(q - {x}) == len(r - {y})) == (len(q) == len(r))
              for q in V for r in V for x in q for y in r))


def structures(d):  # F one-valued, one-one, nothing followed by 0
    D = range(d)
    for f in product([None] + list(range(1, d)), repeat=d):
        vals = [v for v in f if v is not None]
        if len(vals) == len(set(vals)):
            yield D, {(a, f[a]) for a in D if f[a] is not None}


def Phi(D, F):
    closed = [P_ for P_ in subsets(D) if all(b in P_ for a, b in F if a in P_)]
    return {(m, n) for m in D for n in D if all(n in P_ for P_ in closed if m in P_)}


def lemma23():
    count = 0
    for d in range(1, 6):
        for D, F in structures(d):
            R = Phi(D, F)
            count += 1
            for a, b in F:
                for m in D:
                    if ((m, b) in R) != (m == b or (m, a) in R):
                        return False
                if (0, a) in R and (b, a) in R:
                    return False
    return count > 100


K('R081 L2 (N(b) = N(a) with b) and L3 (b not in N(a) for finite a) in all number series on 1..5 things', lemma23)


def lemma4():  # numbers 0..M with # = size; F(n,#N(n)) for n < M
    for M in range(1, 8):
        D = range(M + 1)
        F = {(n, n + 1) for n in range(M)}
        R = Phi(D, F)
        for n in range(M):
            if len({m for m in D if (m, n) in R}) != n + 1:
                return False
    return True


K('R081 L4: the number of the numbers up to n follows n (initial segments up to 7)', lemma4)


def lemma5():
    for p in V:
        for r in V:
            if r < p and next(injections(p, r), None) is not None:
                return False
            if r <= p:
                for h in injections(p, r):
                    for x in p - r:
                        rest = {h[z] for z in p - {x}}
                        if not (rest <= r - {h[x]} and r - {h[x]} < p - {x}):
                            return False
    return True


K('R081 L5: no finite concept maps one-one onto a proper part; the reduction step (all maps, 5 things)', lemma5)

K('no operation "number of" satisfying the equinumerosity principle exists on 1..5 things (2^d concepts, d+1 sizes)',
  lambda: all(len({len(s) for s in subsets(range(d))}) > d for d in range(1, 6)))


def G(a, b):
    return at('G', a, b)


ALLG = EX('n', ALL('m', G('n', 'm')))
IRR = ALL('x', NOT(G('x', 'x')))
p081 = [
    ('irr', IRR, 'prem', ()),
    ('e', ALLG, 'ass', ()),
    ('w', ALL('m', G('c', 'm')), 'ass', ()),
    ('1', G('c', 'c'), 'allE', ('w', 'c')),
    ('2', NOT(G('c', 'c')), 'allE', ('irr', 'c')),
    ('3', BOT, 'notE', ('2', '1')),
    ('4', BOT, 'exE', ('e', 'w', '3', 'c')),
    ('5', NOT(ALLG), 'notI', ('e', '4')),
]
K('R081 second clause: derivation that no number exceeds all numbers, given none exceeds itself',
  lambda: check([IRR], p081, NOT(ALLG)) > 0)

# control: the checker rejects a wrong step
bad = [('a', EX('x', P('x')), 'ass', ()), ('w', P('c'), 'ass', ()), ('1', ALL('x', P('x')), 'allI', ('w', 'c'))]


def rejected():
    try:
        check([], bad, ALL('x', P('x')))
    except AssertionError:
        return True
    return False


K('control: the checker rejects a generalisation from an assumed instance', rejected)
