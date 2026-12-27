"""Checks for the item: R251-R253.  A small proof checker (natural deduction) and a finite model."""
import itertools

# formulas: ('A',t) ('e',s,t) ('=',s,t) ('not',F) ('and'|'or'|'imp'|'iff',F,G) ('all'|'ex',v,F)
A = lambda t: ('A', t)
E = lambda s, t: ('e', s, t)
Q = lambda s, t: ('=', s, t)
N = lambda f: ('not', f)
AND = lambda f, g: ('and', f, g)
OR = lambda f, g: ('or', f, g)
IMP = lambda f, g: ('imp', f, g)
IFF = lambda f, g: ('iff', f, g)
ALL = lambda v, f: ('all', v, f)
EX = lambda v, f: ('ex', v, f)
CON = ('not', 'and', 'or', 'imp', 'iff')


def free(f):
    if f[0] in ('all', 'ex'):
        return free(f[2]) - {f[1]}
    if f[0] in CON:
        return set().union(*[free(g) for g in f[1:]])
    return set(f[1:])


def bound(f):
    if f[0] in ('all', 'ex'):
        return bound(f[2]) | {f[1]}
    if f[0] in CON:
        return set().union(*[bound(g) for g in f[1:]])
    return set()


def sub(f, v, t):
    if f[0] in ('all', 'ex'):
        if f[1] == v:
            return f
        assert not (f[1] == t and v in free(f[2])), 'capture'
        return (f[0], f[1], sub(f[2], v, t))
    if f[0] in CON:
        return (f[0],) + tuple(sub(g, v, t) for g in f[1:])
    return (f[0],) + tuple(t if x == v else x for x in f[1:])


def atoms(f, out):
    if f[0] in CON:
        for g in f[1:]:
            atoms(g, out)
    else:
        out.add(f)


def val(f, m):
    k = f[0]
    if k == 'not':
        return not val(f[1], m)
    if k == 'and':
        return val(f[1], m) and val(f[2], m)
    if k == 'or':
        return val(f[1], m) or val(f[2], m)
    if k == 'imp':
        return (not val(f[1], m)) or val(f[2], m)
    if k == 'iff':
        return val(f[1], m) == val(f[2], m)
    return m[f]


def consequence(prem, concl):
    at = set()
    for f in prem + [concl]:
        atoms(f, at)
    at = list(at)
    assert len(at) <= 16
    for bits in itertools.product((False, True), repeat=len(at)):
        m = dict(zip(at, bits))
        if all(val(p, m) for p in prem) and not val(concl, m):
            return False
    return True


def check(axioms, steps, goal):
    """steps: (label, rule, args...).  Returns number of steps; raises on a bad step."""
    ln, dep, born, used = {}, {}, {}, set()
    for f in axioms.values():
        assert not free(f)
        used |= bound(f)
    fixed, witness = {}, {}
    for i, st in enumerate(steps):
        lab, rule, a = st[0], st[1], st[2:]
        d = set()
        if rule == 'ax':
            f = axioms[a[0]]
        elif rule == 'assume':
            f = a[0]
            d = {lab}
        elif rule == 'fix':            # a new arbitrary thing
            assert a[0] not in used and a[0] not in fixed and a[0] not in witness
            fixed[a[0]] = i
            continue
        elif rule == 'taut':
            f, refs = a
            assert consequence([ln[r] for r in refs], f), 'not a consequence: ' + lab
            for r in refs:
                d |= dep[r]
        elif rule == 'inst':
            r, t = a
            assert ln[r][0] == 'all' and t not in bound(ln[r][2])
            assert t in fixed or t in witness
            f = sub(ln[r][2], ln[r][1], t)
            d = dep[r]
        elif rule == 'exE':            # name a witness, a new constant
            r, c = a
            assert ln[r][0] == 'ex' and c not in used and c not in fixed and c not in witness
            witness[c] = i
            f = sub(ln[r][2], ln[r][1], c)
            d = dep[r]
        elif rule == 'exI':
            r, f, t = a
            assert f[0] == 'ex' and sub(f[2], f[1], t) == ln[r]
            d = dep[r]
        elif rule == 'impI':
            h, r = a
            assert steps and h in ln and dep[h] == {h}
            f = IMP(ln[h], ln[r])
            d = dep[r] - {h}
        elif rule == 'gen':
            r, c, v = a
            assert c in fixed and all(c not in free(ln[h]) for h in dep[r])
            late = {w for w, j in witness.items() if j > fixed[c]}
            assert not (free(ln[r]) & late), 'depends on a witness'
            assert v not in free(ln[r]) and v not in bound(ln[r])
            f = ALL(v, sub(ln[r], c, v))
            d = dep[r]
        else:
            raise ValueError(rule)
        ln[lab], dep[lab] = f, set(d)
    last = steps[-1][0]
    assert ln[last] == goal, 'goal not reached'
    assert not dep[last] and not free(goal), 'open assumption or witness'
    return len(steps)


# ---------- the axioms of group I as page 108 has them ----------
AX = {
    'typ': ALL('u', ALL('v', IMP(E('u', 'v'), AND(A('u'), A('v'))))),            # 108 r22 at the bracket
    'nul': EX('o', AND(A('o'), ALL('y', IMP(A('y'), N(E('y', 'o')))))),          # 108 r24, 1)
    'adj': ALL('g', ALL('h', IMP(AND(A('g'), A('h')),                            # 108 r26, 2) a+(b); the
                                 EX('k', AND(A('k'), ALL('z', IFF(E('z', 'k'),   # defining formula is the
                                        OR(E('z', 'g'), Q('z', 'h'))))))))),     # reader's, from the name
    'ref': ALL('r', IMP(A('r'), Q('r', 'r'))),                                   # 108 r21
    'euc': ALL('p', ALL('q', ALL('s', IMP(AND(Q('p', 'q'), Q('p', 's')), Q('q', 's'))))),
    'ext': ALL('m', ALL('n', IMP(AND(A('m'), A('n')),                            # 108 r23
                                 IFF(Q('m', 'n'), ALL('w', IFF(E('w', 'm'), E('w', 'n'))))))),
}

unit_body = lambda c, a: AND(A(c), ALL('x', IFF(E('x', c), Q('x', a))))
UNIT = ALL('a', IMP(A('a'), EX('c', unit_body('c', 'a'))))

S_UNIT = [
    ('T', 'ax', 'typ'), ('Z', 'ax', 'nul'), ('J', 'ax', 'adj'),
    ('z', 'exE', 'Z', 'O'),
    ('fa', 'fix', 'a0'),
    ('H', 'assume', A('a0')),
    ('j1', 'inst', 'J', 'O'), ('j2', 'inst', 'j1', 'a0'),
    ('zA', 'taut', A('O'), ['z']),
    ('j3', 'taut', EX('k', AND(A('k'), ALL('z', IFF(E('z', 'k'), OR(E('z', 'O'), Q('z', 'a0')))))), ['j2', 'zA', 'H']),
    ('j4', 'exE', 'j3', 'K'),
    ('fx', 'fix', 'x0'),
    ('t1', 'inst', 'T', 'x0'), ('t2', 'inst', 't1', 'O'),
    ('z2', 'taut', ALL('y', IMP(A('y'), N(E('y', 'O')))), ['z']),
    ('z3', 'inst', 'z2', 'x0'),
    ('k1', 'taut', ALL('z', IFF(E('z', 'K'), OR(E('z', 'O'), Q('z', 'a0')))), ['j4']),
    ('k2', 'inst', 'k1', 'x0'),
    ('k3', 'taut', IFF(E('x0', 'K'), Q('x0', 'a0')), ['k2', 't2', 'z3']),
    ('k4', 'gen', 'k3', 'x0', 'x'),
    ('k5', 'taut', unit_body('K', 'a0'), ['j4', 'k4']),
    ('k6', 'exI', 'k5', EX('c', unit_body('c', 'a0')), 'K'),
    ('i', 'impI', 'H', 'k6'),
    ('g', 'gen', 'i', 'a0', 'a'),
]

same = lambda c, a: ALL('x', IFF(E('x', c), Q('x', a)))
UNIQ = ALL('a', ALL('c', ALL('d', IMP(AND(AND(A('c'), A('d')), AND(same('c', 'a'), same('d', 'a'))), Q('c', 'd')))))
S_UNIQ = [
    ('X', 'ax', 'ext'),
    ('fa', 'fix', 'a0'), ('fc', 'fix', 'c0'), ('fd', 'fix', 'd0'),
    ('H', 'assume', AND(AND(A('c0'), A('d0')), AND(same('c0', 'a0'), same('d0', 'a0')))),
    ('h1', 'taut', same('c0', 'a0'), ['H']), ('h2', 'taut', same('d0', 'a0'), ['H']),
    ('fw', 'fix', 'w0'),
    ('p1', 'inst', 'h1', 'w0'), ('p2', 'inst', 'h2', 'w0'),
    ('p3', 'taut', IFF(E('w0', 'c0'), E('w0', 'd0')), ['p1', 'p2']),
    ('p4', 'gen', 'p3', 'w0', 'w'),
    ('x1', 'inst', 'X', 'c0'), ('x2', 'inst', 'x1', 'd0'),
    ('x3', 'taut', Q('c0', 'd0'), ['x2', 'H', 'p4']),
    ('i', 'impI', 'H', 'x3'),
    ('g1', 'gen', 'i', 'd0', 'd'), ('g2', 'gen', 'g1', 'c0', 'c'), ('g3', 'gen', 'g2', 'a0', 'a'),
]

coll = lambda a, b: ALL('s', IFF(E(a, 's'), E(b, 's')))
BACK = ALL('a', ALL('b', IMP(AND(AND(A('a'), A('b')), coll('a', 'b')), Q('a', 'b'))))
AX2 = dict(AX, unit=UNIT)          # UNIT is what S_UNIT derives
S_BACK = [
    ('U', 'ax', 'unit'), ('R', 'ax', 'ref'), ('Eu', 'ax', 'euc'),
    ('fa', 'fix', 'a0'), ('fb', 'fix', 'b0'),
    ('H', 'assume', AND(AND(A('a0'), A('b0')), coll('a0', 'b0'))),
    ('u1', 'inst', 'U', 'a0'),
    ('u2', 'taut', EX('c', unit_body('c', 'a0')), ['u1', 'H']),
    ('u3', 'exE', 'u2', 'C'),
    ('u4', 'taut', same('C', 'a0'), ['u3']),
    ('ua', 'inst', 'u4', 'a0'), ('ub', 'inst', 'u4', 'b0'),
    ('ra', 'inst', 'R', 'a0'), ('rb', 'inst', 'R', 'b0'),
    ('c1', 'taut', coll('a0', 'b0'), ['H']),
    ('c2', 'inst', 'c1', 'C'),
    ('c3', 'taut', Q('b0', 'a0'), ['c2', 'ua', 'ub', 'ra', 'H']),
    ('e1', 'inst', 'Eu', 'b0'), ('e2', 'inst', 'e1', 'a0'), ('e3', 'inst', 'e2', 'b0'),
    ('e4', 'taut', Q('a0', 'b0'), ['e3', 'c3', 'rb', 'H']),
    ('i', 'impI', 'H', 'e4'),
    ('g1', 'gen', 'i', 'b0', 'b'), ('g2', 'gen', 'g1', 'a0', 'a'),
]


def report(k, ok, text):
    print(k, 'PASS' if ok else 'FAIL', text)


def run(k, ax, steps, goal, text):
    try:
        n = check(ax, steps, goal)
        report(k, True, f'{text} ({n} steps)')
    except (AssertionError, KeyError) as e:
        report(k, False, f'{text}: {e!r}')


run('K01', AX, S_UNIT, UNIT, '(a) exists, from typing, 1) and 2)')
run('K02', AX, S_UNIQ, UNIQ, 'only one thing has a as sole element, from 108 r23')
run('K03', AX2, S_BACK, BACK, 'r22 right to left follows from unit sets and r21')

# K04: the checker refuses wrong steps
bad = 0
trials = [
    [s if s[0] != 'k3' else ('k3', 'taut', IFF(E('x0', 'K'), Q('x0', 'a0')), ['k2', 't2']) for s in S_UNIT],
    S_UNIT[:-2] + [('g', 'gen', 'k6', 'a0', 'a')],
    S_UNIT[:-1],
]
for t in trials:
    try:
        check(AX, t, UNIT)
    except (AssertionError, KeyError):
        bad += 1
report('K04', bad == 3, f'checker rejects {bad} of 3 corrupted derivations')


# K05: without 1) the corollary does not follow: things p, q with elements(p)={p}, elements(q)={p,q}
def holds(f, ext, env):
    k = f[0]
    if k == 'all':
        return all(holds(f[2], ext, dict(env, **{f[1]: d})) for d in ext)
    if k == 'ex':
        return any(holds(f[2], ext, dict(env, **{f[1]: d})) for d in ext)
    if k == 'A':
        return True
    if k == 'e':
        return env[f[1]] in ext[env[f[2]]]
    if k == '=':
        return env[f[1]] == env[f[2]]
    if k == 'not':
        return not holds(f[1], ext, env)
    a, b = holds(f[1], ext, env), holds(f[2], ext, env)
    return {'and': a and b, 'or': a or b, 'imp': (not a) or b, 'iff': a == b}[k]


M = {'p': {'p'}, 'q': {'p', 'q'}}
r22 = ALL('a', ALL('b', IFF(Q('a', 'b'), coll('a', 'b'))))
kept = all(holds(AX[n], M, {}) for n in ('typ', 'adj', 'ref', 'euc', 'ext')) and holds(r22, M, {})
report('K05', kept and not holds(AX['nul'], M, {}) and not holds(UNIT, M, {}),
       'two-thing model: typing, r21, r22, r23, 2) true; 1) false; (q) does not exist')
