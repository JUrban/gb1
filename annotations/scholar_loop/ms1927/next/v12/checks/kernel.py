"""Proof kernel: natural deduction for second-order logic (classical), locally nameless terms.
Theorems (class Thm) can be made ONLY by the functions marked RULE.  Everything else in the folder is untrusted.
Terms: ('v',name,type) free variable; ('b',k) bound; ('c',name) constant; ('app',f,a); ('lam',type,body);
formulas: ('bot',) ('imp',A,B) ('and',A,B) ('or',A,B) ('all',type,body) ('ex',type,body) ('eq',s,t) (things only).
Not A is A -> bot.  All terms are kept beta-normal; defined constants are unfolded only by conv."""
from functools import lru_cache
I, O = 'i', 'o'
def fn(a, b): return ('fn', a, b)
PRED, REL = fn(I, O), fn(I, fn(I, O))
QTYPES = (I, PRED, REL)                 # quantifiers over things, predicates, relations and nothing else
BOT = ('bot',)
CONST, DEFS, AXIOMS, _key = {}, {}, {}, object()

@lru_cache(None)
def loose(t, k=0):                      # has a bound index >= k
    h = t[0]
    if h == 'b': return t[1] >= k
    if h in ('v', 'c', 'bot'): return False
    if h in ('lam', 'all', 'ex'): return loose(t[2], k + 1)
    return loose(t[1], k) or loose(t[2], k)
def shift(t, d, k=0):
    if not loose(t, k): return t
    h = t[0]
    if h == 'b': return ('b', t[1] + d)
    if h in ('lam', 'all', 'ex'): return (h, t[1], shift(t[2], d, k + 1))
    return (h, shift(t[1], d, k), shift(t[2], d, k))
def put(t, s, k=0):                     # replace index k by s, lower the higher ones
    if not loose(t, k): return t
    h = t[0]
    if h == 'b': return shift(s, k) if t[1] == k else ('b', t[1] - 1)
    if h in ('lam', 'all', 'ex'): return (h, t[1], put(t[2], s, k + 1))
    return (h, put(t[1], s, k), put(t[2], s, k))
@lru_cache(None)
def nf(t):
    h = t[0]
    if h in ('b', 'v', 'c', 'bot'): return t
    if h in ('lam', 'all', 'ex'): return (h, t[1], nf(t[2]))
    a, b = nf(t[1]), nf(t[2])
    if h == 'app' and a[0] == 'lam': return nf(put(a[2], b))
    return (h, a, b)
@lru_cache(None)
def unfold(t):                          # replace every defined constant by its definition, normalise
    h = t[0]
    if h == 'c': return unfold(DEFS[t[1]]) if t[1] in DEFS else t
    if h in ('b', 'v', 'bot'): return t
    if h in ('lam', 'all', 'ex'): return (h, t[1], unfold(t[2]))
    return nf((h, unfold(t[1]), unfold(t[2])))
@lru_cache(None)
def fv(t):
    h = t[0]
    if h == 'v': return frozenset([t])
    if h in ('b', 'c', 'bot'): return frozenset()
    if h in ('lam', 'all', 'ex'): return fv(t[2])
    return fv(t[1]) | fv(t[2])
@lru_cache(None)
def typ(t, ctx=()):
    h = t[0]
    if h == 'v': return t[2]
    if h == 'b': return ctx[t[1]]
    if h == 'c': return CONST[t[1]]
    if h == 'bot': return O
    if h == 'lam': return fn(t[1], typ(t[2], (t[1],) + ctx))
    if h in ('all', 'ex'):
        assert t[1] in QTYPES and typ(t[2], (t[1],) + ctx) == O; return O
    a, b = typ(t[1], ctx), typ(t[2], ctx)
    if h == 'app':
        assert a[0] == 'fn' and a[1] == b, 'type'; return a[2]
    if h == 'eq': assert a == b == I, 'eq'; return O
    assert h in ('imp', 'and', 'or') and a == b == O; return O
def close(t, x, k=0):                   # turn the free variable (or closed term) x into index k
    if t == x: return ('b', k)
    h = t[0]
    if h in ('v', 'c', 'bot', 'b'): return t
    if h in ('lam', 'all', 'ex'): return (h, t[1], close(t[2], x, k + 1))
    return (h, close(t[1], x, k), close(t[2], x, k))
def constant(name, ty): assert name not in CONST; CONST[name] = ty; return ('c', name)
def define(name, t):
    assert name not in CONST and not fv(t) and not loose(t); t = nf(t)
    CONST[name] = typ(t); DEFS[name] = t; return ('c', name)

class Thm:
    __slots__ = ('hyps', 'c', 'ax')
    def __init__(s, key, hyps, c, ax):
        assert key is _key, 'only the rules make theorems'
        for n, v in (('hyps', frozenset(hyps)), ('c', c), ('ax', frozenset(ax))): object.__setattr__(s, n, v)
    def __setattr__(s, *a): raise AttributeError('theorems are fixed')
STEPS = [0]
def _t(h, c, *ths):
    STEPS[0] += 1; return Thm(_key, h, c, frozenset().union(*[t.ax for t in ths]) if ths else ())
def _form(A): A = nf(A); assert not loose(A) and typ(A) == O; return A
def axiom(name, A):                                                                          # RULE (recorded in .ax)
    A = _form(A); assert not fv(A) and AXIOMS.setdefault(name, A) == A; return Thm(_key, (), A, (name,))
def assume(A): A = _form(A); return _t((A,), A)                                              # RULE
def impI(A, t): A = _form(A); return _t(t.hyps - {A}, ('imp', A, t.c), t)                    # RULE
def impE(ab, a): assert ab.c[0] == 'imp' and ab.c[1] == a.c; return _t(ab.hyps | a.hyps, ab.c[2], ab, a)   # RULE
def andI(a, b): return _t(a.hyps | b.hyps, ('and', a.c, b.c), a, b)                          # RULE
def andE(t, k): assert t.c[0] == 'and' and k in (1, 2); return _t(t.hyps, t.c[k], t)         # RULE
def orI1(t, B): return _t(t.hyps, ('or', t.c, _form(B)), t)                                  # RULE
def orI2(A, t): return _t(t.hyps, ('or', _form(A), t.c), t)                                  # RULE
def orE(o, a, b):                                                                            # RULE
    assert o.c[0] == 'or' and a.c == b.c
    return _t(o.hyps | (a.hyps - {o.c[1]}) | (b.hyps - {o.c[2]}), a.c, o, a, b)
def botE(t, A): assert t.c == BOT; return _t(t.hyps, _form(A), t)                            # RULE
def raa(A, t):                                                                               # RULE (classical)
    A = _form(A); assert t.c == BOT; return _t(t.hyps - {('imp', A, BOT)}, A, t)
def allI(x, t):                                                                              # RULE
    assert x[0] == 'v' and x[2] in QTYPES and all(x not in fv(h) for h in t.hyps)
    return _t(t.hyps, ('all', x[2], close(t.c, x)), t)
def allE(t, s):                                                                              # RULE (comprehension: s may be a lambda)
    s = nf(s); assert t.c[0] == 'all' and not loose(s) and typ(s) == t.c[1]
    return _t(t.hyps, nf(put(t.c[2], s)), t)
def exI(E, s, t):                                                                            # RULE
    E = _form(E); s = nf(s); assert E[0] == 'ex' and not loose(s) and typ(s) == E[1] and nf(put(E[2], s)) == t.c
    return _t(t.hyps, E, t)
def exE(e, x, t):                                                                            # RULE
    assert e.c[0] == 'ex' and x[0] == 'v' and x[2] == e.c[1]; A = nf(put(e.c[2], x)); rest = t.hyps - {A}
    assert x not in fv(e.c) | fv(t.c) and all(x not in fv(h) for h in rest)
    return _t(e.hyps | rest, t.c, e, t)
def refl(s): s = nf(s); assert not loose(s) and typ(s) == I; return _t((), ('eq', s, s))     # RULE
def subst(e, C, t):                                                                          # RULE: s = u, C(s) / C(u)
    assert e.c[0] == 'eq' and not loose(C) and typ(C) == PRED and nf(('app', C, e.c[1])) == t.c
    return _t(e.hyps | t.hyps, nf(('app', C, e.c[2])), e, t)
def conv(t, A): A = _form(A); assert unfold(A) == unfold(t.c), 'conv'; return _t(t.hyps, A, t)  # RULE (definitions)
