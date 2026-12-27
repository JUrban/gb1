"""Checks for R289 (p. 123, r12-r13). Formulas are tuples; own evaluator, standard library only."""
import itertools, random

def R(n, *a): return ('atom', n, a)
def Eq(x, y): return ('eq', x, y)
def N(f): return ('not', f)
def And(f, g): return ('and', f, g)
def Or(f, g): return ('or', f, g)
def Imp(f, g): return ('imp', f, g)
def Iff(f, g): return ('iff', f, g)
def All(x, f): return ('all', x, f)
def Ex(x, f): return ('ex', x, f)

OPS = {'and': lambda a, b: a and b, 'or': lambda a, b: a or b,
       'imp': lambda a, b: (not a) or b, 'iff': lambda a, b: a == b}

def ev(f, d, I, v):
    t = f[0]
    if t == 'atom': return tuple(v[x] for x in f[2]) in I[f[1]]
    if t == 'eq': return v[f[1]] == v[f[2]]
    if t == 'not': return not ev(f[1], d, I, v)
    if t in OPS: return OPS[t](ev(f[1], d, I, v), ev(f[2], d, I, v))
    q = all if t == 'all' else any
    return q(ev(f[2], d, I, {**v, f[1]: a}) for a in range(d))

def sub(f, m):
    t = f[0]
    if t == 'atom': return ('atom', m[f[1]], f[2])
    if t == 'eq': return f
    if t == 'not': return N(sub(f[1], m))
    if t in OPS: return (t, sub(f[1], m), sub(f[2], m))
    return (t, f[1], sub(f[2], m))

def preds(f):
    if f[0] == 'atom': return {f[1]}
    if f[0] == 'eq': return set()
    if f[0] == 'not': return preds(f[1])
    if f[0] in OPS: return preds(f[1]) | preds(f[2])
    return preds(f[2])

def free(f):
    if f[0] == 'atom': return set(f[2])
    if f[0] == 'eq': return {f[1], f[2]}
    if f[0] == 'not': return free(f[1])
    if f[0] in OPS: return free(f[1]) | free(f[2])
    return free(f[2]) - {f[1]}

def conj(fs):
    out = fs[0]
    for g in fs[1:]: out = And(out, g)
    return out

def rels(d, k):
    t = list(itertools.product(range(d), repeat=k))
    for m in range(1 << len(t)):
        yield frozenset(x for i, x in enumerate(t) if m >> i & 1)

def interps(d, sig):
    names = sorted(sig)
    for c in itertools.product(*[list(rels(d, sig[n])) for n in names]):
        yield dict(zip(names, c))

L = lambda a, b: R('<', a, b)
irr = All('x', N(L('x', 'x')))
tra = All('x', All('y', All('z', Imp(And(L('x', 'y'), L('y', 'z')), L('x', 'z')))))
ser = All('x', Ex('y', L('x', 'y')))
one = All('x', All('y', All('z', Imp(And(L('x', 'y'), L('x', 'z')), Eq('y', 'z')))))
inj = All('x', All('y', All('z', Imp(And(L('x', 'z'), L('y', 'z')), Eq('x', 'y')))))
first = Ex('x', And(R('Z', 'x'), All('y', N(L('y', 'x')))))

# independent description of the models, written directly on the sets
def m_irr(d, S): return all((a, a) not in S for a in range(d))
def m_tra(d, S): return all((a, c) in S for a, b in S for b2, c in S if b == b2)
def m_ser(d, S): return {a for a, b in S} == set(range(d))
def m_one(d, S): return len({a for a, b in S}) == len(S)
def m_inj(d, S): return len({b for a, b in S}) == len(S)

SYSTEMS = [
    ('order', [irr, tra], {'<': 2}, lambda d, I: m_irr(d, I['<']) and m_tra(d, I['<'])),
    ('order, no last', [irr, tra, ser], {'<': 2},
     lambda d, I: m_irr(d, I['<']) and m_tra(d, I['<']) and m_ser(d, I['<'])),
    ('one-to-one function', [one, inj, ser], {'<': 2},
     lambda d, I: m_one(d, I['<']) and m_inj(d, I['<']) and m_ser(d, I['<'])),
    ('two basic predicates', [one, first], {'<': 2, 'Z': 1},
     lambda d, I: m_one(d, I['<']) and any((a,) in I['Z'] and all((b, a) not in I['<'] for b in range(d))
                                           for a in range(d))),
]
NEW = {'<': 'P', 'Z': 'Q'}

def report(k, ok, text):
    print('K%02d %s %s' % (k, 'PASS' if ok else 'FAIL', text))

def k01():
    ok = True
    for _, ax, sig, _m in SYSTEMS:
        F = conj([sub(a, NEW) for a in ax])
        ok &= preds(F) == {NEW[n] for n in sig} and not free(F)
    report(1, ok, 'F (conjunction with variables put for basic predicates) has free predicate signs exactly those, no free individual variable; 4 systems')

def k02():
    ok, n = True, 0
    for _, ax, sig, model in SYSTEMS:
        F = conj([sub(a, NEW) for a in ax])
        for d in (1, 2, 3):
            for I in interps(d, sig):
                J = {NEW[k]: s for k, s in I.items()}
                ok &= ev(F, d, J, {}) == model(d, I)
                n += 1
    report(2, ok, 'F(S) true exactly if (D,S) is a model (models described directly on sets), domains 1-3, %d interpretations' % n)

def rnd(depth, rng):
    V = 'xyz'
    if depth == 0 or rng.random() < 0.25:
        c = rng.randrange(3)
        if c == 0: return R('<', rng.choice(V), rng.choice(V))
        if c == 1: return R('Z', rng.choice(V))
        return Eq(rng.choice(V), rng.choice(V))
    c = rng.randrange(7)
    if c == 0: return N(rnd(depth - 1, rng))
    if c <= 4: return (['and', 'or', 'imp', 'iff'][c - 1], rnd(depth - 1, rng), rnd(depth - 1, rng))
    return (['all', 'ex'][c - 5], rng.choice(V), rnd(depth - 1, rng))

def k03():
    rng = random.Random(123)
    ok, n = True, 0
    for _ in range(600):
        A = rnd(4, rng)
        B = sub(A, NEW)
        d = rng.choice((1, 2))
        for I in interps(d, {'<': 2, 'Z': 1}):
            J = {NEW[k]: s for k, s in I.items()}
            for vals in itertools.product(range(d), repeat=3):
                v = dict(zip('xyz', vals))
                ok &= ev(A, d, I, v) == ev(B, d, J, v)
                n += 1
    report(3, ok, 'lemma value(A[R/P]) = value(A in (D,R)) on 600 seeded random formulas, domains 1-2, %d evaluations (sample)' % n)

def k04():
    rng = random.Random(7)
    ok, n = True, 0
    for _ in range(600):
        A = rnd(3, rng)
        C = A
        for x in sorted(free(A)): C = All(x, C)
        for d in (1, 2):
            for I in interps(d, {'<': 2, 'Z': 1}):
                every = all(ev(A, d, I, dict(zip('xyz', t))) for t in itertools.product(range(d), repeat=3))
                ok &= every == ev(C, d, I, {})
                n += 1
    report(4, ok, 'an axiom with free individual variables holds for all values iff its closure holds; %d cases (sample)' % n)

def atleast(n):
    xs = ['x%d' % i for i in range(n)]
    parts = [R('P', x) for x in xs] + [N(Eq(a, b)) for a, b in itertools.combinations(xs, 2)]
    f = conj(parts)
    for x in reversed(xs): f = Ex(x, f)
    return f

def k05():
    ok = True
    for d in range(1, 5):
        for I in interps(d, {'P': 1}):
            for n in range(1, 5):
                ok &= ev(atleast(n), d, I, {}) == (len(I['P']) >= n)
    report(5, ok, 'A_n says "at least n things have P", n=1..4, domains 1-4')

def wins(m, k, pairs, rounds):
    """duplicator wins the game on two bare sets (P = everything) of m and k things"""
    if rounds == 0: return True
    def partial_iso(p): return all((a == c) == (b == e) for a, b in p for c, e in p)
    for side in (0, 1):
        for s in range((m, k)[side]):
            answers = range((k, m)[side])
            if not any(partial_iso(q) and wins(m, k, q, rounds - 1)
                       for r in answers for q in [pairs + (((s, r) if side == 0 else (r, s)),)]):
                return False
    return True

def k06():
    ok = True
    for q in (1, 2, 3, 4):
        for big in (q + 1, q + 3):
            ok &= wins(q, big, (), q) and not wins(q, big, (), q + 1)
    report(6, ok, 'q things and more than q things (all with P) agree for quantifier rank q and not for q+1, q=1..4')

for k in (k01, k02, k03, k04, k05, k06):
    k()
