"""Proof trees of the calculus of pages 86-90, and the reduction described there.
Terms: ('v',x) ('0',) ('s',t) ('d',t) ('f',name,(args)).  Formulas: ('eq',t,u) ('Z',t) ('A',name,(args)) ('not',F) ('imp'|'and'|'or',F,G)."""
import random
O = ('0',)
def num(n):
    t = O
    for _ in range(n): t = ('s', t)
    return t
def isnum(t):
    while t[0] == 's': t = t[1]
    return t == O
def val(t):
    n = 0
    while t[0] == 's': t = t[1]; n += 1
    return n
V = lambda x: ('v', x)
imp = lambda a, b: ('imp', a, b)
eq = lambda a, b: ('eq', a, b)
neg = lambda a: ('not', a)
def P(n, *a): return ('A', n, tuple(a))
LOG = ('not', 'imp', 'and', 'or')

def st(t, vm):
    k = t[0]
    if k == 'v': return vm.get(t[1], t)
    if k == '0': return t
    if k == 'f': return ('f', t[1], tuple(st(u, vm) for u in t[2]))
    return (k, st(t[1], vm))
def sf(F, vm, fm):
    """simultaneous substitution; fm: A -> (nominal variables, formula)"""
    k = F[0]
    if k in LOG: return (k,) + tuple(sf(G, vm, fm) for G in F[1:])
    if k == 'A':
        args = tuple(st(t, vm) for t in F[2])
        if F[1] in fm:
            ps, G = fm[F[1]]
            return sf(G, dict(zip(ps, args)), {})
        return ('A', F[1], args)
    return (k,) + tuple(st(t, vm) for t in F[1:])
def tv(t):
    if t[0] == 'v': return {t[1]}
    if t[0] == 'f': return set().union(set(), *[tv(u) for u in t[2]])
    return set() if t[0] == '0' else tv(t[1])
def fv(F):
    """(individual variables, formula variables with number of arguments)"""
    if F[0] in LOG:
        a, b = set(), set()
        for G in F[1:]:
            x, y = fv(G); a |= x; b |= y
        return a, b
    if F[0] == 'A': return set().union(set(), *[tv(t) for t in F[2]]), {(F[1], len(F[2]))}
    return set().union(*[tv(t) for t in F[1:]]), set()

# ---- values
FUN = {}      # name -> python-free recursion: (number of parameters, base term, step term), see rec()
def red(t, Z=False):
    """step 3: innermost delta first.  Z=True: only delta(a') with a numeral (page 89 r03-r05)."""
    k = t[0]
    if k in ('v', '0'): return t
    if k == 's': return ('s', red(t[1], Z))
    if k == 'd':
        u = red(t[1], Z)
        if u == O and not Z: return O
        if u[0] == 's' and isnum(u): return u[1]
        return ('d', u)
    return ('f', t[1], tuple(red(u, Z) for u in t[2]))
def rf(F, Z=False):
    if F[0] in LOG: return (F[0],) + tuple(rf(G, Z) for G in F[1:])
    if F[0] == 'A': return ('A', F[1], tuple(red(t, Z) for t in F[2]))
    return (F[0],) + tuple(red(t, Z) for t in F[1:])
def numerical(F):
    if F[0] in LOG: return all(numerical(G) for G in F[1:])
    return F[0] == 'eq' and isnum(F[1]) and isnum(F[2])
def true(F):
    k = F[0]
    if k == 'not': return not true(F[1])
    if k == 'imp': return (not true(F[1])) or true(F[2])
    if k == 'and': return true(F[1]) and true(F[2])
    if k == 'or': return true(F[1]) or true(F[2])
    if k == 'eq': return isnum(F[1]) and isnum(F[2]) and F[1] == F[2]
    if k == 'Z': return isnum(F[1])
    raise ValueError(F)

# ---- axioms
A0, B0, C0 = P('A'), P('B'), P('C')
a, b = V('a'), V('b')
TAUT = [imp(A0, A0), imp(A0, imp(B0, A0)), imp(imp(A0, imp(B0, C0)), imp(imp(A0, B0), imp(A0, C0))),
        imp(A0, imp(B0, ('and', A0, B0))), imp(('and', A0, B0), A0), imp(('and', A0, B0), B0),
        imp(A0, ('or', A0, B0)), imp(imp(neg(A0), neg(B0)), imp(B0, A0)), ('or', A0, neg(A0))]
Aa, Ab = P('F', a), P('F', b)
REFL, EQ = eq(a, a), imp(eq(a, b), imp(Aa, Ab))
NZ, DEL = neg(eq(('s', a), O)), eq(('d', ('s', a)), a)
AX = TAUT + [REFL, EQ, NZ, DEL]
Za, Zb = ('Z', a), ('Z', b)
AXZ = TAUT + [('Z', O), imp(Za, ('Z', ('s', a))), imp(Za, REFL), imp(Za, EQ), imp(Za, NZ), imp(Za, DEL)]

# ---- proofs: ('ax',F) ('sub',p,vm,fm) ('mp',p,q) ('ind',p0,ps,x,K,t): K0, Ka->Ka' / Kt
def con(p):
    k = p[0]
    if k == 'ax': return p[1]
    if k == 'sub': return sf(con(p[1]), p[2], p[3])
    if k == 'mp':
        S, I = con(p[1]), con(p[2])
        assert I[0] == 'imp' and I[1] == S
        return I[2]
    _, p0, ps, x, K, t = p
    assert con(p0) == sf(K, {x: O}, {}) and con(ps) == imp(K, sf(K, {x: ('s', V(x))}, {}))
    return sf(K, {x: t}, {})
def height(p):
    return 1 + max([height(q) for q in p[1:] if isinstance(q, tuple) and q and q[0] in ('ax', 'sub', 'mp', 'ind')] or [0])

NUMERICAL = eq(O, O)
class Left(Exception): pass
def close(F, vm, fm, special=True, rnd=random):
    """values for the variables of F that have none yet (page 88 r08)"""
    vm, fm = dict(vm), dict(fm); iv, av = fv(F)
    for x in iv:
        if x not in vm: vm[x] = num(rnd.randrange(3))
    for (A, n) in av:
        if A not in fm:
            if not special: raise Left(A)
            fm[A] = (tuple('_%d' % i for i in range(n)), NUMERICAL)
    return vm, fm
def elim(p, vm, fm, special=True):
    """steps 1 and 2, from the end formula upwards.  Result: ('leaf',F,axiom) ('one',F,q) ('two',F,q,r) or
    ('open',F,p,vm,fm) at an inference by the induction schema."""
    F = sf(con(p), vm, fm)
    if p[0] == 'ax': return ('leaf', F, p[1])
    if p[0] == 'sub':
        G = con(p[1]); iv, av = fv(G)
        v2 = {x: st(p[2].get(x, V(x)), vm) for x in iv}; f2 = {}
        for (A, n) in av:
            if A in p[3]:
                ps, H = p[3][A]; f2[A] = (ps, sf(H, {k: w for k, w in vm.items() if k not in ps}, fm))
            elif A in fm: f2[A] = fm[A]
        # a variable that has disappeared below (it stood only in the argument of a formula variable) gets a numeral
        for x in list(v2):
            v2[x] = st(v2[x], {y: O for y in tv(v2[x])})
        for A in list(f2):
            ps, H = f2[A]; i2, a2 = fv(H)
            f2[A] = (ps, sf(H, {y: O for y in i2 if y not in ps}, {B: (tuple('_%d' % i for i in range(n)), NUMERICAL) for B, n in a2}))
        v2, f2 = close(G, v2, f2, special)
        return ('one', F, elim(p[1], v2, f2, special))
    if p[0] == 'mp':
        v2, f2 = close(con(p[1]), vm, fm, special)
        return ('two', F, elim(p[1], v2, f2, special), elim(p[2], v2, f2, special))
    return ('open', F, p, dict(vm), dict(fm))
def nodes(t):
    yield t
    for q in t[2:]:
        if isinstance(q, tuple) and q and q[0] in ('leaf', 'one', 'two', 'open'): yield from nodes(q)
def opens(t): return [n for n in nodes(t) if n[0] == 'open']
def measure(t): return max([height(n[2]) for n in opens(t)] or [0])
def expand(n):
    """page 89 r22-r24 and page 90 r00: the chain that replaces K0, Ka->Ka' / Kz"""
    _, F, p, vm, fm = n
    _, p0, ps, x, K, t = p
    z = val(red(st(t, vm))); vm = {k: w for k, w in vm.items() if k != x}
    # K may have variables that the conclusion lost; x itself gets 0, 1, ... z-1
    v2, f2 = close(K, dict(vm, **{x: O}), fm); v2.pop(x)
    cur = elim(p0, *close(con(p0), v2, f2))
    for i in range(z):
        vi = dict(v2, **{x: num(i)})
        cur = ('two', sf(K, dict(v2, **{x: num(i + 1)}), f2), cur, elim(ps, *close(con(ps), vi, f2)))
    return ('one', F, cur), z
def replace_open(t, only_first=False, state=None):
    state = state if state is not None else {'done': False}
    if t[0] == 'open':
        if only_first and state['done']: return t
        state['done'] = True
        return expand(t)[0]
    if t[0] == 'leaf': return t
    return t[:2] + tuple(replace_open(q, only_first, state) for q in t[2:])
def good(t, Z=False):
    """after step 3: every start formula richtig, every inference and repetition in order, every formula closed.
    Returns a word for the first fault, or None."""
    for n in nodes(t):
        F = rf(n[1], Z)
        if fv(F) != (set(), set()): return 'variable left'
        if not Z and not numerical(F): return 'not numerical'
        if not true(F): return 'falsch'
        if n[0] == 'one' and rf(n[2][1], Z) != F: return 'thread broken'
        if n[0] == 'two' and rf(n[3][1], Z) != imp(rf(n[2][1], Z), F): return 'inference broken'
    return None

# ---- random proofs
def rterm(r, d=2):
    k = r.randrange(6)
    if d == 0 or k < 3: return r.choice([a, b, V('c'), O, num(2)])
    return (r.choice('sd'), rterm(r, d - 1))
def rform(r, d=2):
    if d == 0 or r.random() < .4:
        return r.choice([eq(rterm(r), rterm(r)), P('F', rterm(r)), P('A'), P('B')])
    k = r.choice(LOG)
    return ('not', rform(r, d - 1)) if k == 'not' else (k, rform(r, d - 1), rform(r, d - 1))
def size(F): return 1 + sum(size(G) for G in F[1:] if isinstance(G, tuple))
def rproof(r, steps=8, ax=AX, ind=False):
    pool = [('ax', F) for F in ax if F not in TAUT]
    fmA = lambda F, G: {'A': ((), F), 'B': ((), G)}
    for _ in range(steps):
        p, q = r.choice(pool), r.choice(pool); S, R = con(p), con(q)
        if size(S) + size(R) > 160: continue
        k = r.randrange(6 if ind else 5)
        if k == 0: n = ('sub', p, {x: rterm(r) for x in 'ab'}, {'F': (('_0',), sf(rform(r, 1), {'a': V('_0')}, {})), 'A': ((), rform(r, 1))})
        elif k == 1: n = ('mp', p, ('sub', ('ax', TAUT[1]), {}, fmA(S, rform(r, 1))))
        elif k == 2: n = ('mp', q, ('mp', p, ('sub', ('ax', TAUT[3]), {}, fmA(S, R))))
        elif k == 3:
            c = ('mp', q, ('mp', p, ('sub', ('ax', TAUT[3]), {}, fmA(S, R))))
            j = r.choice([4, 5]); n = ('mp', c, ('sub', ('ax', TAUT[j]), {}, fmA(S, R)))
        elif k == 4: n = ('sub', p, {}, {})
        else:
            x = r.choice('ab'); s1 = ('sub', p, {x: ('s', V(x))}, {}); S1 = con(s1)
            step = ('mp', s1, ('sub', ('ax', TAUT[1]), {}, fmA(S1, S)))
            n = ('ind', ('sub', p, {x: O}, {}), step, x, S, r.choice([num(r.randrange(4)), ('s', V('c')), ('d', num(3)), V('b')]))
        con(n); pool.append(n)
    return pool[-1]
