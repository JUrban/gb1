"""Second kernel, own code: normalisation by evaluation, every definition unfolded at once.
It listens to the rule calls of the first reader's derivation and recomputes every conclusion and hypothesis set."""
def fn(a, b): return ('fn', a, b)
I, O = 'i', 'o'; PRED = fn(I, O); REL = fn(I, PRED); BND = ('lam', 'all', 'ex')
class Bad(Exception): pass
def need(ok, why):
    if not ok: raise Bad(why)
DEF = {}; NF = {}
def ev(t, env):
    h = t[0]
    if h == 'b': return env[t[1]]
    if h == 'c': return ev(DEF[t[1]], ()) if t[1] in DEF else t
    if h in ('v', 'bot'): return t
    if h in BND: return (h, t[1], lambda d: ev(t[2], (d,) + env))
    f, a = ev(t[1], env), ev(t[2], env)
    return f[2](a) if h == 'app' and f[0] == 'lam' else (h, f, a)
def back(v, n=0):
    h = v[0]
    if h == 'lev': return ('b', n - 1 - v[1])
    if h in ('v', 'c', 'bot'): return v
    if h in BND: return (h, v[1], back(v[2](('lev', n)), n + 1))
    return (h, back(v[1], n), back(v[2], n))
def nf(t):
    if t not in NF: NF[t] = back(ev(t, ()))
    return NF[t]
CT = {'Ext': fn(PRED and fn(PRED, O), I)}
def ty(t, ctx=()):
    h = t[0]
    if h == 'v': return t[2]
    if h == 'b': need(t[1] < len(ctx), 'loose'); return ctx[t[1]]
    if h == 'c': return ty(DEF[t[1]]) if t[1] in DEF else CT[t[1]]
    if h == 'bot': return O
    if h == 'lam': return fn(t[1], ty(t[2], (t[1],) + ctx))
    if h in BND: need(t[1] in (I, PRED, REL) and ty(t[2], (t[1],) + ctx) == O, 'quantifier'); return O
    a, b = ty(t[1], ctx), ty(t[2], ctx)
    if h == 'app': need(a[0] == 'fn' and a[1] == b, 'application'); return a[2]
    if h == 'eq': need(a == b == I, 'identity'); return O
    need(h in ('imp', 'and', 'or') and a == b == O, 'connective'); return O
def form(A): need(ty(A) == O, 'formula'); return nf(A)
def free(x, t): return t == x or t[0] not in ('v', 'b', 'c', 'bot') and any(free(x, s) for s in (t[2:] if t[0] in BND else t[1:]))
def bind(x, t, k=0):
    if t == x: return ('b', k)
    if t[0] in ('v', 'b', 'c', 'bot'): return t
    if t[0] in BND: return (t[0], t[1], bind(x, t[2], k + 1))
    return (t[0], bind(x, t[1], k), bind(x, t[2], k))
def inst(q, s): return nf(('app', ('lam', q[1], q[2]), s))
BOT = ('bot',); E = frozenset()
def rule(name, a, look):
    """own statement of the 19 rules: returns (hypotheses, conclusion, axioms)"""
    t = [look(x) if not isinstance(x, (tuple, int, str)) else x for x in a]
    if name == 'axiom': A = form(a[1]); return E, A, frozenset([A])
    if name == 'assume': A = form(a[0]); return frozenset([A]), A, E
    if name == 'refl': need(ty(a[0]) == I, 'refl'); s = nf(a[0]); return E, ('eq', s, s), E
    if name == 'impI': A = form(a[0]); H, C, X = t[1]; return H - {A}, ('imp', A, C), X
    if name == 'impE': (H, C, X), (K, D, Y) = t; need(C[0] == 'imp' and C[1] == D, 'impE'); return H | K, C[2], X | Y
    if name == 'andI': (H, C, X), (K, D, Y) = t; return H | K, ('and', C, D), X | Y
    if name == 'andE': (H, C, X), k = t; need(C[0] == 'and' and k in (1, 2), 'andE'); return H, C[k], X
    if name == 'orI1': H, C, X = t[0]; return H, ('or', C, form(a[1])), X
    if name == 'orI2': H, C, X = t[1]; return H, ('or', form(a[0]), C), X
    if name == 'orE':
        (H, C, X), (K, D, Y), (L, G, Z) = t; need(C[0] == 'or' and D == G, 'orE'); return H | (K - {C[1]}) | (L - {C[2]}), D, X | Y | Z
    if name == 'botE': H, C, X = t[0]; need(C == BOT, 'botE'); return H, form(a[1]), X
    if name == 'raa': A = form(a[0]); H, C, X = t[1]; need(C == BOT, 'raa'); return H - {('imp', A, BOT)}, A, X
    if name == 'allI':
        x = a[0]; H, C, X = t[1]; need(x[0] == 'v' and x[2] in (I, PRED, REL) and not any(free(x, h) for h in H), 'allI')
        return H, ('all', x[2], bind(x, C)), X
    if name == 'allE': H, C, X = t[0]; need(C[0] == 'all' and ty(a[1]) == C[1], 'allE'); return H, inst(C, a[1]), X
    if name == 'exI':
        A = form(a[0]); H, C, X = t[2]; need(A[0] == 'ex' and ty(a[1]) == A[1] and inst(A, a[1]) == C, 'exI'); return H, A, X
    if name == 'exE':
        (H, C, X), x, (K, D, Y) = t; need(C[0] == 'ex' and x[0] == 'v' and x[2] == C[1], 'exE'); K = K - {inst(C, x)}
        need(not free(x, C) and not free(x, D) and not any(free(x, h) for h in K), 'exE var'); return H | K, D, X | Y
    if name == 'subst':
        (H, C, X), P, (K, D, Y) = t; need(C[0] == 'eq' and ty(P) == PRED and nf(('app', P, C[1])) == D, 'subst')
        return H | K, nf(('app', P, C[2])), X | Y
    if name == 'conv': H, C, X = t[0]; need(form(a[1]) == C, 'conv'); return H, C, X
    raise Bad(name)
RULES = 'axiom assume refl impI impE andI andE orI1 orI2 orE botE raa allI allE exI exE subst conv'.split()
def replay(folder):
    import sys; sys.path.insert(0, folder); import kernel
    log = []; 
    def wrap(n, f):
        def g(*a): r = f(*a); log.append((n, a, r)); return r
        return g
    for n in RULES: setattr(kernel, n, wrap(n, getattr(kernel, n)))
    import derivation; derivation.build(); DEF.update(kernel.DEFS)
    mine = {}
    def look(x): need(id(x) in mine, 'theorem from nowhere'); return mine[id(x)]
    for n, a, r in log: mine[id(r)] = rule(n, a, look)
    return len(log), {k: look(t) for k, t in derivation.T.items()}
