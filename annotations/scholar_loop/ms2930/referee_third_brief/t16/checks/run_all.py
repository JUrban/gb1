"""Referee's own checks; no code of the first reader and none of tools/ is used.
Formulas: ('at',name,args) ('n',f) ('&',f,g) ('v',f,g) ('>',f,g) ('=',f,g) ('A',x,f) ('E',x,f).  Bound letters: x,y,z,w; free: others.
Contexts carry the place-holder ('at','H',args)."""
import itertools, random
N = 0; BAD = 0
def J(ok, t):
    global N, BAD
    N += 1; BAD += not ok
    print(f"J{N:02d} {'PASS' if ok else 'FAIL'} {t}")
BIN = '&v>='; BV = set('xyzw')
def at(n, *a): return ('at', n, a)
def sub(f, m):
    k = f[0]
    if k == 'at': return ('at', f[1], tuple(m.get(t, t) for t in f[2]))
    if k == 'n': return ('n', sub(f[1], m))
    if k in BIN: return (k, sub(f[1], m), sub(f[2], m))
    return (k, f[1], sub(f[2], {a: b for a, b in m.items() if a != f[1]}))
def plug(K, X, ps):
    k = K[0]
    if k == 'at': return sub(X, dict(zip(ps, K[2]))) if K[1] == 'H' else K
    if k == 'n': return ('n', plug(K[1], X, ps))
    if k in BIN: return (k, plug(K[1], X, ps), plug(K[2], X, ps))
    return (k, K[1], plug(K[2], X, ps))
def lets(f):
    k = f[0]
    if k == 'at': return set(f[2])
    if k == 'n': return lets(f[1])
    if k in BIN: return lets(f[1]) | lets(f[2])
    return {f[1]} | lets(f[2])
def form(f):
    """p. 63 r17-r21 read as a generation: (x)A(x) comes from a formula A(a) that does not contain x"""
    k = f[0]
    if k == 'at': return not set(f[2]) & BV
    if k == 'n': return form(f[1])
    if k in BIN: return form(f[1]) and form(f[2])
    g = sub(f[2], {f[1]: 'new'})
    return f[1] in BV and f[1] not in lets(g) and form(g)
def ev(f, D, I, e):
    k = f[0]
    if k == 'at': return I[f[1]][tuple(e[t] for t in f[2])]
    if k == 'n': return not ev(f[1], D, I, e)
    if k in BIN:
        p, q = ev(f[1], D, I, e), ev(f[2], D, I, e)
        return (p and q) if k == '&' else (p or q) if k == 'v' else (not p or q) if k == '>' else p == q
    g = (ev(f[2], D, I, {**e, f[1]: d}) for d in range(D))
    return all(g) if k == 'A' else any(g)
def hasH(f): return f[1] == 'H' if f[0] == 'at' else any(hasH(g) for g in f[1:] if isinstance(g, tuple))
def layer(fs, gs): return fs + [('n', f) for f in fs] + [(o, f, g) for o in BIN for f in fs for g in gs]

# 1 the statement, propositional: all contexts to depth 2, as an implication
h, c, d = at('H'), at('C'), at('D'); l1 = layer([h, c, d], [h, c, d])
l2 = [K for K in dict.fromkeys(layer(l1, l1)) if hasH(K)]; A, B = at('A'), at('B'); bad = 0
for K in l2:
    F, G = plug(K, A, ()), plug(K, B, ())
    for v in itertools.product((False, True), repeat=4):
        I = {n: {(): b} for n, b in zip('ABCD', v)}
        bad += v[0] == v[1] and ev(F, 1, I, {}) != ev(G, 1, I, {})
J(bad == 0, f"(A~B)->(K[A]~K[B]) by truth tables: all {len(l2)} contexts in H, C, D to depth 2, {bad} counterexamples")

# contexts with quantifiers
def quant(fs): return [(q, x, sub(f, {a: x})) for q in 'AE' for a, x in (('a', 'x'), ('b', 'y')) for f in fs if x not in lets(f)]
base = [at('H', 'a'), at('H', 'b'), at('R', 'a', 'b')]
q1 = layer(base, base) + quant(base); q2 = quant(q1) + layer(q1, base); q3 = quant(q2)
CX = [K for K in dict.fromkeys(q1 + q2 + q3) if hasH(K)]
pairs = [(('n', ('A', 'z', ('n', at('R', 'z', 'a')))), ('E', 'z', at('R', 'z', 'a')), ('a',)),
         (('E', 'z', at('R', 'z', 'a')), ('E', 'w', at('R', 'w', 'a')), ('a',)),
         (('>', at('P', 'a'), at('R', 'a', 'c')), ('v', ('n', at('P', 'a')), at('R', 'a', 'c')), ('a',))]
def structs(D, rnd=None):
    one, two = [(i,) for i in range(D)], list(itertools.product(range(D), repeat=2))
    if rnd is None:
        for p in itertools.product((False, True), repeat=len(one)):
            for r in itertools.product((False, True), repeat=len(two)): yield {'P': dict(zip(one, p)), 'R': dict(zip(two, r))}
    else:
        for _ in range(rnd): yield {'P': {t: R.random() < .5 for t in one}, 'R': {t: R.random() < .5 for t in two}}
R = random.Random(1616); bad = cnt = nf = 0; S2 = list(structs(2))
for K in CX:
    for X, Y, ps in pairs:
        F, G = plug(K, X, ps), plug(K, Y, ps)
        if not (form(F) and form(G)): nf += 1; continue
        cnt += 1
        for I in R.sample(S2, 4) + list(structs(3, 1)):
            D = 2 if len(I['P']) == 2 else 3; e = {t: R.randrange(D) for t in 'abc'}
            bad += ev(F, D, I, e) != ev(G, D, I, e)
J(bad == 0 and cnt > 3000, f"with quantifiers: {cnt} replacements ({len(CX)} contexts, 3 pairs with signs of their own), sampled things 2 and 3: {bad} counterexamples")

# 2 the words in case 7 that carry no reason: K1(a)[A] = F1(a), again a formula, x not in it
ok = tot = 0
for K in CX:
    if K[0] in 'AE':
        for X, Y, ps in pairs:
            for Z in (X, Y):
                F = plug(K, Z, ps)
                if form(F):
                    tot += 1; g = plug(sub(K[2], {K[1]: 'n1'}), Z, ps)
                    ok += g == sub(F[2], {K[1]: 'n1'}) and form(g) and K[1] not in lets(g) and sub(g, {'n1': K[1]}) == F[2]
J(ok == tot and tot > 1000, f"case 7: putting in and taking the new letter commute, the result is a formula without x, and (x) leads back: {ok} of {tot}")

# 3 an own derivation checker (truth-functional consequence of earlier lines, axioms, schemata, insertion) and builder
def atoms(f, s):
    if f[0] == 'n': atoms(f[1], s)
    elif f[0] in BIN: atoms(f[1], s); atoms(f[2], s)
    else: s.add(f)
def pv(f, v): return v[f] if f in v else (not pv(f[1], v)) if f[0] == 'n' else \
    {'&': lambda p, q: p and q, 'v': lambda p, q: p or q, '>': lambda p, q: not p or q, '=': lambda p, q: p == q}[f[0]](pv(f[1], v), pv(f[2], v))
def cons(ps, f):
    s = set(); [atoms(p, s) for p in ps + [f]]; s = list(s)
    assert len(s) <= 12
    return all(pv(f, v) for v in (dict(zip(s, b)) for b in itertools.product((False, True), repeat=len(s))) if all(pv(p, v) for p in ps))
def check(L, given):
    for n, (f, r) in enumerate(L):
        if not form(f): return False
        if r[0] == 'given': ok = f == given
        elif r[0] == 'taut': ok = all(i < n for i in r[1]) and cons([L[i][0] for i in r[1]], f)
        elif r[0] == 'ins': ok = r[1] < n and not set(r[2].values()) & BV and f == sub(L[r[1]][0], r[2])
        elif r[0] == 'axA': ok = f[0] == '>' and f[1][0] == 'A' and r[1] not in BV and f[2] == sub(f[1][2], {f[1][1]: r[1]})
        elif r[0] == 'axE': ok = f[0] == '>' and f[2][0] == 'E' and r[1] not in BV and f[1] == sub(f[2][2], {f[2][1]: r[1]})
        else:
            i, a = r[1:]; p = L[i][0]; m = 2 if r[0] == 'rA' else 1; o = 3 - m
            ok = i < n and p[0] == f[0] == '>' and f[m][0] == r[0][1] and f[o] == p[o] and a not in lets(p[o]) \
                and f[m][1] not in lets(p[m]) and f[m][2] == sub(p[m], {a: f[m][1]})
        if not ok: return False
    return True
def build(K, X, Y, ps, new=None):
    L = [(('=', X, Y), ('given',))]; k = [0]
    def add(f, r): L.append((f, r)); return len(L) - 1
    def go(K):
        F, G = plug(K, X, ps), plug(K, Y, ps); g = ('=', F, G)
        if not hasH(K): return add(g, ('taut', []))
        if K[0] == 'at': return add(g, ('ins', 0, dict(zip(ps, K[2]))))
        if K[0] == 'n': return add(g, ('taut', [go(K[1])]))
        if K[0] in BIN: i = go(K[1]); return add(g, ('taut', [i, go(K[2])]))
        k[0] += 1; a = new or f"n{k[0]}"; i = go(sub(K[2], {K[1]: a})); half = []
        for U, V in ((F, G), (G, F)):
            u, v = sub(U[2], {K[1]: a}), sub(V[2], {K[1]: a})
            if K[0] == 'A':
                j = add(('>', U, u), ('axA', a)); j = add(('>', U, v), ('taut', [i, j]))
            else:
                j = add(('>', v, V), ('axE', a)); j = add(('>', u, V), ('taut', [i, j]))
            half.append(add(('>', U, V), ('r' + K[0], j, a)))
        return add(g, ('taut', half))
    go(K); return L
P1, Q1 = at('A', 'a'), at('B', 'a'); g = ('=', P1, Q1)
ok = 0
for K in CX:
    L = build(K, P1, Q1, ('a',)); ok += check(L, g) and L[-1][0] == ('=', plug(K, P1, ('a',)), plug(K, Q1, ('a',)))
J(ok == len(CX), f"own builder and own checker: K[A]~K[B] derived from A(a)~B(a) for {ok} of {len(CX)} contexts")
K = ('A', 'x', at('R', 'x', 'a')); K = ('A', 'x', ('&', at('H', 'x'), at('R', 'x', 'a')))
J(check(build(K, P1, Q1, ('a',)), g) and not check(build(K, P1, Q1, ('a',), 'a'), g), "case 7 needs the new letter: with a letter already in K the same lines are refused")

# 4 one-sided cases really give the two-sided one, with nothing but the listed links
F1, G1, F2, G2 = (at(n) for n in ('F1', 'G1', 'F2', 'G2')); bad = 0
for o in '&v':
    ch = [('=', (o, F1, F2), (o, G1, F2)), ('=', (o, G1, F2), (o, F2, G1)), ('=', (o, F2, G1), (o, G2, G1)), ('=', (o, G2, G1), (o, G1, G2))]
    use = [[('=', F1, G1)], [], [('=', F2, G2)], []]
    bad += sum(not cons(u, x) for u, x in zip(use, ch)) + (not cons(ch, ('=', (o, F1, F2), (o, G1, G2)))) + cons(use[0], ch[2])
J(bad == 0, "cases 3, 4: each link of the chain and the join hold; the third link needs F2~G2 (the other induction hypothesis)")

# 5 the conditions
Rya, Rxa = ('E', 'y', at('R', 'y', 'a')), ('E', 'x', at('R', 'x', 'a')); K = ('A', 'x', at('H', 'x'))
same = all(ev(Rya, 2, I, {'a': i}) == ev(Rxa, 2, I, {'a': i}) for I in S2 for i in (0, 1))
F, G = plug(K, Rya, ('a',)), plug(K, Rxa, ('a',))
J(same and form(F) and not form(G) and any(ev(F, 2, I, {}) != ev(G, 2, I, {}) for I in S2), "condition 2: with x in B(a) the result is no formula, and read as one it is false for 2 things")
bad = [(u, v) for u in itertools.product((0, 1), repeat=2) for v in itertools.product((0, 1), repeat=2) if u[0] == v[0] and all(u) != all(v)]
J(len(bad) > 0, "condition 3: A(a)~B(a) at one a does not give (x)A(x)~(x)B(x): 2 things refute the implication")
print(f"{N - BAD} of {N} pass")
