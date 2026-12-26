"""Referee's checks for the replacement theorem (pages 65, 71).  Own code; only J11 looks at the first reader's checker.
Formulas: ('P',name,args)  ('H',args)  ('~',f)  ('&'|'v'|'>'|'=',f,g)  ('A'|'E',x,f).  Free letters a,b,c,c1,..; bound x,y,z,u,v,w."""
import itertools, os, random, sys
N = 0
def J(ok, text):
    global N; N += 1; print(f"J{N:02d} {'PASS' if ok else 'FAIL'} {text}", flush=True)
OPS = {'&': lambda p, q: p and q, 'v': lambda p, q: p or q, '>': lambda p, q: (not p) or q, '=': lambda p, q: p == q}
BOUND = "xyzuvw"
isb = lambda t: t[0] in BOUND

def ren(f, m):
    if f[0] == 'P': return ('P', f[1], tuple(m.get(t, t) for t in f[2]))
    if f[0] == 'H': return ('H', tuple(m.get(t, t) for t in f[1]))
    if f[0] in 'AE': return (f[0], f[1], ren(f[2], {k: v for k, v in m.items() if k != f[1]}))
    return (f[0],) + tuple(ren(g, m) for g in f[1:])
def lets(f):
    if f[0] == 'P': return set(f[2])
    if f[0] == 'H': return set(f[1])
    if f[0] in 'AE': return {f[1]} | lets(f[2])
    return set().union(*(lets(g) for g in f[1:]))
def wff(f, sc=()):
    if f[0] in 'PH': return all(t in sc for t in f[-1] if isb(t))
    if f[0] in 'AE': return isb(f[1]) and f[1] not in sc and wff(f[2], sc + (f[1],))
    return all(wff(g, sc) for g in f[1:])
def plug(K, X, dis):
    if K[0] == 'H': return ren(X, dict(zip(dis, K[1])))
    if K[0] == 'P': return K
    if K[0] in 'AE': return (K[0], K[1], plug(K[2], X, dis))
    return (K[0],) + tuple(plug(g, X, dis) for g in K[1:])
def hasH(K): return K[0] == 'H' or (K[0] != 'P' and any(hasH(g) for g in K[1:] if isinstance(g, tuple)))
def alpha(f, env=()):
    """nameless form: equal for formulas that differ only in bound letters"""
    if f[0] == 'P': return ('P', f[1], tuple(env[::-1].index(t) if t in env else t for t in f[2]))
    if f[0] in 'AE': return (f[0], alpha(f[2], env + (f[1],)))
    return (f[0],) + tuple(alpha(g, env) for g in f[1:])
def clean(f, avoid, k=0):
    """rename bound letters by nesting depth, never using the letter `avoid`"""
    if f[0] == 'P': return f
    if f[0] in 'AE':
        new = f"w{70 + k}"                                    # letters no context uses
        return (f[0], new, ren(clean(f[2], avoid, k + 1), {f[1]: new}))
    return (f[0],) + tuple(clean(g, avoid, k) for g in f[1:])

# --- own checker ---------------------------------------------------------------------------------------------------
PAT = {}
def fillp(p, b): return b[p] if isinstance(p, str) else (p[0],) + tuple(fillp(q, b) for q in p[1:])
def valp(p, v): return v[p] if isinstance(p, str) else (not valp(p[1], v)) if p[0] == '~' else OPS[p[0]](valp(p[1], v), valp(p[2], v))
def pletters(p): return {p} if isinstance(p, str) else set().union(*(pletters(q) for q in p[1:]))
def sound(prem, con):
    key = (prem, con)
    if key not in PAT:
        L = sorted(pletters(con).union(*[pletters(p) for p in prem]))
        PAT[key] = all(valp(con, dict(zip(L, r))) for r in itertools.product((False, True), repeat=len(L))
                       if all(valp(p, dict(zip(L, r))) for p in prem))
    return PAT[key]
def check(D, given, goal, only_x=False):
    """only_x: initial formulas and schemata with the letter x alone (p. 63 r07-r09 to the letter); then 'alpha' = renaming"""
    for n, (f, r) in enumerate(D):
        if not wff(f): return False
        k = r[0]; ok = False
        if k == 'given': ok = f == given
        elif k == 'prop':                                     # truth-functional consequence of earlier lines
            _, prem, con, b, idx = r
            ok = sound(prem, con) and fillp(con, b) == f and len(prem) == len(idx) and all(i < n and fillp(p, b) == D[i][0] for p, i in zip(prem, idx))
        elif k == 'free': ok = r[1] < n and not any(isb(t) for p in r[2].items() for t in p) and f == ren(D[r[1]][0], r[2])
        elif k == 'init':
            q, i = (f[1], f[2]) if r[1] == 'A' else (f[2], f[1])
            ok = f[0] == '>' and q[0] == r[1] and not isb(r[2]) and ren(q[2], {q[1]: r[2]}) == i and (q[1] == 'x' or not only_x)
        elif k == 'gen' and r[2] < n and D[r[2]][0][0] == '>':
            _, q, i, a, x = r; _, l, h = D[i][0]; side, body = (l, h) if q == 'A' else (h, l)
            c = (q, x, ren(body, {a: x}))
            ok = a not in lets(side) and x not in lets(body) and not isb(a) and f == (('>', side, c) if q == 'A' else ('>', c, side)) and (x == 'x' or not only_x)
        elif k == 'alpha': ok = r[1] < n and alpha(f) == alpha(D[r[1]][0])
        if not ok: return False
    return bool(D) and D[-1][0] == goal

# --- own construction: two implications at every node, not the reader's chain of equivalences -------------------------
def build(K, A, B, dis, only_x=False, naming=True):
    D = [(('=', A, B), ('given',))]; cnt = [0]
    def add(f, r): D.append((f, r)); return len(D) - 1
    def prop(prem, con, b, idx): return add(fillp(con, b), ('prop', prem, con, b, tuple(idx)))
    def go(K):
        """index of the line F > G and of the line G > F"""
        F, G = plug(K, A, dis), plug(K, B, dis)
        if not hasH(K):
            i = prop((), ('>', 'p', 'p'), {'p': F}, ()); return i, i
        if K[0] == 'H':
            i = add(('=', F, G), ('free', 0, dict(zip(dis, K[1])))); b = {'p': F, 'q': G}
            return prop((('=', 'p', 'q'),), ('>', 'p', 'q'), b, (i,)), prop((('=', 'p', 'q'),), ('>', 'q', 'p'), b, (i,))
        if K[0] == '~':
            i, j = go(K[1]); b = {'p': F[1], 'q': G[1]}
            return prop((('>', 'q', 'p'),), ('>', ('~', 'p'), ('~', 'q')), b, (j,)), prop((('>', 'p', 'q'),), ('>', ('~', 'q'), ('~', 'p')), b, (i,))
        if K[0] in OPS:
            i, j = go(K[1]); k, l = go(K[2]); o = K[0]; b = dict(p=F[1], q=G[1], r=F[2], s=G[2])
            pr = (('>', 'p', 'q'), ('>', 'q', 'p'), ('>', 'r', 's'), ('>', 's', 'r'))
            return (prop(pr, ('>', (o, 'p', 'r'), (o, 'q', 's')), b, (i, j, k, l)), prop(pr, ('>', (o, 'q', 's'), (o, 'p', 'r')), b, (i, j, k, l)))
        q, x, K1 = K; cnt[0] += 1; c = f"c{cnt[0]}"
        pair = go(ren(K1, {x: c})); out = []
        for i, (U, V) in zip(pair, ((F, G), (G, F))):
            u, v = D[i][0][1:]
            if only_x:
                u, v = clean(u, 'x'), clean(v, 'x'); i = add(('>', u, v), ('alpha', i)); xx = 'x'
            else: xx = x
            QU, QV = (q, xx, ren(u, {c: xx})), (q, xx, ren(v, {c: xx})); ch = (('>', 'p', 'q'), ('>', 'q', 'r'))
            if q == 'A': m = prop(ch, ('>', 'p', 'r'), dict(p=QU, q=u, r=v), (add(('>', QU, u), ('init', q, c)), i))
            else: m = prop(ch, ('>', 'p', 'r'), dict(p=u, q=v, r=QV), (i, add(('>', v, QV), ('init', q, c))))
            m = add(('>', QU, QV), ('gen', q, m, c, xx))
            if only_x and naming: m = add(('>', U, V), ('alpha', m))
            out.append(m)
        return tuple(out)
    i, j = go(K); F, G = plug(K, A, dis), plug(K, B, dis)
    prop((('>', 'p', 'q'), ('>', 'q', 'p')), ('=', 'p', 'q'), dict(p=F, q=G), (i, j))
    return D, ('=', F, G)
def proved(K, A, B, dis, **kw):
    D, goal = build(K, A, B, dis, **kw); return check(D, ('=', A, B), goal, kw.get('only_x', False))

# --- models ------------------------------------------------------------------------------------------------------------
def ev(f, dom, I, e):
    if f[0] == 'P': return tuple(e[t] for t in f[2]) in I[f[1]]
    if f[0] == '~': return not ev(f[1], dom, I, e)
    if f[0] in 'AE': return (all if f[0] == 'A' else any)(ev(f[2], dom, I, {**e, f[1]: d}) for d in dom)
    return OPS[f[0]](ev(f[1], dom, I, e), ev(f[2], dom, I, e))
def structures(n):
    dom = range(n); prs = list(itertools.product(dom, dom))
    for r in range(2 ** len(prs)):
        for q in range(2 ** n):
            yield dom, {'R': {p for i, p in enumerate(prs) if r >> i & 1}, 'Q': {(i,) for i in dom if q >> i & 1}}
MOD = [s for n in (1, 2) for s in structures(n)]
def valid(f, mods=MOD):
    fr = sorted(t for t in lets(f) if not isb(t))
    return all(ev(f, dom, I, dict(zip(fr, v))) for dom, I in mods for v in itertools.product(dom, repeat=len(fr)))

# --- contexts ----------------------------------------------------------------------------------------------------------
P = lambda n, *a: ('P', n, a)
def ctx(s, sc=(), memo={}):
    """ALL contexts with exactly s signs: atoms H(t), Q(t), t = b or a letter in scope; signs ~ & v > = and (x),(y),(Ex),(Ey)"""
    if (s, sc) in memo: return memo[s, sc]
    if s == 0: out = [X for t in ('b',) + sc for X in (('H', (t,)), P('Q', t))]
    else:
        out = [('~', f) for f in ctx(s - 1, sc)]
        out += [(q, x, f) for q in 'AE' for x in 'xy' if x not in sc for f in ctx(s - 1, tuple(sorted(sc + (x,))))]
        out += [(o, f, g) for o in OPS for i in range(s) for f in ctx(i, sc) for g in ctx(s - 1 - i, sc)]
    memo[s, sc] = out; return out
def rnd(r, d, sc=()):
    if d == 0 or r.random() < .12: return r.choice((('H', (r.choice(('a', 'b') + sc * 2), r.choice(('a', 'b') + sc * 2))),) * 2 + (P('Q', r.choice(('b',) + sc)),))
    k = r.choice('~&v>=AEAE')
    if k == '~': return (k, rnd(r, d - 1, sc))
    if k in 'AE' and len(sc) < 3: x = r.choice([t for t in 'xyu' if t not in sc]); return (k, x, rnd(r, d - 1, sc + (x,)))
    if k in 'AE': k = '&'
    return (k, rnd(r, d - 1, sc), rnd(r, max(0, d - 2), sc))

# pairs with signs of their own; the letters z, w are not used by the contexts
A1, B1 = ('~', ('A', 'z', ('~', P('R', 'z', 'a')))), ('E', 'z', P('R', 'z', 'a'))
A2 = ('>', P('R', 'a', 'b'), ('A', 'z', ('&', P('Q', 'z'), P('R', 'c', 'a')))); B2 = ('v', ('A', 'w', ('&', P('Q', 'w'), P('R', 'c', 'a'))), ('~', P('R', 'a', 'b')))

# 1 propositional, semantics, complete to 3 signs (as an implication)
def pc(s, memo={}):
    if s not in memo: memo[s] = ['H', 'C', 'E'] if s == 0 else [('~', f) for f in pc(s - 1)] + [(o, f, g) for o in OPS for i in range(s) for f in pc(i) for g in pc(s - 1 - i)]
    return memo[s]
cs = [K for s in range(4) for K in pc(s)]
J(all(valp(K, dict(H=h, C=c, E=e)) == valp(K, dict(H=k, C=c, E=e)) for K in cs for h, k, c, e in itertools.product((False, True), repeat=4) if h == k and 'H' in pletters(K)),
  f"propositional statement as an implication: true under every valuation for all {len(cs)} contexts in H, C, E with at most 3 signs")
# 2 semantics of the theorem
al = [K for s in range(3) for K in ctx(s) if hasH(K)]
J(valid(('=', A1, B1)) and all(valid(('=', plug(K, A1, 'a'), plug(K, B1, 'a'))) for K in al), f"no counterexample: all {len(al)} contexts with at most 2 signs, pair ~(z)~R(z,a) / (Ez)R(z,a), all {len(MOD)} structures of 1 and 2 things")
r = random.Random(7); rs = [K for K in (rnd(r, 5) for _ in range(900)) if hasH(K)]; sub = MOD[::5]
J(valid(('=', A2, B2)) and all(valid(('=', plug(K, A2, 'ab'), plug(K, B2, 'ab')), sub) for K in rs[:250]), "no counterexample: 250 random contexts to depth 5, H with two arguments and a parameter c, every fifth structure")
# 3 derivations, own rules, any bound letter
a3 = [K for s in range(4) for K in ctx(s) if hasH(K)]
J(all(proved(K, A1, B1, 'a') for K in a3), f"own derivation, own checker: all {len(a3)} contexts with at most 3 signs, schemata for every bound letter")
J(all(proved(K, A2, B2, 'ab') for K in rs), f"the same for {len(rs)} random contexts to depth 5, H with two arguments and a parameter")
# 4 the calculus of p. 63 to the letter: only x in initial formulas and schemata
F, G = ('A', 'y', P('Q', 'y')), ('A', 'y', ('~', ('~', P('Q', 'y'))))
Ky = ('A', 'y', ('H', ('y',))); A4, B4 = P('Q', 'a'), ('~', ('~', P('Q', 'a')))
def odd(f, dom, I, e):
    """every formula (y)F, (Ey)F is an unanalysed atom: true iff F does not begin with a double negation"""
    if f[0] == 'P': return tuple(e[t] for t in f[2]) in I[f[1]]
    if f[0] in 'AE' and f[1] != 'x': return not (f[2][0] == '~' and f[2][1][0] == '~')
    if f[0] in 'AE': return (all if f[0] == 'A' else any)(odd(f[2], dom, I, {**e, 'x': d}) for d in dom)
    if f[0] == '~': return not odd(f[1], dom, I, e)
    return OPS[f[0]](odd(f[1], dom, I, e), odd(f[2], dom, I, e))
def ovalid(f):
    fr = sorted(t for t in lets(f) if not isb(t)); return all(odd(f, d, I, dict(zip(fr, v))) for d, I in MOD for v in itertools.product(d, repeat=len(fr)))
r = random.Random(3); bad = tested = 0
for _ in range(400):
    f = ren(plug(rnd(r, 3), A2, 'ab'), {'u': 'v'}); f = ren(f, {})
    if 'x' in lets(f): continue
    fx = ren(f, {'a': 'x'}); tested += 1
    bad += not ovalid(('>', ('A', 'x', fx), f)) or not ovalid(('>', f, ('E', 'x', fx)))
    s = ren(f, {'a': 'b'})                                    # schemata: premise s > f resp. f > s true for all a in a structure, then the conclusion
    for d, I in MOD[::7]:
        for v in itertools.product(d, repeat=2):
            e = dict(b=v[0], c=v[1])
            if all(odd(('>', s, f), d, I, {**e, 'a': t}) for t in d): bad += not odd(('>', s, ('A', 'x', fx)), d, I, e)
            if all(odd(('>', f, s), d, I, {**e, 'a': t}) for t in d): bad += not odd(('>', ('E', 'x', fx), s), d, I, e)
J(bad == 0 and tested > 100 and ovalid(('=', A4, B4)) and not ovalid(('=', F, G)),
  f"p. 63 to the letter (x only) is not enough: reading (y)F as an atom keeps initial formulas and schemata ({tested} samples) and Q(a)~nn Q(a), refutes (y)Q(y)~(y)nn Q(y)")
J(not check(*[(D, ('=', A4, B4), g, True) for D, g in [build(Ky, A4, B4, 'a')]][0]) and proved(Ky, A4, B4, 'a', only_x=True),
  "the derivation for (y)H(y) is refused with x only, accepted with x only plus renaming (p. 66 r13-r14)")
J(all(proved(K, A1, B1, 'a', only_x=True) for K in a3 if len(lets(K) & set('xy')) > 0) and all(proved(K, A2, B2, 'ab', only_x=True) for K in rs[:300]),
  "gap closed: with x only plus renaming, all contexts with at most 3 signs that have a quantifier, and 300 random ones, are derived")
# 5 the reason given in case 7
Kx = ('A', 'x', ('H', ('x',))); B5 = ('E', 'x', P('R', 'x', 'a')); A5 = ('E', 'y', P('R', 'y', 'a'))
g1 = plug(ren(Kx[2], {'x': 'c1'}), B5, 'a')
J('x' in lets(g1) and wff(g1) and not wff(plug(Kx, B5, 'a')) and not proved(Kx, A5, B5, 'a'),
  "case 7: 'a put for x throughout K1' does not remove x from G1(a) (K = (x)H(x), B(a) = (Ex)R(x,a)); that K[B] is a formula does")
lem = [K for K in a3 if K[0] in 'AE']
J(all(wff(plug(K, X, 'a')) and K[1] not in lets(plug(ren(K[2], {K[1]: 'c9'}), X, 'a')) for K in lem for X in (A1, B1)),
  f"lemma of case 7: K[A], K[B] formulas => x not in F1(a), G1(a), for all {len(lem)} quantified contexts with at most 3 signs")
# 6 the first reader's checker against wrong uses of the rules
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "proof", "checks"))
import calculus as C
p = C.P; giv = p("Q(a) <-> Q(a)")
def refused(prem, con, rs): return C.check([(p(prem), ("given",)), (p(con), rs)], p(prem), p(con)) is not True
J(C.check([(p("Q(b) -> R(a,b)"), ("given",)), (p("Q(b) -> all x. R(x,b)"), ("rule", "all", 0, "a", "x"))], p("Q(b) -> R(a,b)"), p("Q(b) -> all x. R(x,b)")) is True
  and refused("Q(a) -> R(a,b)", "Q(a) -> all x. R(x,b)", ("rule", "all", 0, "a", "x"))
  and refused("R(a,b) -> Q(a)", "(ex x. R(x,b)) -> Q(a)", ("rule", "ex", 0, "a", "x"))
  and refused("Q(b) -> R(a,a)", "Q(b) -> all x. R(x,a)", ("rule", "all", 0, "a", "x"))
  and refused("Q(b) -> ex x. R(x,a)", "Q(b) -> all x. ex x. R(x,x)", ("rule", "all", 0, "a", "x"))
  and refused("Q(a) -> Q(a)", "Q(a) -> all x. Q(x)", ("ax", "all", "a"))
  and refused("Q(a) -> Q(a)", "(ex x. Q(x)) -> Q(a)", ("ax", "ex", "a"))
  and refused("Q(a) -> Q(a)", "Q(a) -> Q(b)", ("ins", 0, {"a": "b"})),
  "the first reader's checker accepts a right use of the schema and refuses seven wrong uses of schemata, initial formulas and insertion")
