"""Checker for natural deduction, first-order logic with equality.  It searches nothing.
Terms: 'x' or ('fn', name, t).  Formulas: ('at', P, t, ...), ('=', s, t), ('bot',),
('not', A), ('and', A, B), ('imp', A, B), ('all', x, A), ('ex', x, A).
A proof is a list of (label, formula, rule, args); every line carries its open assumptions."""


def tvars(t):
    return {t} if isinstance(t, str) else tvars(t[2])


def free(f):
    k = f[0]
    if k == 'at':
        return set().union(set(), *[tvars(t) for t in f[2:]])
    if k == '=':
        return tvars(f[1]) | tvars(f[2])
    if k == 'bot':
        return set()
    if k in ('all', 'ex'):
        return free(f[2]) - {f[1]}
    return set().union(*[free(g) for g in f[1:]])


def sub_t(t, x, s):
    if isinstance(t, str):
        return s if t == x else t
    return ('fn', t[1], sub_t(t[2], x, s))


def sub(f, x, s):
    k = f[0]
    if k == 'at':
        return f[:2] + tuple(sub_t(t, x, s) for t in f[2:])
    if k == '=':
        return ('=', sub_t(f[1], x, s), sub_t(f[2], x, s))
    if k == 'bot':
        return f
    if k in ('all', 'ex'):
        if f[1] == x or x not in free(f[2]):
            return f
        assert f[1] not in tvars(s), 'variable capture'
        return (k, f[1], sub(f[2], x, s))
    return (k,) + tuple(sub(g, x, s) for g in f[1:])


def check(premises, proof, goal):
    L = {}
    for label, f, rule, args in proof:
        assert label not in L, 'label used twice'
        F = lambda l: L[l][0]
        H = lambda l: L[l][1]
        if rule == 'prem':
            assert f in premises
            h = frozenset()
        elif rule == 'ass':
            h = frozenset([label])
        elif rule == 'andI':
            a, b = args
            assert f == ('and', F(a), F(b))
            h = H(a) | H(b)
        elif rule in ('andE1', 'andE2'):
            a, = args
            assert F(a)[0] == 'and' and f == F(a)[1 if rule == 'andE1' else 2]
            h = H(a)
        elif rule == 'impI':
            a, b = args
            assert L[a][2] == 'ass' and f == ('imp', F(a), F(b))
            h = H(b) - {a}
        elif rule == 'impE':
            i, a = args
            assert F(i) == ('imp', F(a), f)
            h = H(i) | H(a)
        elif rule == 'allE':
            a, t = args
            assert F(a)[0] == 'all' and f == sub(F(a)[2], F(a)[1], t)
            h = H(a)
        elif rule == 'allI':
            a, y = args
            h = H(a)
            assert f[0] == 'all' and F(a) == sub(f[2], f[1], y)
            assert y not in free(f) and all(y not in free(F(u)) for u in h)
        elif rule == 'exI':
            a, t = args
            assert f[0] == 'ex' and F(a) == sub(f[2], f[1], t)
            h = H(a)
        elif rule == 'exE':
            e, a, c, y = args
            ex = F(e)
            assert ex[0] == 'ex' and L[a][2] == 'ass' and F(a) == sub(ex[2], ex[1], y)
            assert F(c) == f and y not in free(f) and y not in free(ex)
            assert all(y not in free(F(u)) for u in H(c) - {a})
            h = H(e) | (H(c) - {a})
        elif rule == 'eqI':
            assert f[0] == '=' and f[1] == f[2]
            h = frozenset()
        elif rule == 'eqE':
            # args: equation s=t, line A, pattern B with hole z: B(s)=A, B(t)=f
            e, a, z, B = args
            assert F(e)[0] == '=' and sub(B, z, F(e)[1]) == F(a) and sub(B, z, F(e)[2]) == f
            h = H(e) | H(a)
        elif rule == 'notE':
            n, a = args
            assert F(n) == ('not', F(a)) and f == ('bot',)
            h = H(n) | H(a)
        elif rule == 'notI':
            a, b = args
            assert L[a][2] == 'ass' and F(b) == ('bot',) and f == ('not', F(a))
            h = H(b) - {a}
        else:
            raise AssertionError('unknown rule ' + rule)
        L[label] = (f, h, rule)
    last = proof[-1][0]
    assert L[last][0] == goal and not L[last][1], 'goal not reached or assumptions open'
    return len(proof)
