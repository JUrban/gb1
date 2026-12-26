"""Referee's own checks for R061.  Shares no code with proof/checks or tools.
Formulas: a variable is a string; (op, a, b) with op in '>', '&', 'v', '~'; ('n', a) is a bar."""
import itertools, sys, time
from functools import lru_cache
sys.setrecursionlimit(20000)
t0 = time.time()
res = []
def J(ok, text):
    res.append(bool(ok))
    print("J%02d %s %s" % (len(res), "PASS" if ok else "FAIL", text), flush=True)

def I(a, b): return ('>', a, b)

# ---- decision procedure for minimal logic (Dyckhoff's contraction-free calculus G4ip without falsum)
def norm(f):
    if isinstance(f, str): return f
    if f[0] == 'n': return I(norm(f[1]), 'f0')
    a, b = norm(f[1]), norm(f[2])
    if f[0] == '~': return ('&', I(a, b), I(b, a))
    return (f[0], a, b)

@lru_cache(maxsize=None)
def pr(G, g):
    if g in G: return True
    if not isinstance(g, str):
        if g[0] == '>': return pr(G | {g[1]}, g[2])
        if g[0] == '&': return pr(G, g[1]) and pr(G, g[2])
    for h in G:                                   # invertible left rules
        if isinstance(h, str): continue
        rest = G - {h}
        if h[0] == '&': return pr(rest | {h[1], h[2]}, g)
        if h[0] == 'v': return pr(rest | {h[1]}, g) and pr(rest | {h[2]}, g)
        a, b = h[1], h[2]
        if isinstance(a, str):
            if a in G: return pr(rest | {b}, g)
        elif a[0] == '&': return pr(rest | {I(a[1], I(a[2], b))}, g)
        elif a[0] == 'v': return pr(rest | {I(a[1], b), I(a[2], b)}, g)
    if not isinstance(g, str) and g[0] == 'v':
        if pr(G, g[1]) or pr(G, g[2]): return True
    for h in G:
        if not isinstance(h, str) and h[0] == '>' and not isinstance(h[1], str) and h[1][0] == '>':
            c, d, b = h[1][1], h[1][2], h[2]
            rest = G - {h}
            if pr(rest | {c, I(d, b)}, d) and pr(rest | {b}, g): return True
    return False
# pure -> formulas have their own, faster procedure: goal-directed search, premises only grow, loops cut
def split(f):
    xs = []
    while not isinstance(f, str): xs.append(f[1]); f = f[2]
    return xs, f
def pure(f): return isinstance(f, str) or (f[0] == '>' and pure(f[1]) and pure(f[2]))
def atom(G, p):
    """least fixed point over the contexts reachable from (G, p)"""
    deps, stack = {}, [(G, p)]
    while stack:
        k = stack.pop()
        if k in deps: continue
        alts = []
        for h in k[0]:
            xs, q = split(h)
            if q != k[1]: continue
            need = []
            for x in xs:
                ys, r = split(x); need.append((k[0] | frozenset(ys), r))
            alts.append(need); stack.extend(need)
        deps[k] = alts
        if len(deps) > 20000: raise RuntimeError('search too large')
    true, more = set(), True
    while more:
        more = False
        for k, alts in deps.items():
            if k not in true and any(all(n in true for n in need) for need in alts): true.add(k); more = True
    return (G, p) in true
def provable(f):
    f = norm(f)
    if pure(f):
        xs, p = split(f); return atom(frozenset(xs), p)
    return pr(frozenset(), f)

a, b, c = 'a', 'b', 'c'
peirce = I(I(I(a, b), a), a)
S = I(I(a, I(b, c)), I(I(a, b), I(a, c)))
J(provable(S) and provable(I(a, a)) and not provable(peirce) and not provable(I(I(('n', ('n', a)), a), 'b'))
  and provable(I(a, ('n', ('n', a)))) and not provable(I(('n', ('n', a)), a)),
  "my decision procedure: S, A->A, A->~~A provable; Peirce and ~~A->A not")

# ---- the axioms as on page 22 (r05 line 4 and r12 in the form the ink shows)
A, B, C = 'A', 'B', 'C'
AX = {
 'I1': I(A, I(B, A)), 'I2': I(I(A, I(A, B)), I(A, B)), 'I3': I(I(A, I(B, C)), I(B, I(A, C))),
 'I4': I(I(B, C), I(I(A, B), I(A, C))),
 'II1': I(('&', A, B), A), 'II2': I(('&', A, B), B), 'II3': I(I(A, B), I(I(A, C), I(A, ('&', B, C)))),
 'III1': I(A, ('v', A, B)), 'III2': I(B, ('v', A, B)), 'III3': I(I(B, A), I(I(C, A), I(('v', B, C), A))),
 'IV1': I(('~', A, B), I(A, B)), 'IV2': I(('~', A, B), I(B, A)), 'IV3': I(I(A, B), I(I(B, A), ('~', A, B))),
 'V1': I(I(A, B), I(('n', B), ('n', A))), 'V2': I(I(A, ('n', A)), ('n', A)), 'V2b': I(A, ('n', ('n', A))),
 'V3': I(('n', ('n', A)), A)}

# ---- finite Heyting algebras: up-sets of all orders on at most 4 points
def algebras(n):
    pairs = [(i, j) for i in range(n) for j in range(i + 1, n)]
    seen = set()
    for mask in range(1 << len(pairs)):
        le = {(i, i) for i in range(n)} | {p for k, p in enumerate(pairs) if mask >> k & 1}
        if any((i, j) in le and (j, k) in le and (i, k) not in le for i in range(n) for j in range(n) for k in range(n)):
            continue
        up = [sum(1 << j for j in range(n) if (i, j) in le) for i in range(n)]
        sets = tuple(s for s in range(1 << n) if all(not s >> i & 1 or s & up[i] == up[i] for i in range(n)))
        if (n, sets) not in seen:
            seen.add((n, sets))
            imp = {(x, y): sum(1 << i for i in range(n) if not (up[i] & x & ~y)) for x in sets for y in sets}
            yield (1 << n) - 1, sets, imp
ALG = [h for n in (1, 2, 3, 4) for h in algebras(n)]
def ev(f, h, e):
    top, sets, imp = h
    if isinstance(f, str): return e[f]
    if f[0] == 'n': return imp[ev(f[1], h, e), e['f0']]
    x, y = ev(f[1], h, e), ev(f[2], h, e)
    if f[0] == '>': return imp[x, y]
    if f[0] == '&': return x & y
    if f[0] == 'v': return x | y
    return imp[x, y] & imp[y, x]
def vars_of(f): return {f} if isinstance(f, str) else set().union(*map(vars_of, f[1:]))
def valid_in(f, h):
    vs = sorted(vars_of(f) | ({'f0'} if "'n'" in repr(f) else set()))
    return all(ev(f, h, dict(zip(vs, t))) == h[0] for t in itertools.product(h[1], repeat=len(vs)))
names14 = [k for k in AX if k[0] == 'I']
J(all(valid_in(AX[k], h) for k in names14 for h in ALG),
  "all 13 axioms of I-IV valid in the %d up-set algebras of orders on 1-4 points" % len(ALG))

def trees(k, at):
    if k == 0: return list(at)
    return [I(l, r) for i in range(k) for l in trees(i, at) for r in trees(k - 1 - i, at)]
def statement(forms):
    """each pure formula: provable from I, or refuted in an algebra where I-IV hold (so not derivable from I-IV)"""
    np_, nr, open_ = 0, 0, 0
    for f in forms:
        if provable(f): np_ += 1; continue
        vs = sorted(vars_of(f))
        if any(ev(f, h, dict(zip(vs, t))) != h[0] for h in ALG for t in itertools.product(h[1], repeat=len(vs))): nr += 1
        else: open_ += 1
    return np_, nr, open_
r = statement([f for k in range(5) for f in trees(k, 'abc')])
J(r[2] == 0, "statement, all %d pure formulas in a,b,c up to 4 arrows: %d provable from I, %d refuted, %d open" % (sum(r), *r))
r = statement(trees(5, 'ab'))
J(r[2] == 0, "statement, all %d pure formulas in a,b with 5 arrows: %d provable, %d refuted, %d open" % (sum(r), *r))

# ---- my own translation
def chain(xs, y):
    for x in reversed(xs): y = I(x, y)
    return y
def T(f, P):
    if isinstance(f, str): return [f]
    x = T(f[1], P)
    if f[0] == 'n': return [chain(x, 'f0')]
    y = T(f[2], P)
    if f[0] == '>': return [chain(x, m) for m in y]
    if f[0] == '&': return x + y
    if f[0] == '~': return T(I(f[1], f[2]), P) + T(I(f[2], f[1]), P)
    return [I(chain(x, p), I(chain(y, p), p)) for p in P]
def inst(f, s): return s.get(f, f) if isinstance(f, str) else (f[0],) + tuple(inst(g, s) for g in f[1:])

def step4(names, parts):
    n = 0
    for k in names:
        vs = sorted(vars_of(AX[k]))
        for t in itertools.product(parts, repeat=len(vs)):
            F = inst(AX[k], dict(zip(vs, t)))
            P = sorted(vars_of(F) | {'f0'})
            for m in T(F, P):
                n += 1
                if not provable(m): return (k, t)
    return n
parts = [a, b, I(a, b), ('&', a, b), ('v', a, b), ('n', a), ('~', a, b)]
r = step4(names14, parts)
J(isinstance(r, int), "step 4, I-IV with 7 parts including bars (the case answer.md does not spell out): %s" % r)
r = step4(['V1', 'V2', 'V2b'], parts + [('n', ('v', a, ('n', b)))])
J(isinstance(r, int), "step 4, V1, V2, V2b likewise: %s translated formulas provable" % r)
r = step4(['V3'], [a])
J(not isinstance(r, int), "control: the translation of V3 is not provable")

# ---- the whole theorem (steps 1-5 together): X provable in minimal logic => every member of T(X) provable
def forms(k):
    if k == 0: return [a, b]
    out = [('n', x) for x in forms(k - 1)]
    for i in range(k):
        out += [(o, x, y) for o in '>&v~' for x in forms(i) for y in forms(k - 1 - i)]
    return out
n = m = 0; bad = None
for k in range(4):
    for F in forms(k):
        if time.time() - t0 > 40: bad = bad or 'time'; break
        if provable(F):
            n += 1
            for z in T(F, ['a', 'b', 'f0']):
                m += 1
                if not provable(z): bad = bad or F
J(bad is None, "all formulas in a, b with up to 3 connectives (&, v, ~, bar): %d provable ones, %d translated members provable (first failure: %s)" % (n, m, bad))

def follows(prem, z):
    xs, p = split(z); return atom(frozenset(prem) | frozenset(xs), p)
# ---- lemma (d), and the point of P: a case split with P too small is not enough
X, Y, Z = ('v', a, b), ('&', a, ('n', b)), ('v', b, ('&', a, c))
P = ['a', 'b', 'c', 'f0']
bad = 0; n = 0
for X_, Y_, Z_ in itertools.permutations([X, Y, Z, I(a, b), c, ('n', c)], 3):
    prem = T(I(X_, Z_), P) + T(I(Y_, Z_), P) + T(('v', X_, Y_), P)
    for z in T(Z_, P):
        n += 1; bad += not follows(prem, z)
    if time.time() - t0 > 50: break
J(bad == 0, "lemma (d): %d members of T(Z) follow from T(X->Z), T(Y->Z), T(XvY); %d fail" % (n, bad))
q = [I(I(a, 'b'), I(I(c, 'b'), 'b'))]
J(not follows(q + [I(a, 'd'), I(c, 'd')], 'd'), "control: without d_p for the end variable p of z, lemma (d) fails")

print("%d of %d pass, %.0f s" % (sum(res), len(res), time.time() - t0))
sys.exit(not all(res))
