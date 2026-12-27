"""A small natural-deduction kernel: a Thm can only be made by the rules below.
Free parameters are a, b, c, d; bound variables are x, y, z, u, v, w."""
_KEY = object()


class Thm:
    def __init__(self, key, hyps, concl):
        assert key is _KEY
        self.h, self.c = frozenset(hyps), concl


def T(h, c):
    return Thm(_KEY, h, c)


def P(n, *a): return ('P', n) + a
def Eq(a, b): return ('eq', a, b)
def Not(a): return ('not', a)
def And(a, b): return ('and', a, b)
def Or(a, b): return ('or', a, b)
def Imp(a, b): return ('imp', a, b)
def Iff(a, b): return ('iff', a, b)
def All(v, f): return ('all', v, f)
def Ex(v, f): return ('ex', v, f)
FALSE = ('false',)


def free(f):
    k = f[0]
    if k == 'P': return set(f[2:])
    if k == 'eq': return {f[1], f[2]}
    if k in ('all', 'ex'): return free(f[2]) - {f[1]}
    return set().union(set(), *[free(g) for g in f[1:]])


def sub(f, v, t):
    k = f[0]
    if k == 'P': return f[:2] + tuple(t if s == v else s for s in f[2:])
    if k == 'eq': return (k,) + tuple(t if s == v else s for s in f[1:])
    if k in ('all', 'ex'):
        if f[1] == v: return f
        assert not (f[1] == t and v in free(f[2])), "capture"
        return (k, f[1], sub(f[2], v, t))
    return (k,) + tuple(sub(g, v, t) for g in f[1:])


def assume(f): return T({f}, f)
def andI(p, q): return T(p.h | q.h, And(p.c, q.c))
def andL(p): assert p.c[0] == 'and'; return T(p.h, p.c[1])
def andR(p): assert p.c[0] == 'and'; return T(p.h, p.c[2])
def impI(a, p): return T(p.h - {a}, Imp(a, p.c))
def mp(p, q): assert p.c[0] == 'imp' and p.c[1] == q.c; return T(p.h | q.h, p.c[2])


def iffI(p, q):
    assert p.c[0] == 'imp' and q.c == Imp(p.c[2], p.c[1])
    return T(p.h | q.h, Iff(p.c[1], p.c[2]))


def iffL(p): assert p.c[0] == 'iff'; return T(p.h, Imp(p.c[1], p.c[2]))
def iffR(p): assert p.c[0] == 'iff'; return T(p.h, Imp(p.c[2], p.c[1]))
def orI1(p, b): return T(p.h, Or(p.c, b))
def orI2(a, p): return T(p.h, Or(a, p.c))


def orE(d, p, q):
    assert d.c[0] == 'or' and p.c == q.c
    return T(d.h | (p.h - {d.c[1]}) | (q.h - {d.c[2]}), p.c)


def notI(a, p): assert p.c == FALSE; return T(p.h - {a}, Not(a))
def notE(n, p): assert n.c == Not(p.c); return T(n.h | p.h, FALSE)


def allI(v, a, p):
    """generalise the parameter a to the bound variable v"""
    assert all(a not in free(h) for h in p.h) and v not in free(p.c)
    body = sub(p.c, a, v)
    assert sub(body, v, a) == p.c
    return T(p.h, All(v, body))


def allE(p, t): assert p.c[0] == 'all'; return T(p.h, sub(p.c[2], p.c[1], t))


def exI(goal, t, p):
    assert goal[0] == 'ex' and sub(goal[2], goal[1], t) == p.c
    return T(p.h, goal)


def exE(d, a, q):
    """from (ex v. F) and C derived from F[a], with a fresh, conclude C"""
    assert d.c[0] == 'ex'
    inst = sub(d.c[2], d.c[1], a)
    rest = q.h - {inst}
    assert a not in free(q.c) and a not in free(d.c) and all(a not in free(h) for h in rest)
    return T(d.h | rest, q.c)


def refl(t): return T(set(), Eq(t, t))


def rewrite(eq, v, tmpl, p):
    """from s = t and tmpl[s] conclude tmpl[t]"""
    assert eq.c[0] == 'eq' and p.c == sub(tmpl, v, eq.c[1])
    return T(eq.h | p.h, sub(tmpl, v, eq.c[2]))


def sym(e): return rewrite(e, 'w', Eq('w', e.c[1]), refl(e.c[1]))


def trans(e, f): assert e.c[2] == f.c[1]; return rewrite(f, 'w', Eq(e.c[1], 'w'), e)
