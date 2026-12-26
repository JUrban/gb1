r"""Referee's own checks for R061; no code of the first reader is used.
Formulas: 'A' (variable), ('>',x,y), ('&',x,y), ('v',x,y), ('~',x,y), ('-',x)."""
import itertools, sys, time
sys.setrecursionlimit(100000)
t0 = time.time(); N = [0, 0]
def J(ok, txt):
    N[0] += 1; N[1] += bool(ok); print("J%02d %s %s" % (N[0], "PASS" if ok else "FAIL", txt), flush=True)
def im(*a):
    r = a[-1]
    for x in reversed(a[:-1]): r = ('>', x, r)
    return r
def isv(f): return isinstance(f, str)
def pure(f): return isv(f) or (f[0] == '>' and pure(f[1]) and pure(f[2]))
def split(f):
    a = []
    while not isv(f) and f[0] == '>': a.append(f[1]); f = f[2]
    return a, f
a_, b_, c_ = 'A', 'B', 'C'
def schemas(A, B, C):
    n = lambda x: ('-', x); d = ('v', B, C); e = ('~', A, B); k = ('&', A, B)
    return {'I1': im(A, B, A), 'I2': im(im(A, A, B), A, B), 'I3': im(im(A, B, C), B, A, C), 'I4': im(im(B, C), im(A, B), A, C),
            'II1': im(k, A), 'II2': im(k, B), 'II3': im(im(A, B), im(A, C), A, ('&', B, C)),
            'III1': im(A, ('v', A, B)), 'III2': im(B, ('v', A, B)), 'III3': im(im(B, A), im(C, A), d, A),
            'IV1': im(e, A, B), 'IV2': im(e, B, A), 'IV3': im(im(A, B), im(B, A), e),
            'V1': im(im(A, B), n(B), n(A)), 'V2': im(im(A, n(A)), n(A)), 'V2b': im(A, n(n(A))), 'V3': im(n(n(A)), A)}
ONE = ('II1', 'II2', 'III1', 'III2', 'IV1', 'IV2', 'IV3', 'I1', 'I2', 'V1'); I4 = ('I1', 'I2', 'I3', 'I4')
G14 = I4 + ('II1', 'II2', 'II3', 'III1', 'III2', 'III3', 'IV1', 'IV2', 'IV3')

# ---------- decision for -> alone: contraction-free sequent search (Dyckhoff / Hudelmaier); hypotheses as a frozenset
memo = {}
def dec(ctx, g):
    hs, g = split(g); ctx = set(ctx) | set(hs)
    ch = True
    while ch:                                   # invertible: p and p>x give x ; p>x used up
        ch = False
        for h in list(ctx):
            if not isv(h) and isv(h[1]) and h[1] in ctx: ctx.discard(h); ctx.add(h[2]); ch = True
    if g in ctx: return True
    if not any(split(h)[1] == g for h in ctx): return False                 # no premise ends in g
    key = (frozenset(ctx), g)
    if key in memo: return memo[key]
    r = False
    for h in sorted(ctx, key=lambda h: (split(h)[1] != g, len(str(h)), str(h))):       # order: for speed only
        if not isv(h) and not isv(h[1]):        # (c>d)>e : prove c>d from d>e, then go on with e
            c, d, e = h[1][1], h[1][2], h[2]; rest = ctx - {h}
            if dec(rest | {im(d, e), c}, d): r = dec(rest | {e}, g); break    # second branch is invertible: no way back needed
    memo[key] = r; return r
# ---------- terms: long normal proofs, compiled to I 1-4, judged line by line
def term(ctx, g, seen=frozenset()):
    hs, p = split(g); ctx = ctx + [h for h in hs if h not in ctx]
    key = (frozenset(ctx), p)
    if key in seen: return None
    for h in ctx:
        ar, q = split(h)
        if q != p: continue
        out = ('hyp', h)
        for x in ar:
            t = term(ctx, x, seen | {key})
            if t is None: break
            out = ('mp', out, t)
        else:
            for h2 in reversed(hs): out = ('lam', h2, out)
            return out
    return None
def con(t): return t[1] if t[0] in ('hyp', 'ax') else t[3]
def mp(maj, mi):
    m = con(maj); assert m[0] == '>' and m[1] == con(mi); return ('mp', maj, mi, m[2])
def A1(a, b): return ('ax', im(a, b, a), 'I1')
def A2(a, b): return ('ax', im(im(a, a, b), a, b), 'I2')
def A3(a, b, c): return ('ax', im(im(a, b, c), b, a, c), 'I3')
def A4(a, b, c): return ('ax', im(im(b, c), im(a, b), a, c), 'I4')
def ab(h, t):                                   # bracket abstraction with B, C, W, K
    if t[0] == 'hyp' and t[1] == h: return mp(A2(h, h), A1(h, h))
    if not free(h, t): return mp(A1(con(t), h), t)
    f, x = t[1], t[2]; X, Y = con(x), t[3]; ff, fx = free(h, f), free(h, x)
    if not ff: return mp(mp(A4(h, X, Y), f), ab(h, x))                          # B f (\x)
    if not fx: return mp(mp(A3(h, X, Y), ab(h, f)), x)                          # C (\f) x
    g = mp(A3(h, X, Y), ab(h, f))                                               # X>(h>Y)
    return mp(A2(h, Y), mp(mp(A4(h, X, im(h, Y)), g), ab(h, x)))                # W (B g (\x))
def free(h, t): return t[1] == h if t[0] == 'hyp' else t[0] == 'mp' and (free(h, t[1]) or free(h, t[2]))
def comp(t):
    if t[0] == 'hyp': return t
    if t[0] == 'mp': return mp(comp(t[1]), comp(t[2]))
    return ab(t[1], comp(t[2]))
def judge(t):
    """axioms recognised by their own pattern, not by the name written on them"""
    if t[0] == 'mp': return con(t[1]) == im(con(t[2]), t[3]) and judge(t[1]) and judge(t[2])
    return t[0] == 'ax' and isI(t[1])
def isI(f):
    def m(p, x, s):
        if isv(p): return s.setdefault(p, x) == x
        return not isv(x) and x[0] == p[0] and all(m(u, w, s) for u, w in zip(p[1:], x[1:]))
    return any(m(schemas(a_, b_, c_)[k], f, {}) for k in I4)
# ---------- finite Heyting algebras: closed sets of small trees
def algebras(maxn):
    for n in range(1, maxn + 1):
        for par in itertools.product(*[range(i) for i in range(1, n)]):
            up = [1 << i for i in range(n)]
            for i in range(n - 1, 0, -1): up[par[i - 1]] |= up[i]
            yield n, up, [s for s in range(1 << n) if all(up[i] & ~s == 0 for i in range(n) if s >> i & 1)]
def ev(f, s, n, up):
    if isv(f): return s[f]
    x = ev(f[1], s, n, up); y = ev(f[2], s, n, up) if len(f) > 2 else 0
    I = lambda p, q: sum(1 << i for i in range(n) if up[i] & p & ~q == 0)
    return {'>': lambda: I(x, y), '&': lambda: x & y, 'v': lambda: x | y, '~': lambda: I(x, y) & I(y, x), '-': lambda: I(x, 0)}[f[0]]()
ALG = list(algebras(5))
def refute(f, vs):
    for n, up, el in ALG:
        for t in itertools.product(el, repeat=len(vs)):
            if ev(f, dict(zip(vs, t)), n, up) != (1 << n) - 1: return True
    return False
def trees(k, at):
    if k == 0: return list(at)
    return [im(l, r) for i in range(k) for l in trees(i, at) for r in trees(k - 1 - i, at)]

# J01 the calculus: the algebras satisfy I-IV, V1, V2, and detachment
ok = all(ev(f, dict(zip('ABC', t)), n, up) == (1 << n) - 1 for n, up, el in ALG if n <= 4 for t in itertools.product(el, repeat=3)
         for k, f in schemas(a_, b_, c_).items() if k != 'V3')
ok &= all(ev(im('A', 'B'), {'A': (1 << n) - 1, 'B': y}, n, up) != (1 << n) - 1 for n, up, el in ALG for y in el if y != (1 << n) - 1)
J(ok, "I-IV, V1, V2, V2b hold in the algebras of all trees up to 4 points (3 variables), detachment keeps the top (up to 5 points)")
# J02 statement, complete at these sizes
def whole(fs, vs):
    d = r = 0
    for f in fs:
        if dec((), f):
            t = term([], f); c = comp(t)
            if con(c) != f or not judge(c): return None
            d += 1
        elif refute(f, vs): r += 1
        else: return None
    return d, r
F2 = [f for k in range(6) for f in trees(k, 'AB')]; x = whole(F2, 'AB')
J(x, "every -> formula in A, B up to 5 arrows (%d): derivation from I written and judged, or refuted where I-IV, V1, V2 hold: %s" % (len(F2), x))
F3 = [f for k in range(5) for f in trees(k, 'ABC')]; x = whole(F3, 'ABC')
J(x, "the same in A, B, C up to 4 arrows (%d): %s" % (len(F3), x))
# J04 forward: close instances under detachment, look at the pure formulas that fall out
def closure(names, parts, extra=()):
    th = set(extra)
    for A, B, C in itertools.product(parts, repeat=3):
        s = schemas(A, B, C); th |= {s[k] for k in names}
    waiting = {}; todo = list(th)
    while todo:
        f = todo.pop(); new = list(waiting.pop(f, ()))
        if not isv(f) and f[0] == '>':
            if f[1] in th: new.append(f[2])
            else: waiting.setdefault(f[1], []).append(f[2])
        for g in new:
            if g not in th: th.add(g); todo.append(g)
    return th
P0 = ['A', 'B']; parts = P0 + [(o, x, y) for o in '>&v~' for x in P0 for y in P0]
th = closure(G14, parts); pu = [f for f in th if pure(f)]; new = [f for f in pu if not isI(f)]
J(new and all(dec((), f) for f in pu), "forward search from I-IV, 18 kinds of parts: %d theorems, %d in -> alone (%d not axioms of I), all derivable from I" % (len(th), len(pu), len(new)))
pb = P0 + [('-', 'A'), ('-', 'B'), im('A', 'B'), ('v', 'A', 'B'), ('v', 'A', ('-', 'A')), ('-', ('-', 'A')), ('&', 'A', 'B')]
th = closure(G14 + ('V1', 'V2', 'V2b'), pb); pu = [f for f in th if pure(f)]
J(pu and all(dec((), f) for f in pu), "with barred parts and V1, V2, V2b: %d theorems, %d in -> alone, all derivable from I" % (len(th), len(pu)))
wrong = [im(im(A, B), im(B, A), ('~', A, C)) for A, B, C in itertools.product(P0, repeat=3)]
# A>A needs a detour that the bounded search may lack: it is derivable from I and given
pu = [f for f in closure(G14, parts, wrong + [im('A', 'A'), im('B', 'B')]) if pure(f)]
J(im('A', 'B') in pu and not dec((), im('A', 'B')), "control: with A~C in p. 22 r12 the same search does find A->B, not derivable from I")
# J07 the translation, own version
def T(X, P):
    if isv(X): return [X]
    if X[0] == '-': return [im(*T(X[1], P), 'f0')]
    a, b = T(X[1], P), T(X[2], P)
    if X[0] == '>': return [im(*a, y) for y in b]
    if X[0] == '&': return a + b
    if X[0] == '~': return [im(*a, y) for y in b] + [im(*b, y) for y in a]
    return [im(im(*a, p), im(*b, p), p) for p in P]
def ax_ok(names, parts, P):
    c = 0
    for name in names:
        if name == 'III3':                      # the dear one: conclusion A from the smaller parts, B and C from four
            for A, B, C in itertools.product(parts[:3], parts[:4], parts[:4]):
                for f in T(schemas(A, B, C)[name], P):
                    c += 1
                    if not pure(f) or not dec((), f): return None
            continue
        for t in {(A, B, C) for A, B, C in itertools.product(parts, repeat=3)} if name in ('I3', 'I4', 'II3', 'III3') else {(A, B, 'A') for A, B in itertools.product(parts, repeat=2)}:
            for f in T(schemas(*t)[name], P):
                c += 1
                if not pure(f) or not dec((), f): return None
    return c
q = ['A', 'B', ('&', 'A', 'B'), ('v', 'A', 'B'), ('~', 'A', 'B')]
c = ax_ok(G14, q, 'ABC'); J(c, "step 4 by the decision program: every member of T of the axioms I-IV, 5 kinds of parts (III 3: 4, its conclusion 3): %s formulas" % c)
q = ['A', ('-', 'A'), ('&', 'A', 'B'), ('v', ('-', 'A'), 'B'), ('~', 'A', ('-', 'B'))]
c = ax_ok(G14 + ('V1', 'V2', 'V2b'), q, ['A', 'B', 'f0'])
J(c, "I-IV, V1, V2, V2b with BARRED parts (5; III 3: 4 and 3), f0 in P (the case answer.md leaves unsaid): %s formulas" % c)
# J09 lemma (d) with free members: B = b1..bk, C = c1..cl, A = one formula (e1..em > p)
def case(k, l, m, P):
    b = ['b%d' % i for i in range(k)]; c = ['c%d' % i for i in range(l)]; z = im(*['e%d' % i for i in range(m)], 'p')
    return dec([im(*b, z), im(*c, z)] + [im(im(*b, p), im(*c, p), p) for p in P], z)
J(all(case(k, l, m, ['q', 'p']) and not case(k, l, m, ['q']) for k in (1, 2, 3) for l in (1, 2, 3) for m in range(4)),
  "lemma (d), lists of 1-3 free members and 0-3 premises in z: holds with p in P, fails without (the condition of step 2 is used)")
z = T(im(im('B', ('-', 'A')), im('C', ('-', 'A')), ('v', 'B', 'C'), ('-', 'A')), 'ABC')
J(not all(dec((), f) for f in z), "f0 must be in P: III 3 with a barred conclusion fails for P = {A, B, C}")
# J11 the V steps: from exactly the premises named, for free lists; and not without T(X>Y)
def v(k, l):
    x = ['x%d' % i for i in range(k)]; y = ['y%d' % i for i in range(l)]; nx, ny = im(*x, 'f0'), im(*y, 'f0')
    return (dec([im(*x, w) for w in y] + [ny] + x, 'f0') and not dec([ny] + x, 'f0') and dec([im(*x, nx)] + x, 'f0') and dec(x + [nx], 'f0'))
J(all(v(k, l) for k in range(1, 5) for l in range(1, 5)), "V1, V2, V2b: f0 follows from exactly the premises named, lists 1-4; V1 not without T(X->Y)")
J(not dec((), T(schemas(*'ABC')['V3'], ['A', 'f0'])[0]) and refute(im(im(im('A', 'B'), 'A'), 'A'), 'AB'), "the translation of V3 and Peirce's formula are not derivable from I")
print("%d of %d pass, %.0f s" % (N[1], N[0], time.time() - t0)); sys.exit(N[0] != N[1])
