"""Derivations.  Every line is proved from the axioms and earlier lines named in it; a line proved for arbitrary class
names m, n, R, S and arbitrary things a, c may be used with any terms in their place (Kit.use)."""
import time
from fol import prove, subt, ATOM
from theory import *
def fsub(f, s):
    if f[0] in ATOM: return (f[0],) + tuple(subt(x, s) for x in f[1:])
    if f[0] in ('all', 'ex'): assert not {v for v, _ in f[1]} & set(s); return (f[0], f[1], fsub(f[2], s))
    return (f[0],) + tuple(fsub(g, s) for g in f[1:])
def ax(name, *terms):
    """an axiom, its class variables (and for III1 the thing a) replaced by the given terms"""
    f = AX[name]
    if terms: f = fsub(f[2], dict(zip([v for v, _ in f[1]], terms)))
    return f
def split(g):
    """goals that together say the same as g"""
    if g[0] == '&': return [x for h in g[1:] for x in split(h)]
    if g[0] == '<->': return [('->', g[1], g[2]), ('->', g[2], g[1])]
    if g[0] == '->': return [('->', g[1], h) for h in split(g[2])]
    if g[0] == 'all': return [('all', g[1], h) for h in split(g[2])]
    return [g]
def flat(f): return [x for g in f[1:] for x in flat(g)] if f[0] == '&' else [f]
def detach(hyps, goal):
    """suppositions of the goal become hypotheses; A -> B with every member of A at hand gives B (detachment, sign for sign)"""
    H1 = [x for h in hyps for x in flat(h)]
    while goal[0] == '->': H1 += flat(goal[1]); goal = goal[2]
    used = []; go = True
    while go:
        go = False
        for h in H1:
            if h[0] == '->' and all(x in H1 for x in flat(h[1])):
                used += flat(h[1]); H1.remove(h); H1 += [x for x in flat(h[2]) if x not in H1]; go = True; break
    return H1, [x for x in H1 if x not in used], goal
def attempt(hyps, goal):
    """several bounded searches: first without the suppositions already used up, then with all"""
    full, few, g = detach(hyps, goal)
    if g in full: return 0
    for H1, deep, cap, lim in ((few, False, 14, 60), (full, False, 14, 60), (few, True, 16, 100), (full, True, 16, 100),
                               (few, False, 24, 800), (full, False, 24, 800)):
        try: q = prove(H1, g, deep=deep, cap=cap, limit=lim)
        except TimeoutError: q = None
        if q: return q['instances']
    return None
class Kit:
    def __init__(s): s.L = {}; s.log = []
    def line(s, name, params, hyps, goal):
        """hyps: formulas from ax() and use(); the goal carries its own suppositions"""
        t = time.time()
        r = 0
        for g in split(goal):
            q = attempt(hyps, g)
            if q is None: r = None; break
            r += q
        s.log.append((name, r, time.time() - t))
        if r is not None: s.L[name] = (params.split(), goal)
        return r
    def use(s, name, *terms):
        p, g = s.L[name]; assert len(p) == len(terms)
        return fsub(g, dict(zip(p, terms)))
def cut(m, n): return ('cut', m, n)
def un(m, n): return ('un', m, n)
def rest(m, n): return ('rest', m, n)
def dom(m): return ('dom', m)
def conv(m): return ('conv', m)
def prod(m, n): return ('prod', m, n)
def sg(a): return ('sg', a)
def rho(R): return conv(('al', R))
V = dom(D)
def star(a): return dom(cut(EP, prod(V, sg(a))))
def basics(K):
    U = K.use
    K.line('prod', 'm n', [ax('III6', 'm', 'n')], an(pairs(prod('m', 'n')),
        al('x y', iff(H(pr('x', 'y'), prod('m', 'n')), an(H('x', 'm'), H('y', 'n'))))))
    K.line('diag', '', [ax('III3')], an(pairs(D), al('x y', iff(H(pr('x', 'y'), D), eq('x', 'y')))))
    K.line('eps', '', [ax('III4')], an(pairs(EP), al('x y', iff(H(pr('x', 'y'), EP), E('x', 'y')))))
    K.line('conv', 'R', [ax('III5c', 'R')], imp(pairs('R'), an(pairs(conv('R')),
        al('x y', iff(H(pr('x', 'y'), conv('R')), H(pr('y', 'x'), 'R'))))))
    K.line('V', '', [U('diag'), ax('III5d', D)], al('x', H('x', V)))
def separation(K):
    U = K.use; P = cut(EP, prod(V, sg('a'))); T = rest(star('a'), 'm')
    R = un(cut(D, prod('m', 'm')), prod(T, sg('c')))
    inc = al('y', imp(H('y', 'm'), E('y', 'a')))
    K.line('S1', 'a', [U('eps'), U('prod', V, sg('a')), U('V'), ax('III2c', EP, prod(V, sg('a'))), ax('III1', 'a')],
        imp(A('a'), an(pairs(P), al('x y', iff(H(pr('x', 'y'), P), an(E('x', 'y'), eq('y', 'a')))))))
    K.line('S2', 'a', [U('S1', 'a'), ax('III5d', P)], imp(A('a'), al('x', iff(H('x', star('a')), E('x', 'a')))))
    K.line('S3', 'a m', [U('S2', 'a'), ax('III2r', star('a'), 'm')],
        imp(an(A('a'), inc), al('y', iff(H('y', T), an(E('y', 'a'), no(H('y', 'm')))))))
    K.line('S4', 'a m c', [ax('III2u', cut(D, prod('m', 'm')), prod(T, sg('c'))), ax('III2c', D, prod('m', 'm')), U('diag'), U('prod', T, sg('c'))],
        pairs(R))
    K.line('S5', 'a m c', [U('S3', 'a', 'm'), ax('III2u', cut(D, prod('m', 'm')), prod(T, sg('c'))), ax('III2c', D, prod('m', 'm')),
        U('diag'), U('prod', 'm', 'm'), U('prod', T, sg('c')), ax('III1', 'c'), ax('typ')],
        imp(an(A('a'), H('c', 'm'), inc), al('x y', iff(H(pr('x', 'y'), R),
            ('|', an(H('x', 'm'), eq('y', 'x')), an(E('x', 'a'), no(H('x', 'm')), eq('y', 'c')))))))
    pre = an(A('a'), H('c', 'm'), inc)
    s5 = [U('S5', 'a', 'm', 'c'), ax('typ')]
    K.line('S6', 'a m c', s5, imp(pre, al('x', iff(ex('y', H(pr('x', 'y'), R)), E('x', 'a')))))
    K.line('S7', 'a m c', s5, imp(pre, al('x y z', imp(an(H(pr('x', 'y'), R), H(pr('x', 'z'), R)), eq('y', 'z')))))
    K.line('S8', 'a m c', s5, imp(pre, al('x y', imp(H(pr('x', 'y'), R), A('y')))))
    K.line('S9', 'a m c', s5, imp(pre, al('y', iff(ex('x', H(pr('x', 'y'), R)), H('y', 'm')))))
    concl = ex('b', an(A('b'), al('y', iff(H('y', 'm'), E('y', 'b')))))
    # IV 2) for this R; its five clauses are S4, S6, S7, S8 and A(a)
    K.line('S10a', 'a m c', [IV2(R, 'a'), U('S4', 'a', 'm', 'c'), U('S6', 'a', 'm', 'c'), U('S7', 'a', 'm', 'c'), U('S8', 'a', 'm', 'c')],
        imp(pre, IV2(R, 'a')[2]))
    K.line('S10b', 'a m c', [U('S10a', 'a', 'm', 'c'), U('S9', 'a', 'm', 'c')],
        imp(pre, ex('b', an(A('b'), al('y', iff(E('y', 'b'), H('y', 'm')))))))
    K.line('S10', 'a m c', [U('S10b', 'a', 'm', 'c')], imp(pre, concl))
    K.line('S11', 'm', [ax('I1')], imp(al('y', no(H('y', 'm'))), concl))
    # S10 holds for every c, S12a for every a: used here under a quantifier
    K.line('S12a', 'a m', [al('q', U('S10', 'a', 'm', 'q')), U('S11', 'm')], imp(an(A('a'), inc), concl))
    K.line('S12', 'm', [al('p', U('S12a', 'p', 'm'))],
        imp(ex('x', an(A('x'), al('y', imp(H('y', 'm'), E('y', 'x'))))), concl))
def simplify(K):
    U = K.use
    K.line('union', 'm n', [U('V'), ax('III2r', V, 'm'), ax('III2r', V, 'n'), ax('III2c', rest(V, 'm'), rest(V, 'n')),
        ax('III2r', V, cut(rest(V, 'm'), rest(V, 'n')))],
        al('y', iff(H('y', rest(V, cut(rest(V, 'm'), rest(V, 'n')))), ('|', H('y', 'm'), H('y', 'n')))))
    K.line('range', 'R', [U('conv', 'R'), ax('III5d', conv('R'))],
        imp(pairs('R'), al('x', iff(H('x', dom(conv('R'))), ex('y', H(pr('y', 'x'), 'R'))))))
    K.line('al', 'R', [ax('r10', 'R')], imp(triples('R'), an(pairs(('al', 'R')),
        al('u', imp(H('u', ('al', 'R')), ex('x y z', eq('u', pr('x', pr('y', 'z')))))),
        al('x y z', iff(H(pr('x', pr('y', 'z')), ('al', 'R')), H(pr(pr('x', 'y'), 'z'), 'R'))))))
    rl = al('x y z', iff(H(pr(pr('y', 'z'), 'x'), rho('R')), H(pr(pr('x', 'y'), 'z'), 'R')))
    K.line('rho1', 'R', [U('al', 'R'), U('conv', ('al', 'R'))], imp(triples('R'), rl))
    K.line('rho2', 'R', [U('al', 'R'), U('conv', ('al', 'R'))], imp(triples('R'), triples(rho('R'))))
    K.line('trip', 'R', [], imp(triples('R'), pairs('R')))
    r = lambda S: [U('rho1', S), U('rho2', S), U('trip', rho(S))]
    in3 = H(pr(pr('x', 'y'), 'z'), 'R'); u3 = eq('u', pr(pr('x', 'y'), 'z'))
    K.line('7) (y,z)', 'R', r('R') + [ax('III5d', rho('R'))],
        imp(triples('R'), al('u', iff(H('u', dom(rho('R'))), ex('x y z', an(eq('u', pr('y', 'z')), in3))))))
    W = dom(rho(rho('R')))
    K.line('7) (z,x)', 'R', r('R') + r(rho('R')) + [ax('III5d', rho(rho('R')))],
        imp(triples('R'), al('u', iff(H('u', W), ex('x y z', an(eq('u', pr('z', 'x')), in3))))))
    K.line('Wpairs', 'R', [U('7) (z,x)', 'R')], imp(triples('R'), pairs(W)))
    K.line('Wconv', 'R', [U('Wpairs', 'R'), ax('III5c', W)], imp(triples('R'),
        al('u', iff(H('u', conv(W)), ex('x y', an(eq('u', pr('x', 'y')), H(pr('y', 'x'), W)))))))
    K.line('Wpr', 'R', [U('7) (z,x)', 'R')], imp(triples('R'), al('x z', iff(H(pr('z', 'x'), W), ex('y', in3)))))
    K.line('7) (x,z)', 'R', [U('Wpr', 'R'), U('Wconv', 'R')],
        imp(triples('R'), al('u', iff(H('u', conv(W)), ex('x y z', an(eq('u', pr('x', 'z')), in3))))))
    K.line('mxV', 'm', [U('prod', 'm', V), U('V')], imp(pairs('m'), an(triples(prod('m', V)),
        al('x y z', iff(H(pr(pr('x', 'y'), 'z'), prod('m', V)), H(pr('x', 'y'), 'm'))))))
    Q = prod('m', V); C2 = rho(rho(Q)); Q1 = prod(conv('m'), V); C1 = rho(Q1)
    K.line('8) cylinder (y,z)', 'm', [U('mxV', 'm')] + r(Q) + r(rho(Q)),
        imp(pairs('m'), al('x y z', iff(H(pr(pr('x', 'y'), 'z'), C2), H(pr('y', 'z'), 'm')))))
    K.line('8) cylinder (x,z)', 'm', [U('mxV', conv('m')), U('conv', 'm')] + r(Q1),
        imp(pairs('m'), al('x y z', iff(H(pr(pr('x', 'y'), 'z'), C1), H(pr('x', 'z'), 'm')))))
    for nm, C, w in (('8) (x,z)', C1, pr('x', 'z')), ('8) (y,z)', C2, pr('y', 'z'))):
        K.line(nm, 'R m', [U('8) cylinder ' + nm[3:], 'm'), ax('III2c', 'R', C)], imp(an(triples('R'), pairs('m')),
            al('u', iff(H('u', cut('R', C)), ex('x y z', an(u3, in3, H(w, 'm')))))))
def literal(K):
    """IV 2) word for word, with pairs that are no sets: gives A((0,0))"""
    U = K.use; o = 'o'; U1 = prod(sg(o), sg(o)); R = prod(sg(o), U1)
    known = an(A(o), A('s'), al('y', iff(E('y', 's'), eq('y', o))))
    K.line('X1', 'o s', [ax('III1', o), U('prod', sg(o), sg(o)), U('prod', sg(o), U1)],
        imp(known, an(pairs(R), al('x y', iff(H(pr('x', 'y'), R), an(eq('x', o), eq('y', pr(o, o))))))))
    f = IV2(R, 's', False)
    K.line('X2', 'o s', [U('X1', 'o', 's')], imp(known, f[1]))
    K.line('X3', 'o s', [U('X2', 'o', 's'), U('X1', 'o', 's'), ax('typ')], imp(an(known, f), A(pr(o, o))))
def supplement(K):
    """the pair {{x},{0,{y}}} determines x and y; and when all things are sets IV 2) needs no repair"""
    one = lambda s, x: al('u', iff(E('u', s), eq('u', x))); U = K.use; two = lambda s, x, y: al('u', iff(E('u', s), ('|', eq('u', x), eq('u', y))))
    zero = al('u', no(E('u', 'o'))); N = 'o x y s t q v w S T Q p'
    K.line('Y0', 'o x s w T Q', [], imp(an(zero, one('s', 'x'), one('T', 'w'), two('Q', 'o', 'T')), no(eq('s', 'Q'))))
    d1 = [one('s', 'x'), one('t', 'y'), two('q', 'o', 't'), two('p', 's', 'q')]
    d2 = [one('S', 'v'), one('T', 'w'), two('Q', 'o', 'T'), two('p', 'S', 'Q')]
    al12 = an(zero, *d1, *d2); a = U('Y0', 'o', 'x', 's', 'w', 'T', 'Q'); b = U('Y0', 'o', 'v', 'S', 'y', 't', 'q')
    K.line('Ya', N, [a, b], imp(al12, an(no(eq('s', 'Q')), no(eq('S', 'q')))))
    K.line('Yb', 's q S Q p', [], imp(an(two('p', 's', 'q'), two('p', 'S', 'Q'), no(eq('s', 'Q')), no(eq('S', 'q'))), an(eq('s', 'S'), eq('q', 'Q'))))
    n = N.split(); bc = U('Yb', 's', 'q', 'S', 'Q', 'p')
    K.line('Yc', N, [U('Ya', *n), bc], imp(al12, an(eq('s', 'S'), eq('q', 'Q'))))
    K.line('Yd', 'x s v S', [], imp(an(one('s', 'x'), one('S', 'v'), eq('s', 'S')), eq('x', 'v')))
    K.line('Ye', 'o y t q w T Q', [], imp(an(zero, one('t', 'y'), one('T', 'w'), two('q', 'o', 't'), two('Q', 'o', 'T'), eq('q', 'Q')), eq('t', 'T')))
    K.line('Y1', N, [U('Yc', *n), U('Yd', 'x', 's', 'v', 'S')], imp(al12, eq('x', 'v')))
    K.line('Yf', N, [U('Yc', *n), U('Ye', 'o', 'y', 't', 'q', 'w', 'T', 'Q')], imp(al12, eq('t', 'T')))
    K.line('Y2', N, [U('Yf', *n), U('Yd', 'y', 't', 'w', 'T')], imp(al12, eq('y', 'w')))
    sets = al('x', A('x'))
    K.line('Y3a', 'R', [], imp(sets, al('x y', imp(H(pr('x', 'y'), 'R'), A('y')))))
    K.line('Y3', 'R a', [U('Y3a', 'R')], imp(an(sets, IV2('R', 'a', True)), IV2('R', 'a', False)))
