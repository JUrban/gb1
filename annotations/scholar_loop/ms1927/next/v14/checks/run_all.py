import sys, random, itertools, os
D = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [D, os.path.join(D, '..', 'tools')]
from calc import *
from collections import Counter
def raises(f, *x):
    try: f(*x)
    except (Capture, AssertionError): return True
    return False
OK = lambda S: (S[0], S[1], False)
a, b, c, x = map(V, 'abcx'); h = ('h', 0); F = lambda t: P('F', t); eq = lambda s, t: ('=', s, t)
al = lambda v, G: ('all', v, G); ex = lambda v, G: ('ex', v, G); one = num(1)

def k01():
    base = [F(a), F(x), eq(a, x), F(('eps', 'x', F(x))), F(('eps', 'a', eq(a, x))), imp(F(a), al('a', F(a)))]
    Hs = base + [q(v, G) for q in (al, ex) for v in 'ax' for G in base[:5]] + [al(v, ex(w, G)) for v in 'ax' for w in 'ax' for G in base[:4]]
    T = [None, Z, a, x, ('s', a), ('eps', 'x', eq(x, a)), ('eps', 'a', F(a))]
    PH = [None, T0, F(h), eq(h, a), eq(h, x), al('a', F(h)), al('x', eq(x, h)), ex('a', eq(a, x)), F(('eps', 'x', eq(x, h))), F(('eps', 'a', F(h))), F(x)]
    SS = [({k: v for k, v in (('a', s), ('x', t)) if v}, {'F': p} if p else {}, False) for s in T for t in T[:5] for p in PH]
    R = random.Random(5); n = cap = 0
    s1 = R.sample(SS, 75); s2 = R.sample(SS, 60)
    n2 = [nS(s) for s in s2]
    for G in Hs:
        nG = nl(G)
        for r in s1:
            nr = nS(r); nGr = nsub(nG, nr)
            try: Gr = raw(G, r)
            except Capture: Gr = None
            assert Gr is None or nl(Gr) == nGr
            i, v = free(G); r0 = ({k: t for k, t in r[0].items() if k in i}, {k: t for k, t in r[1].items() if k in v}, False)
            for s, ns in zip(s2, n2):
                if Gr is None: cap += 1; continue
                try: W = raw(Gr, s)
                except Capture: cap += 1; continue
                assert raw(G, comp(r0, s)) == W; n += 1
    assert n > 50000
    return f"two admissible substitutions one after the other = their composition, itself admissible: {n} triples ({cap} not admissible, passed over)"
def k02():
    R = random.Random(6)
    for i in range(20000):
        G = rform(R, 3); mk = lambda: nS(({v: rterm(R) for v in VN if R.random() < .7}, {'F': rform(R, 2, 1), 'A': rform(R, 1), 'B': rform(R, 1)}, False))
        r, s = mk(), mk(); assert nsub(nsub(nl(G), r), s) == nsub(nl(G), comp(r, s, nsub))
    return "the same without regard to the letters of bound variables, no condition: 20000 random triples (sample)"
def k03():
    p = ax('eq'); q = sub(p, {'a': Z}); q.f = eq(Z, Z); assert not check(q)
    g = N('gen', imp(F(a), al('a', F(a))), [N('x', imp(F(a), F(a)))], ('a', 'all')); assert not check(g)
    m = N('mp', F(a), [ax('refl'), ax('K')]); assert not check(m)
    assert raises(sub, ax('all'), {}, {'F': ex('a', eq(a, h))})
    bad = close(sub(ax('refl'), {'a': b}), CL); bad.f = eq(Z, one); assert good(bad) == 'axiom'
    return "the checker refuses a wrong substitution, detachment, quantifier rule, capture and leaf"
def rclosed(R): return {v: raw(rterm(R, 2, False), CL) for v in VN}, {}, True
def run(seed, n, rn, zs):
    R = random.Random(seed); C = Counter()
    for i in range(n):
        p = rproof(R, 9, True, rn); assert check(p)
        for S in (CL, rclosed(R)):
            E, cn = rounds(p, nS(S), nsub, zs)
            assert E.f == nsub(nl(p.f), nS(S))
            if closed(p.f): assert E.f == nl(p.f); C['closed'] += 1
            C['f'] += cn[0]; C['o'] += cn[1]
            for y in walk(E):                       # written with letters again: parts keep their writing
                W = write(y.f); assert nl(W) == y.f and closed(W)
                if y.kind == 'mp': assert write(y.up[1].f) == ('>', write(y.up[0].f), W)
            if not rn:                              # letter by letter, as page 88 has it
                try: E1 = close(p, S)
                except Capture: C['caught'] += 1; continue
                assert good(E1) is None and [nl(y.f) for y in walk(E1)] == [y.f for y in walk(E)]; C['letters'] += 1
        for q in walk(p): C[q.kind] += 1
    return C
def k04():
    C = run(1, 1200, False, (0, 2)); assert C['gen'] > 300 and C['ind'] > 100 and C['letters'] > 2000
    return f"1200 random proofs, no renaming: up to bound letters always in order ({C['f']} formulas, {C['o']} obstacles); letter by letter {C['letters']} in order and the same, {C['caught']} catch a variable (sample)"
def k05():
    C = run(2, 1200, True, (0, 1)); assert C['ren'] > 300
    return f"1200 random proofs that also rename bound variables ({C['ren']} times): in order, {C['f']} formulas, {C['o']} obstacles, {C['closed']} closed end formulas unchanged (sample)"
def ident(X): 
    st = lambda n, A_, B_, C_=T0: sub(ax(n), {}, {'A': A_, 'B': B_, 'C': C_}); XX = imp(X, X)
    return mp(st('K', X, X), mp(st('K', X, XX), st('S', X, XX, X)))
def k06():
    # (i) detachment: S = (a)(Fa -> Fa), T = Fb -> Fb, then (Ea)(a = .) for F in T only
    t = ident(F(a)); g = ident(T0); w = mp(t, sub(ax('K'), {}, {'A': t.f, 'B': g.f})); s = mp(g, gen(w, 'a'))
    T = mp(s, sub(ax('all'), {}, {'F': imp(F(h), F(h))})); p = sub(T, {}, {'F': ex('a', eq(a, h))})
    assert check(p) and T.f == imp(F(b), F(b)) and s.f == al('a', imp(F(a), F(a)))
    assert raises(close, p, CL); rounds(p, nS(CL), nsub, range(4))
    # (ii) renaming, then substitution: identified letter by letter the upper formula catches a variable
    p = sub(ren(ax('all'), imp(al('c', F(c)), F(b))), {}, {'F': ex('a', eq(a, h))}); assert check(p)
    assert raises(raw, p.up[0].up[0].f, p.x); E = close(p, nS(CL), nsub); assert good(E, nsub) is None
    q = imp(al('c', ex('a', eq(a, c))), ex('x', eq(x, Z))); L = [Z, one]      # inner letters differ on the two sides
    assert nl(q) == E.f and taut(expand(nl(q), L))
    return "two small proofs where 'the same replacements' letter by letter catch a variable; with other bound letters both go through"
def k07():
    p = ax('all'); half = raw(p.f, ({v: Z for v in 'abcx'}, {}, False)); assert free(half)[1] == {'F'}
    R = random.Random(8)
    for i in range(5000): G = rform(R, 3); W = raw(G, CL); assert closed(W)
    return "numerals alone leave the formula variable of a quantifier axiom; 0 with 0=0 closes every formula and is never caught (5000 formulas)"
def k08():
    from logic import valid_upto
    assert valid_upto("(A -> B(z)) -> (A -> (all a. B(a)))", 3) is not None
    assert valid_upto("(all a. (A -> B(a))) -> (A -> (all a. B(a)))", 3) is None
    assert valid_upto("(B(z) -> A) -> ((ex a. B(a)) -> A)", 3) is not None
    return "a numeral put for the variable of a quantifier rule destroys the inference (countermodels): there the procedure must stop"
def k09():
    pr = N('x', imp(P('A'), F(a))); g = gen(pr, 'a'); op = ({}, {'A': eq(a, Z)}, False)
    below = raw(g.f, op); above = raw(pr.f, op); assert 'a' in free(above[1])[0] and below == imp(eq(a, Z), al('a', F(a)))
    s = comp(op, CL); up = raw(pr.f, ({**s[0], 'a': a}, s[1], True)); assert 'a' not in free(up[1])[0] and 'a' in free(imp(up[1], raw(F(a), ({'a': a}, {}, False))))[0]
    assert raw(g.f, s) == imp(eq(Z, Z), al('a', T0))
    return "an open formula carried above a quantifier rule breaks its condition, a closed one does not"
def five():
    A0 = al('x', eq(x, Z)); R0 = eq(Z, Z); f = {'F': eq(h, Z)}
    l1 = ren(sub(ax('all'), {'b': ('s', a)}, f), imp(A0, eq(('s', a), Z)))
    l2 = gen(l1, 'a'); u = l2.f[2]
    l3 = sub(sub(ax('all'), {}, {'F': eq(('s', h), Z)}), {'b': Z}); K = eq(one, Z)
    st = lambda n, A_, B_, C_=T0: sub(ax(n), {}, {'A': A_, 'B': B_, 'C': C_})
    im = mp(l2, mp(mp(l3, st('K', l3.f, A0)), st('S', A0, u, K)))            # (x)(x=0) -> 1=0
    neg = sub(ax('succ'), {'a': Z}); r = mp(sub(ax('refl'), {'a': Z}), st('K', R0, imp(A0, K)))
    return mp(im, r), mp(neg, st('~', K, R0)), im
def k10():
    p, q, im = five()
    for y in (p, q, im):
        assert check(y); rounds(y, nS(CL), nsub, range(6))
    return "the proof of n18 with a'=0 above the rule: free variables go, in the end piece and above it for a=0..5; its gap is not here but in the list for the expansion"
def k11():
    R = random.Random(11); n = m = 0
    for i in range(2500):
        E = close(rproof(R, 8, False, True, 90), nS(CL), nsub); W = list(walk(E))
        Q = [y for y in W if y.kind == 'inst' and y.x[0] in ('all', 'ex')]
        L = sorted({y.x[1][0].get('b', Z) for y in Q}, key=repr)[:4] or [Z]
        for y in Q:
            if y.x[1][0].get('b', Z) not in L: continue
            t = taut(expand(y.f, L), 9)
            if t is None: m += 1
            else: assert t; n += 1
    assert n > 1000
    # with a variable in a term the order matters
    B = nl(al('c', eq(c, a))); L = [('s', a), Z]; s = ({'a': ('s', a)}, {}, False)
    assert expand(nsub(B, s), L) != nsub(expand(B, L), s)
    L = [one, Z]; s = ({'a': one}, {}, False); assert expand(nsub(B, s), L) == nsub(expand(B, L), s)
    return f"after the removal every quantifier axiom of the end piece expands to an identity: {n} (sample; {m} too long); with a variable in a term the order matters"
def k12():
    t = ('eps', 'b', eq(b, c)); p = sub(ax('refl'), {'a': t})
    p1, p2 = sub(p, {'c': Z}), sub(p, {'c': one}); q = mp(p2, mp(p1, sub(ax('&'), {}, {'A': p1.f, 'B': p2.f})))
    assert check(q)
    def eps(G):
        s = {G} if G[0] == 'eps' else set()
        for u in (G[2] if G[0] == 'P' else G[1:]):
            if isinstance(u, tuple): s |= eps(u)
        return s
    E = close(q, CL); assert good(E) is None and len(eps(p.f)) == 1 and len(set().union(*(eps(y.f) for y in walk(E)))) == 2
    assert all(closed(u) for y in walk(E) for u in eps(y.f))
    return "one eps term with a parameter can become two by the removal: 'only one eps' (page 99) must be counted afterwards"
if __name__ == '__main__':
    for i, k in enumerate((k01, k02, k03, k04, k05, k06, k07, k08, k09, k10, k11, k12), 1):
        try: print(f"K{i:02d} PASS {k()}", flush=True)
        except Exception as z: print(f"K{i:02d} FAIL {type(z).__name__} {str(z)[:200]}", flush=True)
