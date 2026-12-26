"""Referee's own checks.  Nothing of the first reader's code is used.
Terms ('v',x) ('0',) ('s',t) ('eps',x,F); formulas ('=',t,u) ('P',X,args) ('>',F,G) ('~',F) ('all',x,F) ('ex',x,F).
A substitution is a dict: 'a' -> term, 'F' -> (parameters, formula).  Bound letters are renamed to new ones at every
binder, so nothing is ever caught; formulas are compared by can(): bound letters numbered from outside."""
import itertools, random
BD = ('all', 'ex', 'eps'); Z = ('0',); CT = itertools.count()
v = lambda x: ('v', x); imp = lambda A, B: ('>', A, B); eq = lambda s, t: ('=', s, t); P = lambda X, *t: ('P', X, t)
a, b, x, c = map(v, 'abxc')

def sub(F, S):
    k = F[0]
    if k == 'v': return S.get(F[1], F)
    if k == '0': return F
    if k in BD:
        n = f"_{next(CT)}"; return (k, n, sub(F[2], {**S, F[1]: v(n)}))
    if k == 'P':
        A = tuple(sub(t, S) for t in F[2])
        if F[1] in S:
            ps, body = S[F[1]]; return sub(body, dict(zip(ps, A)))
        return ('P', F[1], A)
    return (k,) + tuple(sub(t, S) for t in F[1:])
def can(F, env=None, d=0):
    env = env or {}; k = F[0]
    if k == 'v': return v(env.get(F[1], F[1]))
    if k == '0': return F
    if k in BD: return (k, f"#{d}", can(F[2], {**env, F[1]: f"#{d}"}, d + 1))
    if k == 'P': return ('P', F[1], tuple(can(t, env, d) for t in F[2]))
    return (k,) + tuple(can(t, env, d) for t in F[1:])
def same(F, G): return can(F) == can(G)
def fr(F, bd=frozenset()):
    k = F[0]
    if k == 'v': return set() if F[1] in bd else {F[1]}
    if k in BD: return fr(F[2], bd | {F[1]})
    if k == 'P': return {F[1]}.union(*(fr(t, bd) for t in F[2]))
    return set().union(*(fr(t, bd) for t in F[1:]))
def then(r, s):
    """r, afterwards s, as one substitution"""
    out = dict(s)
    for k, w in r.items():
        out[k] = sub(w, s) if k.islower() else (w[0], sub(w[1], {y: u for y, u in s.items() if y not in w[0]}))
    return out

VN = ['a', 'b', 'x', 'F', 'G']
ALL0 = {'a': Z, 'b': Z, 'x': Z, 'F': (('p',), eq(Z, Z)), 'G': ((), eq(Z, Z))}
ALL1 = {'a': ('s', Z), 'b': ('eps', 'a', eq(a, Z)), 'x': Z, 'F': (('p',), ('ex', 'a', eq(a, v('p')))), 'G': ((), ('all', 'a', eq(a, Z)))}
ALL2 = {'a': ('eps', 'x', eq(x, x)), 'b': ('s', Z), 'x': ('s', Z), 'F': (('p',), eq(v('p'), ('eps', 'b', eq(b, v('p'))))), 'G': ((), eq(Z, ('s', Z)))}
CLOSED = [ALL0, ALL1, ALL2]
def small():
    T = [a, b, Z, ('s', a), ('eps', 'x', P('F', x)), ('eps', 'x', eq(x, a)), ('eps', 'a', eq(a, b))]
    at = [P('G')] + [P('F', t) for t in T] + [eq(s, t) for s in T[:4] for t in T]
    one = [(q, y, F) for q in ('all', 'ex') for y in 'ax' for F in at[:20]]
    return at + one + [('~', at[1]), imp(at[1], one[1]), imp(at[0], at[2])] + [('all', 'b', F) for F in one[:12]]
H = small()
def someS():
    ts = [None, Z, b, ('s', a), ('eps', 'x', eq(x, a))]; p = v('p')
    fs = [None, eq(p, a), ('ex', 'a', eq(a, p)), P('F', ('s', p)), P('G'), eq(p, ('eps', 'x', P('F', p))), ('all', 'x', imp(P('F', x), P('F', p)))]
    gs = [None, P('F', a), ('all', 'a', P('F', a))]
    return [{k: w for k, w in (('a', t), ('b', u), ('F', f and (('p',), f)), ('G', g and ((), g))) if w}
            for t in ts for u in ts[:3] for f in fs for g in gs]
SS = someS()

def j01():
    S1 = SS[::9]; n = 0
    for F in H[::2]:
        for r in S1:
            Fr = sub(F, r)
            for s in S1[::2]: assert same(sub(Fr, s), sub(F, then(r, s))); n += 1
    return f"lemma (Hr)t = H(rt), open values and catching letters included: {n} cases"
def j02():
    n = 0
    PH = [eq(c, a), P('F', c), P('F', ('eps', 'x', eq(x, c))), ('all', 'a', eq(a, c)), ('ex', 'x', P('F', ('s', c))), P('G'), eq(b, Z)]
    for phi in PH:
        for u in (a, Z, ('s', b), ('eps', 'x', P('F', x)), ('eps', 'a', eq(a, b))):
            for t in SS: assert same(sub(sub(phi, {'c': u}), t), sub(sub(phi, t), {'c': sub(u, t)})); n += 1
    return f"first half of the lemma (filling a hole): {n} cases"
def j03():
    n = 0
    for A in H:
        if 'a' in fr(A): continue
        for B in H:
            for s in CLOSED:
                st = {k: w for k, w in s.items() if k != 'a'}; As, Bs = sub(A, s), sub(B, st)
                assert not fr(As) and fr(Bs) <= {'a'}
                for con, pre, want, wp in ((imp(A, ('all', 'a', B)), imp(A, B), imp(As, ('all', 'a', Bs)), imp(As, Bs)),
                                           (imp(('ex', 'a', B), A), imp(B, A), imp(('ex', 'a', Bs), As), imp(Bs, As))):
                    assert same(sub(con, s), want) and same(sub(pre, st), wp); n += 1
                    z = ('s', Z); assert same(sub(pre, {**s, 'a': z}), sub(wp, {'a': z}))
    return f"both quantifier rules under a closed s stay uses of the rule; premise with a numeral is right: {n} cases"
def j04():
    s = ALL0; st = {k: w for k, w in s.items() if k != 'a'}; A = eq(a, Z)
    assert not same(sub(A, s), sub(A, st))                       # without 'a not free in A'
    o = {'b': a}; con = ('all', 'a', eq(b, a))                   # s not closed
    assert not same(sub(con, o), ('all', 'a', sub(eq(b, a), o)))
    return "that step needs both: a not free in A (part of the rule) and s closed; without either it fails"
def j05():
    n = 0
    for K in H:
        for t in (Z, b, ('s', a), ('eps', 'x', eq(x, a))):
            for s in CLOSED:
                st = {k: w for k, w in s.items() if k != 'a'}; Ks = sub(K, st); ts = sub(t, s)
                assert not fr(ts) and same(sub(sub(K, {'a': t}), s), sub(Ks, {'a': ts}))
                assert same(sub(sub(K, {'a': Z}), s), sub(Ks, {'a': Z}))
                assert same(sub(sub(K, {'a': ('s', a)}), st), sub(Ks, {'a': ('s', a)})); n += 1
    Kc = ('~', eq(c, ('s', ('s', a)))); s = ALL0                 # a also outside the argument places
    assert not same(sub(sub(Kc, {'c': b}), s), sub(sub(Kc, {}), {'c': Z}))
    return f"induction under a closed s stays a use of the schema: {n} cases; false if a stands in K outside its places"

p, q, r_ = P('G'), P('F', a), P('F', b)
AX = [imp(('all', 'a', P('F', a)), P('F', b)), imp(P('F', b), ('ex', 'a', P('F', a))), imp(P('G'), P('G')),
      imp(P('F', b), P('F', ('eps', 'a', P('F', a)))), eq(a, a), imp(eq(a, a), imp(P('G'), eq(a, a)))]
def proofs(depth_cap):
    """every proof reachable in three rounds from the axioms (shortest one kept for each formula, cut at depth_cap)"""
    pv = v('p')
    subs = [{'b': a}, {'a': Z}, {'b': ('eps', 'x', P('F', x))}, {'G': ((), eq(a, a))}, {'G': ((), P('F', a))}, {'G': ((), AX[0])},
            {'F': (('p',), ('ex', 'a', eq(a, pv)))}, {'F': (('p',), eq(pv, b))}, {'F': (('p',), imp(P('G'), P('F', pv)))},
            {'F': (('p',), eq(pv, pv))}, {'G': ((), ('all', 'a', eq(a, a)))}]
    db = {can(F): ('ax', F, (), i) for i, F in enumerate(AX)}
    for rd in range(3):
        new = {}
        def add(N):
            k = can(N[1])
            if k not in db and k not in new and len(db) + len(new) < depth_cap[rd]: new[k] = N
        L = list(db.values())
        for N in L:
            for k, M in db.items():
                if k[0] == '>' and k[1] == can(N[1]): add(('mp', M[1][2], (N, M), None))
        for N in L:
            F = N[1]
            if F[0] == '>':
                for y in 'ab':
                    if y not in fr(F[1]): add(('all', imp(F[1], ('all', y, F[2])), (N,), y))
                    if y not in fr(F[2]): add(('ex', imp(('ex', y, F[1]), F[2]), (N,), y))
        for N in L:
            for s in subs:
                if set(s) & fr(N[1]): add(('sub', sub(N[1], s), (N,), s))
        db.update(new)
    return list(db.values())
def remove(N, s, st):
    """page 88 from below; returns the formula reached; goes on above an obstacle with numerals"""
    k, F, up, y = N; Fs = sub(F, s); assert not fr(Fs); st[k] = st.get(k, 0) + 1
    if k == 'ax': assert same(Fs, sub(AX[y], s)); axform(y, Fs)
    elif k == 'sub': assert same(remove(up[0], then(y, s), st), Fs)
    elif k == 'mp':
        S = remove(up[0], s, st); I = remove(up[1], s, st); assert I[0] == '>' and same(I[1], S) and same(I[2], Fs)
    else:
        rest = {i: w for i, w in s.items() if i != y}; pr = sub(up[0][1], rest); A, B = (1, 2) if k == 'all' else (2, 1)
        assert y not in fr(pr[A]) and fr(pr[B]) <= {y}
        assert same(Fs[A], pr[A]) and same(Fs[B], (k, y, pr[B]))
        for z in (Z, ('s', Z)): assert same(remove(up[0], {**s, y: z}, st), sub(pr, {y: z}))
    return Fs
def axform(i, F):
    if i > 1: return
    qf, inst = (F[1], F[2]) if i == 0 else (F[2], F[1])
    assert qf[0] == ('all', 'ex')[i]
    bs = [Z, ('s', Z), ALL1['b'], ALL2['a']] + EXTRA
    assert any(same(inst, sub(qf[2], {qf[1]: t})) for t in bs)
EXTRA = []
def closedterms(F, out):
    if F[0] in ('0', 's', 'eps') and not fr(F): out.append(F)
    for t in (F[2] if F[0] == 'P' else F[1:]):
        if isinstance(t, tuple): closedterms(t, out)
def j06():
    global axform
    def axform(i, F):
        if i > 1: return
        qf, inst = (F[1], F[2]) if i == 0 else (F[2], F[1]); assert qf[0] == ('all', 'ex')[i]
        T = [Z]; closedterms(inst, T); assert any(same(inst, sub(qf[2], {qf[1]: t})) for t in T)
    L = proofs([120, 700, 2500]); st = {}; n = e = 0
    for N in L:
        for s in CLOSED:
            E = remove(N, s, st); n += 1
            if not fr(N[1]): assert same(E, N[1]); e += 1
    assert st['all'] > 100 and st['ex'] > 100 and st['mp'] > 100
    return f"the statement on {len(L)} small proofs, three closed s each ({n} runs, {e} with a closed end formula, unchanged); steps met: {st}"
def lit(F, S, bd=frozenset()):
    """letter by letter; None if a letter is caught"""
    k = F[0]
    if k == 'v':
        t = F if F[1] in bd else S.get(F[1], F); return None if t != F and fr(t) & bd else t
    if k == '0': return F
    if k in BD:
        G = lit(F[2], S, bd | {F[1]}); return G and (k, F[1], G)
    if k == 'P':
        A = [lit(t, S, bd) for t in F[2]]
        if None in A: return None
        if F[1] in S: return lit(S[F[1]][1], dict(zip(S[F[1]][0], A)))
        return ('P', F[1], tuple(A))
    A = [lit(t, S, bd) for t in F[1:]]; return None if None in A else (k,) + tuple(A)
def j07():
    s = {'F': (('p',), ('ex', 'a', eq(a, v('p')))), 'b': Z}; T = imp(P('F', b), P('F', b)); S = ('all', 'a', imp(P('F', a), P('F', a)))
    assert lit(T, s) is not None and lit(S, s) is None and fr(sub(S, s)) == set()
    return "the example of the caught letter is right: admissible in the lower formula, caught in the premise, harmless after renaming"
def deep(F): return max([deep(t) for t in (F[2] if F[0] == 'P' else F[1:]) if isinstance(t, tuple)] or [0]) + (F[0] in BD)
def let(F, env=None):
    env = env or {}; k = F[0]
    if k == 'v': return env.get(F[1], F)
    if k == '0': return F
    if k in BD: y = f"x{deep(F[2])}"; return (k, y, let(F[2], {**env, F[1]: v(y)}))
    if k == 'P': return ('P', F[1], tuple(let(t, env) for t in F[2]))
    return (k,) + tuple(let(t, env) for t in F[1:])
def j08():
    for F in H:
        for s in CLOSED:
            W = let(sub(F, s)); assert same(W, sub(F, s))
            if W[0] == '>': assert W[1] == let(W[1]) and W[2] == let(W[2])
    K = ('ex', 'x', eq(x, a)); n = 0
    def inst(t): W = let(imp(('all', 'a', K), sub(K, {'a': t}))); return lit(W[1][2], {W[1][1]: t}) == W[2]
    assert inst(Z) and inst(('s', Z)) and not inst(let(('eps', 'b', eq(b, Z))))
    return "lettering by depth keeps detachments letter by letter, but an axiom with an eps term put in is then an instance only up to bound letters"
def ev(F, e, M, I):
    k = F[0]
    if k == 'v': return e[F[1]]
    if k == '0': return 0
    if k == '=': return ev(F[1], e, M, I) == ev(F[2], e, M, I)
    if k == 'P': return I[F[1]] if not F[2] else ev(F[2][0], e, M, I) in I[F[1]]
    if k == '>': return not ev(F[1], e, M, I) or ev(F[2], e, M, I)
    if k in ('all', 'ex'): return (all if k == 'all' else any)(ev(F[2], {**e, F[1]: m}, M, I) for m in M)
def j09():
    M = (0, 1); Is = [{'F': f, 'G': g} for f in (set(), {0}, {1}, {0, 1}) for g in (True, False)]
    A, B = P('G'), P('F', a); con = imp(A, ('all', 'a', B)); d = imp(('ex', 'a', B), A)
    for pr, co in ((imp(A, B), con), (imp(B, A), d)):
        assert all(ev(co, {}, M, I) for I in Is if all(ev(pr, {'a': m}, M, I) for m in M))
        assert any(ev(sub(pr, {'a': Z}), {}, M, I) and not ev(co, {}, M, I) for I in Is)
    return "both rules are sound on two things, and with 0 put for a in the premise both have a countermodel: there one must stop"
def j10():
    t = ('eps', 'b', eq(b, c)); F = imp(eq(t, t), P('G'))
    E = {can(sub(t, {'c': z})) for z in (Z, ('s', Z))}; assert len(E) == 2 and fr(sub(F, {'c': Z, 'G': ALL0['G']})) == set()
    return "one eps with a parameter, wanted for two values, gives two different closed eps terms"
if __name__ == '__main__':
    for i, f in enumerate((j01, j02, j03, j04, j05, j06, j07, j08, j09, j10), 1):
        try: print(f"J{i:02d} PASS {f()}", flush=True)
        except Exception as z: print(f"J{i:02d} FAIL {type(z).__name__} {str(z)[:150]}", flush=True)
