import sys, os, ast, itertools
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
from prover import proves, neg
n_ = [0]; allok = []
def J(ok, s): n_[0] += 1; allok.append(bool(ok)); print(f"J{n_[0]:02d} {'PASS' if ok else 'FAIL'} {s}")

# ---------- 1. own replay of proof.txt ----------
P, N = ast.literal_eval(open(os.path.join(H, '..', 'proof', 'checks', 'proof.txt')).read())
def loose(x, d=0):
    if x[0] == 'v': return False
    if x[0] == 'b': return x[1] >= d
    return any(loose(y, d + (x[0] == 'eps')) for y in x[1:])
def put(x, m):
    if x[0] == 'v': return m.get(x[1], x)
    if x[0] == 'b': return x
    return (x[0],) + tuple(put(y, m) for y in x[1:])
def opened(x, s, d=0):
    if x[0] == 'v': return x
    if x[0] == 'b': return s if x[1] == d else x
    return (x[0],) + tuple(opened(y, s, d + (x[0] == 'eps')) for y in x[1:])
def rep(x, y, a, b):
    return x == y or (x == a and y == b) or (x[0] == y[0] and x[0] not in 'vb' and len(x) == len(y) and all(rep(p, q, a, b) for p, q in zip(x[1:], y[1:])))
Z = ('0',); S = lambda t: ('S', t); a, b, n = [('v', c) for c in 'abn']
AX = [('=', a, a), ('~', ('=', S(a), Z)), ('->', ('~', ('=', a, Z)), ('=', a, S(('p', a)))),
      ('=', ('p', Z), Z), ('=', ('p', S(a)), a), ('=', ('D', a, Z), a), ('=', ('D', a, S(b)), ('p', ('D', a, b))),
      ('=', ('c', Z, a, b), b), ('=', ('c', S(n), a, b), a), ('=', ('t', Z), S(Z)),
      ('=', ('t', S(n)), ('c', ('t', n), ('c', ('D', S(S(n)), S(n)), S(Z), Z), Z)),
      ('=', ('f', Z), Z), ('=', ('f', S(n)), ('c', ('t', S(('f', n))), S(('f', n)), Z))]
def match(pat, x, m):
    if pat[0] == 'v': return m.setdefault(pat[1], x) == x
    return pat[0] == x[0] and len(pat) == len(x) and all(match(p, q, m) for p, q in zip(pat[1:], x[1:]))
def ev(F, v):                                        # three-valued
    h = F[0]
    if h == '~': r = ev(F[1], v); return None if r is None else not r
    if h == '&':
        x, y = ev(F[1], v), ev(F[2], v)
        return False if x is False or y is False else True if x and y else None
    if h == '->':
        x, y = ev(F[1], v), ev(F[2], v)
        return True if x is False or y is True else False if x is True and y is False else None
    return v.get(F)
def forced(F, want, v, out):                         # literals forced by F = want
    r = ev(F, v)
    if r is not None: return r == want
    h = F[0]
    if h == '~': return forced(F[1], not want, v, out)
    if h in ('&', '->'):
        w1 = want if h == '&' else not want
        if want == (h == '&'): return forced(F[1], True, v, out) and forced(F[2], h == '&', v, out)
        x, y = ev(F[1], v), ev(F[2], v)
        if x is (True): return forced(F[2], h == '->', v, out)
        if y is (h == '&'): return forced(F[1], False, v, out)
        return True
    if out.get(F, want) != want: return False
    out[F] = want; return True
def atom(F, v):
    if F[0] in ('~', '&', '->'):
        for G in F[1:]:
            q = atom(G, v)
            if q: return q
        return None
    return None if F in v else F
def model(cs, v):
    v = dict(v)
    while True:
        out = {}
        for F, w in cs:
            if not forced(F, w, v, out): return True and None
        if not out: break
        v.update(out)
    op = [c for c in cs if ev(c[0], v) is None]
    if not op: return v
    q = min((atom(F, v) for F, _ in op), key=lambda z: len(str(z)))
    return model(op, {**v, q: True}) or model(op, {**v, q: False})
bad = []; cap = 0; stat = {}; epsn = set()
for i, (F, r) in enumerate(P):
    k = r[0]; stat[k] = stat.get(k, 0) + 1; ok = not loose(F)
    if k in ('sub', 'ax'): cap += any(loose(q) for _, q in r[2])
    if k == 'ax': ok &= any(match(A, F, {}) for A in AX)
    elif k == 'eps':
        _, no_, body, s = r; e = ('eps', body); epsn.add(no_)
        ok &= not loose(e) and not loose(s) and F == ('->', opened(body, s), opened(body, e) if no_ == 1 else ('=', ('D', e, s), Z)) and no_ in (1, 2)
    elif k == 'eq': ok &= F[0] == '->' and F[1][0] == '=' and F[2][0] == '->' and rep(F[2][1], F[2][2], F[1][1], F[1][2])
    elif k == 'sub': ok &= r[1] < i and F == put(P[r[1]][0], dict(r[2]))
    elif k == 'tau': ok &= max(r[1]) < i and model([(P[j][0], True) for j in r[1]] + [(F, False)], {}) is None
    else: ok = False
    if not ok: bad.append(i)
J(not bad and len(P) == 167 and N['INDUCTION'] == 166, f"own replay (own matcher and own tautology test): all {len(P)} lines accepted {stat}, eps axioms used {sorted(epsn)}")
J(cap == 0, "no substitution in the 167 lines puts a bound variable into an epsilon term (the first reader's kernel does not test this)")
import importlib.util
sp = importlib.util.spec_from_file_location('k', os.path.join(H, '..', 'proof', 'checks', 'kernel.py')); K = importlib.util.module_from_spec(sp); sp.loader.exec_module(K)
B0 = ('b', 0); sx = S(('v', 'x')); bd = ('=', B0, sx); e = ('eps', bd)
toy = [(('=', sx, sx), ('ax', 'refl', (('a', sx),))), (('->', ('=', sx, sx), ('=', e, sx)), ('eps', 1, bd, sx)),
       (('~', ('=', sx, Z)), ('ax', 'zero', (('a', ('v', 'x')),))), (('->', ('=', e, sx), ('->', ('=', e, Z), ('=', sx, Z))), ('eq',)),
       (('~', ('=', e, Z)), ('tau', (0, 1, 2, 3)))]
toy.append((put(toy[-1][0], {'x': B0}), ('sub', 4, (('x', B0),))))
J(K.check(toy) is None, "hole shown: that kernel accepts a six-line 'proof' that eps_z(z = z') /= 0, false for the least number; harmless here by J02")

# ---------- 2. the steps of answer.md proved again by an own prover, for two readings of <= ----------
def eq(x, y): return ('=', x, y)
def ne(x, y): return neg(eq(x, y))
def imp(x, y): return ('->', x, y)
def And(*x): return ('&',) + x
def Or(*x): return ('|',) + x
p = lambda x: ('p', x); D = lambda x, y: ('D', x, y); c = lambda x, y, z: ('c', x, y, z); t = lambda x: ('t', x); f = lambda x: ('f', x); one = S(Z)
zero = lambda x: ne(S(x), Z); added = lambda x: imp(ne(x, Z), eq(x, S(p(x)))); pS = lambda x: eq(p(S(x)), x)
D0 = lambda x: eq(D(x, Z), x); DS = lambda x, y: eq(D(x, S(y)), p(D(x, y)))
def Cs(x, y, z): return [added(x), eq(c(S(p(x)), y, z), y), eq(c(Z, y, z), z)]
K_ = lambda s: ('k' + s,)
x, q, m, cc = K_('x'), K_('q'), K_('m'), K_('c')
def steps(two):
    test = (lambda n: c(D(S(S(n)), S(n)), c(D(S(n), S(S(n))), Z, one), Z)) if two else (lambda n: c(D(S(S(n)), S(n)), one, Z))
    tS = lambda n: [eq(t(S(n)), c(t(n), test(n), Z)), eq(t(Z), one), zero(Z)] + Cs(t(n), test(n), Z) + \
        (Cs(D(S(S(n)), S(n)), c(D(S(n), S(S(n))), Z, one), Z) + Cs(D(S(n), S(S(n))), Z, one) if two else Cs(D(S(S(n)), S(n)), one, Z))
    le = (lambda u, v: Or(ne(D(v, u), Z), eq(u, v))) if two else (lambda u, v: eq(D(u, v), Z))
    G = lambda n: ne(t(n), Z)
    good = lambda n: And(ne(D(S(n), n), Z), eq(D(n, S(n)), Z)) if two else ne(D(S(n), n), Z)
    r = {}
    r['T1'] = proves(tS(x), imp(G(S(x)), G(x)))
    r['T3'] = proves(tS(x), imp(And(G(x), good(S(x))), G(S(x))))
    r['T6'] = proves(tS(p(x)) + [added(x), D0(one), D0(Z), DS(Z, Z), eq(p(Z), Z), pS(Z)], imp(G(x), good(x)))
    T1 = lambda n: imp(G(S(n)), G(n)); T3 = lambda n: imp(And(G(n), good(S(n))), G(S(n))); T6 = lambda n: imp(G(n), good(n))
    E = K_('e'); C = p(E); u = S(x); w = S(u)
    if not two:                                      # his formula P
        Pb = lambda y: And(ne(D(u, y), Z), ne(D(w, y), S(D(u, y))), G(y))
        r['L1.3'] = proves([T6(x), DS(w, x), pS(D(u, x))], imp(And(G(x), eq(D(w, u), Z)), Pb(x)))
        r['L1.5'] = proves([D0(u), D0(w)], imp(Pb(E), ne(E, Z)))
        r['L1.6'] = proves([eq(E, S(C)), DS(u, C), DS(w, C), eq(p(Z), Z), pS(D(u, C)), added(D(u, C)), T1(C)], imp(Pb(E), Pb(C)))
        r['L1.7'] = proves([eq(E, S(C)), T6(C)], neg(And(Pb(C), le(E, C))))
        r['L1'] = proves([neg(And(G(x), eq(D(w, u), Z))), T3(x)], imp(G(x), G(S(x))))
    # simpler formula Q: b good, D(a',b') /= D(a,b); no b has it, for any a
    ka = K_('a'); Q = lambda y: And(G(y), ne(D(S(ka), S(y)), D(ka, y)))
    r['Q0'] = proves([D0(S(ka)), DS(S(ka), Z), pS(ka), D0(ka)], imp(Q(E), ne(E, Z)))
    r['Q1'] = proves([eq(E, S(C)), DS(S(ka), S(C)), DS(ka, C), T1(C)], imp(Q(E), Q(C)))
    r['Q2'] = proves([eq(E, S(C)), T6(C)], neg(And(Q(C), le(E, C))))
    law = lambda s, y: imp(G(y), eq(D(S(s), S(y)), D(s, y)))
    r['L1 by Q'] = proves([law(S(x), x), law(x, x), DS(S(x), S(x)), DS(x, x), T6(x), T3(x)], imp(G(x), G(S(x))))
    L1 = lambda n: imp(G(n), G(S(n)))
    fS = lambda n: [eq(f(S(n)), c(t(S(f(n))), S(f(n)), Z)), eq(f(Z), Z), eq(t(Z), one), zero(Z)] + Cs(t(S(f(n))), S(f(n)), Z)
    r['F'] = proves(fS(p(x)) + [added(x)], G(f(x)))
    r['f counts'] = proves(fS(x) + [G(f(x)), L1(f(x))], eq(f(S(x)), S(f(x))))
    q = p(cc)
    r['L2'] = proves([eq(m, f(cc)), eq(t(cc), Z), added(cc), eq(t(Z), one), zero(Z), L1(q), imp(eq(t(q), Z), le(m, f(q))),
                      eq(f(S(q)), S(f(q))), G(f(q)), T6(f(q))], eq(Z, one))
    r['r27'] = proves([added(x), G(p(x)), T6(p(x))], imp(ne(x, Z), neg(le(x, p(x)))))
    A = lambda y: eq(('A', y), one); d = p(E)
    r['end'] = proves([imp(neg(A(x)), neg(A(E))), imp(neg(A(d)), le(E, d)), added(E), imp(ne(E, Z), neg(le(E, d))), A(Z), imp(A(d), A(S(d)))], A(x))
    return r
r1 = steps(False); r2 = steps(True)
J(all(r1.values()), f"every step of answer.md proved again (own prover: case splits + congruence closure), {len(r1)} goals, a <= b read as D(a,b) = 0; failed {[k for k, v in r1.items() if not v]}")
J(all(r2.values()), f"the same end with a <= b read as (a < b or a = b), a < b as D(b,a) /= 0, if t also tests D(n',n'') = 0: {len(r2)} goals; failed {[k for k, v in r2.items() if not v]}")
ctl = [proves([added(x)], imp(eq(x, Z), eq(x, S(p(x))))), proves([DS(x, q), D0(x)], eq(D(S(x), S(q)), D(x, q))), proves([eq(f(x), Z)], eq(x, Z)),
       proves([eq(m, f(cc)), eq(t(cc), Z), added(cc), eq(t(Z), one), zero(Z), eq(f(S(p(cc))), S(f(p(cc)))), ne(t(f(p(cc))), Z)], eq(Z, one))]
J(not any(ctl), "control: the prover refuses four non-consequences, among them lemma 2 without lemma 1 and without the order")

# ---------- 3. search for a countermodel: the numbers with cycles ----------
# By D(a')=a, a'/=0 and the added axiom a structure is N with cycles and two-way chains.  Here: N with cycles.
def search(cyc, use_f, M=4):
    """all D, t, f on N + cycles that solve the recursions; count those where every set P_x and R of the proof has a least element or is empty"""
    W = [(i, j) for i, k in enumerate(cyc) for j in range(k)]
    s = lambda v: v + 1 if isinstance(v, int) else (v[0], (v[1] + 1) % cyc[v[0]])
    pr = lambda v: max(v - 1, 0) if isinstance(v, int) else (v[0], (v[1] - 1) % cyc[v[0]])
    def pw(v, k):
        for _ in range(k): v = pr(v)
        return v
    # D(a, cycle i) is fixed by its value at (i,0): a fixed point of pred^k
    fix = [[v for v in [0] + W if pw(v, k) == v] for k in cyc]
    args = [(u, i) for u in list(range(M)) + W for i in range(len(cyc))]     # a >= M+1 is treated like a = M-1
    tot = good = 0
    for ch in itertools.product(*[fix[i] for _, i in args]):
        T = dict(zip(args, ch))
        def D(u, v):
            if isinstance(v, int): return pw(u, v)
            return pw(T[(min(u, M - 1) if isinstance(u, int) else u, v[0])], v[1])
        ts = []                                      # t on a cycle: identically 1 (if all tests pass) or identically 0
        for i, k in enumerate(cyc):
            okk = all(D(s(s((i, j))), s((i, j))) != 0 for j in range(k)); ts.append([0, 1] if okk else [0])
        for tc in itertools.product(*ts):
            t = lambda v: 1 if isinstance(v, int) else tc[v[0]]
            fs = [[]] if use_f else [None]
            if use_f:
                for i, k in enumerate(cyc):
                    sol = []
                    for st in list(range(12)) + W:
                        v = st
                        for _ in range(k): v = s(v) if t(s(v)) else 0
                        if v == st: sol.append(st)
                    fs = [g + [z] for g in fs for z in sol]
            for g in fs:
                tot += 1; U = list(range(M + 3)) + W
                sets = [[y for y in U if D(s(u), y) != 0 and D(s(s(u)), y) != s(D(s(u), y)) and t(y)] for u in U]
                sets.append(list(W))                 # not-A for A = N, which is closed under successor and contains 0
                if use_f:
                    def f(v):
                        if isinstance(v, int): return v
                        z = g[v[0]]
                        for _ in range(v[1]): z = s(z) if t(s(z)) else 0
                        return z
                    sets.append([f(y) for y in U if t(y) == 0])
                good += all(not X or any(all(D(e, y) == 0 for y in X) for e in X) for X in sets)
    return tot, good
wf = [search(k, True, M) for k, M in (([1], 5), ([2], 4), ([3], 3), ([4], 2), ([1, 1], 2))]
J(all(g == 0 for _, g in wf) and sum(h for h, _ in wf) > 0, f"no countermodel among N with cycles (lengths 1-4, or two of length 1; D(n,w) free for the first 2-5 numbers n, then constant): (solutions of all five recursions, those with least elements for the sets P_x, R of the proof and for not-A, A = N) = {wf}")
wo = [search(k, False, M) for k, M in (([1], 5), ([2], 4), ([3], 2))]
J(all(g > 0 for _, g in wo), f"control: without f countermodels remain: {wo}")
# lemma 1 / law on the numbers, and f(n)=n, t(n)=1 computed from the recursions
def pred(v): return max(v - 1, 0)
def dd(u, v):
    for _ in range(v): u = pred(u)
    return u
tt = [1]; ff = [0]
for k in range(80): tt.append((1 if dd(k + 2, k + 1) else 0) if tt[k] else 0)
for k in range(79): ff.append(ff[k] + 1 if tt[ff[k] + 1] else 0)
J(set(tt) == {1} and ff == list(range(80)), "on the numbers t = 1 and f(n) = n for n < 80, from the clauses")
print(sum(allok), 'of', len(allok), 'pass')
