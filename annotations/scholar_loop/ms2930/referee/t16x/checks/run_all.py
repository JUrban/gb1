"""Referee's checks. Own representation, own evaluator, own derivation checker and builder; the first reader's code is
used only in J09, to show what it does. Formulas: ('p',name,args) ('~',f) (op,f,g) with op & v > =, ('A',x,f) ('E',x,f)."""
import itertools as I, random, os, sys
n = 0
def J(ok, t):
    global n; n += 1; print(f"J{n:02d} {'PASS' if ok else 'FAIL'} {t}")
OPS = {'&': lambda x, y: x and y, 'v': lambda x, y: x or y, '>': lambda x, y: (not x) or y, '=': lambda x, y: x == y}
bound = lambda t: t[0] in 'xyzu'
p = lambda s, *a: ('p', s, a)
N = lambda f: ('~', f)
def sub(f, m):                                  # letters by letters; a bound occurrence is left alone
    if f[0] == 'p': return ('p', f[1], tuple(m.get(t, t) for t in f[2]))
    if f[0] in 'AE': return (f[0], f[1], sub(f[2], {k: v for k, v in m.items() if k != f[1]}))
    return (f[0],) + tuple(sub(g, m) for g in f[1:])
def lets(f):
    if f[0] == 'p': return set(f[2])
    if f[0] in 'AE': return {f[1]} | lets(f[2])
    return set().union(*map(lets, f[1:]))
def wf(f, ov=()):
    if f[0] == 'p': return all(t in ov for t in f[2] if bound(t))
    if f[0] in 'AE': return f[1] not in ov and wf(f[2], ov + (f[1],))
    return all(wf(g, ov) for g in f[1:])
def plug(K, X, args):                           # H(t..) -> X(t..), textual
    if K[0] == 'p': return sub(X, dict(zip(args, K[2]))) if K[1] == 'H' else K
    if K[0] in 'AE': return (K[0], K[1], plug(K[2], X, args))
    return (K[0],) + tuple(plug(g, X, args) for g in K[1:])
def has(K): return K[1] == 'H' if K[0] == 'p' else has(K[2]) if K[0] in 'AE' else any(map(has, K[1:]))
def ev(f, D, M, e):
    k = f[0]
    if k == 'p': return tuple(e[t] for t in f[2]) in M[f[1]]
    if k == '~': return not ev(f[1], D, M, e)
    if k == 'A': return all(ev(f[2], D, M, {**e, f[1]: d}) for d in D)
    if k == 'E': return any(ev(f[2], D, M, {**e, f[1]: d}) for d in D)
    return bool(OPS[k](ev(f[1], D, M, e), ev(f[2], D, M, e)))
def taut(f):
    at = sorted({g for g in walk(f) if g[0] == 'p'})
    return all(ev(f, (), {a[1]: ({()} if v else set()) for a, v in zip(at, vs)}, {}) for vs in I.product((0, 1), repeat=len(at)))
def walk(f):
    yield f
    for g in f[1:]:
        if isinstance(g, tuple) and f[0] != 'p': yield from walk(g)

# --- 1 propositional statement itself
H, C, A, B, D = (p(s) for s in 'HCABD')
def layer(fs, gs=None): return fs + [N(f) for f in fs] + [(o, f, g) for o in OPS for f in fs for g in (gs or fs)]
c2 = [K for K in layer(layer([H, C])) if has(K)]; c2 = list(dict.fromkeys(c2))
imp = lambda K: ('>', ('=', A, B), ('=', plug(K, A, ()), plug(K, B, ())))
J(len(c2) == 1471 and all(taut(imp(K)) for K in c2), f"(A~B)->(K[A]~K[B]) is a tautology for all {len(c2)} contexts in H, C to depth 2 (the reader's count is complete)")
r = random.Random(7)
def rp(d): return r.choice([H, H, C, D]) if d == 0 else N(rp(d - 1)) if r.random() < .25 else (r.choice('&v>='), rp(d - 1), rp(r.randrange(d)))
rs = [K for K in (rp(6) for _ in range(300)) if has(K)]
J(all(taut(imp(K)) for K in rs), f"the same for {len(rs)} random contexts of depth 6")
sc = [('>', ('=', A, B), ('=', ('&', A, C), ('&', B, C))), ('>', ('=', A, B), ('=', ('v', A, C), ('v', B, C))), ('>', ('=', A, B), ('=', N(A), N(B))),
      ('=', ('&', A, B), ('&', B, A)), ('=', ('v', A, B), ('v', B, A)), ('=', ('>', A, B), ('v', N(A), B)), ('=', ('=', A, B), ('&', ('>', A, B), ('>', B, A))),
      ('=', A, A), ('>', ('=', A, B), ('=', B, A)), ('>', ('=', A, B), ('>', ('=', B, C), ('=', A, C))), ('>', ('>', A, B), ('>', ('>', B, C), ('>', A, C))),
      ('>', ('=', A, B), ('>', A, B)), ('>', ('>', A, B), ('>', ('>', B, A), ('=', A, B)))]
J(len(sc) == 13 and all(map(taut, sc)), "the 13 identical formulas, typed anew, are tautologies by my own tables")

# --- 2 statement with quantifiers, against structures; pairs with signs and with an undisplayed letter b
P1 = lambda a: p('P', a)
R = lambda a, b: p('R', a, b)
pairs = {"signs": (('E', 'z', R('z', 'a')), N(('A', 'z', N(R('z', 'a'))))),
         "undisplayed b": (('A', 'z', ('v', P1('z'), R('a', 'b'))), ('v', ('A', 'z', P1('z')), R('a', 'b'))),
         "bound x in B": (('E', 'z', R('z', 'a')), ('E', 'x', R('x', 'a')))}
at = [p('H', 'a'), p('H', 'c'), p('Q', 'a')]
def close(fs): return [(q, x, sub(f, {a: x})) for q in 'AE' for a, x in (('a', 'x'), ('c', 'y')) for f in fs if a in lets(f) and x not in lets(f)]
l1 = layer(at); cq = [K for K in dict.fromkeys(l1 + close(l1) + close(close(l1)) + [(o, K, g) for o in '&>' for K in close(l1) for g in at]) if has(K)]
def structs(k):
    D = range(k); u = [set(c) for c in I.chain(*(I.combinations([(d,) for d in D], i) for i in range(k + 1)))]
    b = [set(c) for i in range(k * k + 1) for c in I.combinations(list(I.product(D, D)), i)]
    return [(D, dict(P=x, Q=y, R=z)) for x in u for y in u for z in b]
SS = structs(1) + structs(2); sm = structs(1) + random.Random(1).sample(structs(2), 40)
def refuted(f, S):
    fr = [t for t in sorted(lets(f)) if not bound(t)]
    return any(not ev(f, D, M, dict(zip(fr, v))) for D, M in S for v in I.product(D, repeat=len(fr)))
J(not any(refuted(('=', *ab), SS) for ab in pairs.values()), f"the three test premises hold in all {len(SS)} structures with 1 and 2 things")
good = bad = badref = 0; ce = []
for nm, (X, Y) in pairs.items():
    for K in cq:
        F, G = plug(K, X, ('a',)), plug(K, Y, ('a',)); ok = wf(F) and wf(G); no = refuted(('=', F, G), sm)
        good += ok; bad += not ok; badref += (not ok) and no
        if ok and no: ce.append(K)
J(not ce and good > 1000, f"no counterexample to the theorem among {good} replacements whose results are formulas (1 thing: all structures, 2: 40 drawn)")
J(bad > 0 and badref > 0, f"condition 2 is needed: of {bad} replacements that give no formula {badref} are refuted")

# --- 3 my own derivations: premise, tautology pattern, detachment, insertion of ONE letter, two axioms, two schemata
class Bad(Exception): pass
TC = {}
class Der:
    def __init__(s, X, Y, args): s.X, s.Y, s.args, s.L = X, Y, args, [('=', X, Y)]
    def put(s, f):
        if not wf(f): raise Bad('no formula')
        s.L.append(f); return f
    def inst(s, pat, m):                        # pattern must be a tautology
        if pat not in TC: TC[pat] = taut(pat)
        if not TC[pat]: raise Bad('no tautology')
        go = lambda q: m[q[1]] if q[0] == 'p' else (q[0],) + tuple(map(go, q[1:]))
        return s.put(go(pat))
    def mp(s, a, i):
        if a not in s.L or i not in s.L or i[0] != '>' or i[1] != a: raise Bad('detachment')
        return s.put(i[2])
    def ins(s, f, a, t):                        # p. 63 r13: one free letter by one letter
        if f not in s.L or bound(a) or bound(t): raise Bad('insertion')
        return s.put(sub(f, {a: t}))
    def gen(s, q, f, a, x):
        if f not in s.L or f[0] != '>': raise Bad('schema')
        side, body = (f[1], f[2]) if q == 'A' else (f[2], f[1])
        if a in lets(side) or x in lets(body): raise Bad('condition on a or x')
        c = (q, x, sub(body, {a: x})); return s.put(('>', side, c) if q == 'A' else ('>', c, side))
    def ax(s, q, x, f, a): return s.put(('>', ('A', x, f), sub(f, {x: a})) if q == 'A' else ('>', sub(f, {x: a}), ('E', x, f)))
def new(av, pref=''):
    return next(t for t in list(pref) + [f"a{i}" for i in range(1, 99)] if t not in av)
def go(d, K, wide, pref=''):
    """induction of answer.md; wide: the new letter also avoids A and B; else only K, as step 7 is worded"""
    X, Y, args = d.X, d.Y, d.args; F, G = plug(K, X, args), plug(K, Y, args); k = K[0]
    if not has(K): return d.inst(('=', A, A), {'A': F})
    if k == 'p':
        f = d.L[0]; av = lets(f) | set(K[2]) | set(args); tmp = []
        for a in args: t = new(av); av.add(t); tmp.append(t); f = d.ins(f, a, t)
        for t, u in zip(tmp, K[2]): f = d.ins(f, t, u)
    elif k == '~':
        i = go(d, K[1], wide, pref); f = d.mp(i, d.inst(sc[2], {'A': i[1], 'B': i[2]}))
    elif k in OPS:
        i, j = go(d, K[1], wide, pref), go(d, K[2], wide, pref)
        pat = ('>', ('=', A, B), ('>', ('=', C, D), ('=', (k, A, C), (k, B, D))))
        f = d.mp(j, d.mp(i, d.inst(pat, {'A': i[1], 'B': i[2], 'C': j[1], 'D': j[2]})))
    else:
        x = K[1]; a = new(lets(K) | (lets(X) | lets(Y) | set(args) if wide else set()), pref)
        i = go(d, sub(K[2], {x: a}), wide, pref); hs = []
        ch = ('>', ('>', A, B), ('>', ('>', B, C), ('>', A, C)))
        for u, v, U, V in ((i[1], i[2], F, G), (i[2], i[1], G, F)):
            pat = ('>', ('=', A, B), ('>', A, B)) if u is i[1] else ('>', ('=', A, B), ('>', B, A))
            e = d.mp(i, d.inst(pat, {'A': i[1], 'B': i[2]}))
            if k == 'A': g = d.ax(k, x, U[2], a); c = d.mp(e, d.mp(g, d.inst(ch, {'A': U, 'B': u, 'C': v})))
            else: g = d.ax(k, x, V[2], a); c = d.mp(g, d.mp(e, d.inst(ch, {'A': u, 'B': v, 'C': V})))
            hs.append(d.gen(k, c, a, x))
        if hs != [('>', F, G), ('>', G, F)]: raise Bad('goal')
        f = d.mp(hs[1], d.mp(hs[0], d.inst(('>', ('>', A, B), ('>', ('>', B, A), ('=', A, B))), {'A': F, 'B': G})))
    if f != ('=', F, G): raise Bad('goal')
    return f
def tryit(X, Y, args, K, wide, pref=''):
    try: go(Der(X, Y, args), K, wide, pref); return True
    except Bad as e: return str(e)
X, Y = pairs["undisplayed b"]; X0, Y0 = pairs["signs"]
ks = cq
t = [tryit(U, V, ('a',), K, True, 'b') for U, V in ((X, Y), (X0, Y0)) for K in ks]
J(all(v is True for v in t), f"mended step 7 (new letter also outside A and B): {len(t)} derivations accepted, half with an undisplayed letter in A, B")
K0 = ('A', 'x', ('&', p('H', 'x'), p('Q', 'x')))
J(tryit(P1('b'), N(N(P1('b'))), (), ('A', 'x', ('&', p('H'), p('Q', 'x'))), False, 'b') == 'condition on a or x' and tryit(X, Y, ('a',), K0, False, 'b') == 'condition on a or x'
  and tryit(X, Y, ('a',), K0, True, 'b') is True, "step 7 as worded (new letter only outside K) breaks: K=(x)(H & Q(x)), A=P(b), B=~~P(b), letter b; the schema is barred")
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [os.path.join(root, 'tools'), os.path.join(root, 'proof', 'checks')]
import calculus as cal
o = lambda s: cal.derive(cal.P("all x. (H & Q(x))"), cal.P(s), cal.P("~~" + s), ("a",))[0]
J(o("P(b)") is True and o("P(a1)") is not True, "the reader's builder has the same slip: A=P(b) derived, A=P(a1) (a legal free letter) not")
K2 = ('A', 'x', ('>', p('Q', 'x'), ('E', 'y', p('H', 'y', 'x')))); K3 = ('v', K2, p('H', 'b', 'a'))
J(all(tryit(R('a', 'b'), N(N(R('a', 'b'))), ('a', 'b'), K, True) is True for K in (K2, K3)), "two-place H, letters exchanged (H(b,a)): derived with one-letter insertions only, so simultaneous insertion is no extra rule")
r = random.Random(11)
def rq(d, fr, bd):
    if d == 0: return p(r.choice('HHQ'), r.choice(fr))
    c = r.choice(['~', '&', 'v', '>', '='] + ['A', 'E'] * 3 * bool(bd))
    if c == '~': return N(rq(d - 1, fr, bd))
    if c in 'AE': return (c, bd[0], rq(d - 1, fr + [bd[0]] * 2, bd[1:]))
    return (c, rq(d - 1, fr, bd), rq(r.randrange(d), fr, bd))
rk = [K for K in (rq(6, ['a', 'b'], ['x', 'y', 'u']) for _ in range(150)) if has(K)]
J(all(tryit(X, Y, ('a',), K, True) is True for K in rk), f"mended induction on {len(rk)} random contexts of depth 6 with quantifiers, undisplayed letter in A and B")
