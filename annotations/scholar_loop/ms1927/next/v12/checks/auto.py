"""Untrusted search: ground tableau with unit propagation and rewriting; it returns kernel theorems or None."""
import itertools
from kernel import *
_n = itertools.count()
def fresh(ty, p='u'): return ('v', f'{p}{next(_n)}', ty)
def neg(A): return ('imp', A, BOT)
def isneg(A): return A[0] == 'imp' and A[2] == BOT
@lru_cache(None)
def things(t):                          # closed terms of type i in t
    r = set()
    if t[0] in ('v', 'app', 'c') and not loose(t) and typ(t) == I: r.add(t)
    if t[0] in ('lam', 'all', 'ex'): r |= things(t[2])
    elif t[0] not in ('v', 'b', 'c', 'bot'): r |= things(t[1]) | things(t[2])
    return frozenset(r)
class Out(Exception): pass
class B:                                # one branch
    def __init__(s): s.f = {}; s.beta = []; s.gam = []; s.done = set(); s.gen = {}; s.ex = []
    def copy(s):
        b = B(); b.f = dict(s.f); b.beta = list(s.beta); b.gam = list(s.gam); b.done = set(s.done); b.gen = dict(s.gen); b.ex = list(s.ex)
        return b
def prove(b, A):
    if A in b.f: return b.f[A]
    h = A[0]
    if h == 'eq' and A[1] == A[2]: return refl(A[1])
    if h == 'and':
        x = prove(b, A[1]); y = x and prove(b, A[2]); return y and andI(x, y)
    if h == 'or':
        x = prove(b, A[1])
        if x: return orI1(x, A[2])
        y = prove(b, A[2]); return y and orI2(A[1], y)
    if h == 'imp':
        if A[2] == BOT: return disprove(b, A[1])
        y = prove(b, A[2])
        if y: return impI(A[1], y)
        x = disprove(b, A[1])
        return x and impI(A[1], botE(impE(x, assume(A[1])), A[2]))
def disprove(b, A):                     # theorem A -> bot
    if neg(A) in b.f: return b.f[neg(A)]
    h = A[0]
    if h == 'bot': return impI(BOT, assume(BOT))
    if h == 'and':
        for k in (1, 2):
            x = disprove(b, A[k])
            if x: return impI(A, impE(x, andE(assume(A), k)))
    if h == 'or':
        x = disprove(b, A[1]); y = x and disprove(b, A[2])
        return y and impI(A, orE(assume(A), impE(x, assume(A[1])), impE(y, assume(A[2]))))
    if h == 'imp':
        x = prove(b, A[1]); y = x and disprove(b, A[2])
        return y and impI(A, impE(y, impE(assume(A), x)))
def size(t): return 1 if t[0] in ('b', 'v', 'c', 'bot') else sum(size(x) for x in t[1:] if isinstance(x, tuple) and x[0] != 'fn')
def add(b, th, extra):
    """put th and what follows from it at once on the branch; returns a theorem of bot if the branch closes"""
    todo = [th]
    while todo:
        t = todo.pop()
        eqs = [X for X in b.f if X[0] == 'eq']; go = True
        while go:
            go = False
            for X in eqs:
                if t.c != X and close(t.c, X[1]) != t.c: t = subst(b.f[X], ('lam', I, close(t.c, X[1])), t); go = True
        A = t.c
        if A == BOT: return t
        if A in b.f: continue
        d = disprove(b, A)
        if d: return impE(d, t)
        if A[0] == 'eq':
            if A[1] == A[2]: continue
            s, u = A[1], A[2]
            if (size(s), s) < (size(u), u):
                t = subst(t, ('lam', I, ('eq', ('b', 0), s)), refl(s)); s, u = u, s
            C = lambda X: ('lam', I, close(X, s))       # rewrite s to u everywhere
            old = list(b.f.items()); b.f = {}; bx = b.beta; gx = b.gam; b.beta = []; b.gam = []; ex = b.ex; b.ex = []
            b.done = set()
            if s in b.gen: b.gen[u] = min(b.gen.get(u, 9), b.gen.pop(s))
            for X, tx in old:
                if X[0] == 'eq' and close(X, s) == X: b.f[X] = tx
                else: todo.append(subst(t, C(X), tx) if close(X, s) != X else tx)
            for X in list(b.gen):
                if s in things(X): b.gen.pop(X)
            b.f[('eq', s, u)] = t; continue
        b.f[A] = t; h = A[0]
        if h == 'and': todo += [andE(t, 1), andE(t, 2)]
        elif h == 'or': b.beta.append(A)
        elif h == 'all':
            if A[1] == I:
                xs = []; X = A; y = t
                while X[0] == 'all' and X[1] == I: xs.append(fresh(I)); y = allE(y, xs[-1]); X = y.c
                if X[0] == 'and':
                    for k in (1, 2):
                        q = andE(y, k)
                        for w in reversed(xs): q = allI(w, q)
                        todo.append(q)
                else: b.gam.append(A)
        elif h == 'ex': b.ex.append(A)
        elif h == 'imp':
            N = A[1]
            if A[2] != BOT: b.beta.append(A)
            elif N[0] == 'and': b.beta.append(A)
            elif N[0] == 'or':
                todo += [impI(N[1], impE(t, orI1(assume(N[1]), N[2]))), impI(N[2], impE(t, orI2(N[1], assume(N[2]))))]
            elif N[0] == 'imp':
                nx = assume(neg(N[1]))
                todo.append(raa(N[1], impE(t, impI(N[1], botE(impE(nx, assume(N[1])), N[2])))))
                todo.append(impI(N[2], impE(t, impI(N[1], assume(N[2])))))
            elif N[0] == 'ex':
                x = fresh(N[1]); P = nf(put(N[2], x)); todo.append(allI(x, impI(P, impE(t, exI(N, x, assume(P))))))
            elif N[0] == 'all':
                x = fresh(N[1]); P = nf(put(N[2], x)); E = ('ex', N[1], close(neg(P), x))
                p = raa(P, impE(assume(neg(E)), exI(E, x, assume(neg(P)))))
                todo.append(raa(E, impE(t, allI(x, p))))
    return None
META = [('v', f'?{k}', I) for k in range(9)]
@lru_cache(None)
def shape(A):                           # all x1..xk. (ants -> ...): patterns that bind every variable, or None
    k = 0
    while A[0] == 'all' and A[1] == I: A = nf(put(A[2], META[k])); k += 1
    pats = []
    def lits(X):
        if X[0] == 'and': lits(X[1]); lits(X[2])
        elif X[0] == 'app' and fv(X) & set(META): pats.append(X)
    while A[0] == 'imp': lits(A[1]); A = A[2]
    cov = set().union(*[fv(X) for X in pats]) if pats else set()
    return (k, tuple(pats)) if set(META[:k]) <= cov else (k, None)
def match(p, t, env):
    if p[0] == 'v' and p in META:
        if p in env: return env if env[p] == t else None
        return {**env, p: t} if typ(t) == I else None
    if p == t: return env
    if p[0] != 'app' or t[0] != 'app': return None
    env = match(p[1], t[1], env)
    return None if env is None else match(p[2], t[2], env)
def matches(pats, atoms, env):
    if not pats: yield env; return
    for t in atoms:
        e = match(pats[0], t, env)
        if e is not None: yield from matches(pats[1:], atoms, e)
def refute(b, maxgen, bud):
    bud[0] -= 1
    if bud[0] < 0: raise Out()
    while True:
        change = False                                   # unit propagation
        for A in list(b.beta):
            if A not in b.f: continue
            t = b.f[A]; new = None
            if A[0] == 'or':
                if prove(b, A[1]) or prove(b, A[2]): b.beta.remove(A); continue
                x = disprove(b, A[1]); y = None if x else disprove(b, A[2])
                if x: new = orE(t, botE(impE(x, assume(A[1])), A[2]), assume(A[2]))
                elif y: new = orE(t, assume(A[1]), botE(impE(y, assume(A[2])), A[1]))
            elif A[2] == BOT:
                N = A[1]
                if disprove(b, N[1]) or disprove(b, N[2]): b.beta.remove(A); continue
                x = prove(b, N[1]); y = None if x else prove(b, N[2])
                if x: new = impI(N[2], impE(t, andI(x, assume(N[2]))))
                elif y: new = impI(N[1], impE(t, andI(assume(N[1]), y)))
            else:
                if disprove(b, A[1]) or prove(b, A[2]): b.beta.remove(A); continue
                x = prove(b, A[1]); y = None if x else disprove(b, A[2])
                if x: new = impE(t, x)
                elif y: new = impI(A[1], impE(y, impE(t, assume(A[1]))))
            if new is not None:
                b.beta.remove(A); r = add(b, new, None)
                if r: return r
                change = True
        if change: continue
        if b.ex:                                         # witnesses
            A = b.ex.pop(0)
            if A not in b.f: continue
            if A[1] == I and any(prove(b, nf(put(A[2], s))) for X in b.f if X[0] in ('app', 'eq') for s in things(X)): continue
            x = fresh(A[1]); g = 1 + max([b.gen.get(v, 0) for v in fv(A)] or [0])
            if g > maxgen: continue
            t = b.f[A]; b.gen[x] = g; P = nf(put(A[2], x)); r = add(b, assume(P), None) or refute(b, maxgen, bud)
            return r and exE(t, x, r)
        T = sorted(set().union(*[things(X) for X in b.f], b.gen.keys()) - {x for x in b.gen if x[0] == 'v' and x[2] != I}, key=str) or [('v', 'any', I)]
        dead = {X[1] for X in b.f if X[0] == 'eq'}
        new = []; atoms = [X for X in b.f if X[0] == 'app']
        for A in b.gam:
            if A not in b.f: continue
            k, pats = shape(A)
            if pats is None: new += [(A, (x,)) for x in T if x not in dead and (A, (x,)) not in b.done]
            else:
                for e in matches(pats, atoms, {}):
                    q = (A, tuple(e[META[j]] for j in range(k)))
                    if q not in b.done and q not in new: new.append(q)
        if new:
            for A, x in new:
                b.done.add((A, x))
                if A not in b.f: continue
                t = b.f[A]
                for y in x: t = allE(t, y)
                r = add(b, t, None)
                if r: return r
            continue
        break
    live = [A for A in b.beta if A in b.f]
    if not live: return None
    A = min(live, key=size); t = b.f[A]; b.beta.remove(A)
    def go(H):
        c = b.copy(); return add(c, assume(H), None) or refute(c, maxgen, bud)
    if A[0] == 'or':
        r = go(A[1])
        if not r or A[1] not in r.hyps: return r
        q = go(A[2])
        return q and (orE(t, r, q) if A[2] in q.hyps else q)
    L, R = (A[1][1], A[1][2]) if A[2] == BOT else (A[1], A[2])
    r = go(neg(L))
    if not r or neg(L) not in r.hyps: return r
    x = raa(L, r); H = neg(R) if A[2] == BOT else R
    q = go(H)
    if not q or H not in q.hyps: return q
    return impE(t, andI(x, raa(R, q))) if A[2] == BOT else impE(impI(R, q), impE(t, x))
def auto(ths, goal, maxgen=3, budget=3000):
    goal = nf(goal)
    if goal[0] == 'all': x = fresh(goal[1]); return allI(x, auto(ths, nf(put(goal[2], x)), maxgen, budget))
    if goal[0] == 'and': return andI(auto(ths, goal[1], maxgen, budget), auto(ths, goal[2], maxgen, budget))
    if goal[0] == 'imp': return impI(goal[1], auto(list(ths) + [assume(goal[1])], goal[2], maxgen, budget))
    for g in range(0, maxgen + 1):
        b = B(); r = None
        try:
            for t in list(ths) + [assume(neg(goal))]:
                r = add(b, t, None)
                if r: break
            r = r or refute(b, g, [budget])
        except Out: r = None
        if r:
            th = raa(goal, r); assert th.hyps <= frozenset().union(*[t.hyps for t in ths]) if ths else not th.hyps; return th
    raise ValueError('auto: nothing found')
