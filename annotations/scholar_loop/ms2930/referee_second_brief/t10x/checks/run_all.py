"""Referee's own checks for R061; uses nothing of proof/.  Formulas: str = variable, (op, x, y) with op in > & v ~ ."""
import itertools, sys, time
from functools import lru_cache
sys.setrecursionlimit(10000)
t0 = time.time(); res = []
def J(ok, text):
    res.append(bool(ok)); print("J%02d %s %s" % (len(res), "PASS" if ok else "FAIL", text), flush=True)
def i(*xs):
    r = xs[-1]
    for x in reversed(xs[:-1]): r = (">", x, r)
    return r
def ch(l, y): return i(*l, y)
A, B, C, D, E = "ABCDE"
AX = {"I1": i(A, B, A), "I2": i(i(A, A, B), A, B), "I3": i(i(A, B, C), B, A, C), "I4": i(i(B, C), i(A, B), A, C),
      "II1": i(("&", A, B), A), "II2": i(("&", A, B), B), "II3": i(i(A, B), i(A, C), A, ("&", B, C)),
      "III1": i(A, ("v", A, B)), "III2": i(B, ("v", A, B)), "III3": i(i(B, A), i(C, A), ("v", B, C), A),
      "IV1": i(("~", A, B), A, B), "IV2": i(("~", A, B), B, A), "IV3": i(i(A, B), i(B, A), ("~", A, B))}
def vs(f): return {f} if isinstance(f, str) else vs(f[1]) | vs(f[2])
def pure(f): return isinstance(f, str) or (f[0] == ">" and pure(f[1]) and pure(f[2]))

# terminating sequent calculus for -> alone (contraction-free, Vorobev/Dyckhoff)
@lru_cache(None)
def pv(G, g):
    if not isinstance(g, str): return pv(G | {g[1]}, g[2])
    if g in G: return True
    for h in G:
        if not isinstance(h, str) and isinstance(h[1], str) and h[1] in G: return pv((G - {h}) | {h[2]}, g)
    for h in G:
        if not isinstance(h, str) and not isinstance(h[1], str):
            R = G - {h}; c, d = h[1][1], h[1][2]
            if pv(R | {i(d, h[2])}, h[1]) and pv(R | {h[2]}, g): return True
    return False
def prov(f, G=()): return pv(frozenset(G), f)

# finite Heyting algebras: up-sets of small rooted trees
def algebra(par):
    n = len(par); up = []
    for x in range(n):
        up.append(sum(1 << y for y in range(n) if x in anc(par, y)))
    H = [s for s in range(1 << n) if all(up[x] & ~s == 0 for x in range(n) if s >> x & 1)]
    ix = {s: k for k, s in enumerate(H)}
    im = [[ix[sum(1 << x for x in range(n) if up[x] & a & ~b == 0)] for b in H] for a in H]
    an = [[ix[a & b] for b in H] for a in H]; o = [[ix[a | b] for b in H] for a in H]
    eq = [[an[im[a][b]][im[b][a]] for b in range(len(H))] for a in range(len(H))]
    return len(H), ix[(1 << n) - 1], {">": im, "&": an, "v": o, "~": eq}
def anc(par, y):
    r = {y}
    while par[y] is not None: y = par[y]; r.add(y)
    return r
ALG = sorted((algebra((None,) + p) for n in range(5) for p in itertools.product(*[range(k + 1) for k in range(n)])), key=lambda a: a[0])
ALG = [a for a in ALG if a[0] <= 17]
def val(f, a, T): return a[f] if isinstance(f, str) else T[f[0]][val(f[1], a, T)][val(f[2], a, T)]
def refuted(f):
    v = sorted(vs(f))
    return any(val(f, dict(zip(v, t)), T) != top for n, top, T in ALG for t in itertools.product(range(n), repeat=len(v)))
J(not any(refuted(f) for f in AX.values()) and all(T[">"][top][y] != top for n, top, T in ALG for y in range(n) if y != top),
  "%d finite tables with -> & v ~ : all 13 axioms I-IV always distinguished, detachment kept" % len(ALG))

def trees(k, at):
    if k == 0: return list(at)
    return [(">", l, r) for j in range(k) for l in trees(j, at) for r in trees(k - 1 - j, at)]
F = [f for k in range(6) for f in trees(k, "AB")] + [f for k in range(5) for f in trees(k, "ABC") if len(vs(f)) == 3]
p = sum(prov(f) for f in F); both = sum(prov(f) and refuted(f) for f in F); none = [f for f in F if not prov(f) and not refuted(f)]
J(both == 0 and not none, "the statement itself: of %d pure formulas (A,B to 5 arrows; A,B,C to 4) %d follow from I, every other one is refuted in a table where I-IV hold; left over %d" % (len(F), p, len(none)))

# condensed detachment from I-IV
def ren(f, pre): return pre + f if isinstance(f, str) else (f[0], ren(f[1], pre), ren(f[2], pre))
def unify(a, b):
    s = {}
    def w(x):
        while isinstance(x, str) and x in s: x = s[x]
        return x
    def occ(v, x):
        x = w(x); return x == v if isinstance(x, str) else occ(v, x[1]) or occ(v, x[2])
    st = [(a, b)]
    while st:
        x, y = st.pop(); x, y = w(x), w(y)
        if x == y: continue
        if isinstance(x, str):
            if occ(x, y): return None
            s[x] = y
        elif isinstance(y, str): st.append((y, x))
        elif x[0] != y[0]: return None
        else: st += [(x[1], y[1]), (x[2], y[2])]
    def out(x):
        x = w(x); return x if isinstance(x, str) else (x[0], out(x[1]), out(x[2]))
    return out
def size(f): return 1 if isinstance(f, str) else 1 + size(f[1]) + size(f[2])
def canon(f, m):
    if isinstance(f, str): return m.setdefault(f, "x%d" % len(m))
    return (f[0], canon(f[1], m), canon(f[2], m))
known = {canon(f, {}): None for f in AX.values()}; todo = sorted(known, key=size); done = []; hard = []
while todo and len(done) < 200:
    todo.sort(key=size); f = todo.pop(0); done.append(f)
    for g in list(done):
        for x, y in ((f, g), (g, f)):
            if isinstance(x, str) or x[0] != ">": continue      # the major premise is an implication
            x2, y2 = ren(x, "l"), ren(y, "r"); u = unify(x2[1], y2)
            if not u: continue
            r = u(x2[2])
            if size(r) > 23: continue
            r = canon(r, {})
            if r not in known: known[r] = None; todo.append(r)
pu = [f for f in known if pure(f)]
J(len(pu) > 100 and all(prov(f) for f in pu), "forward: %d formulas got from I-IV by detachment with most general substitutions, %d of them pure, all of these follow from I" % (len(known), len(pu)))

# the translation, written anew from step 2
def T(X, P):
    if isinstance(X, str): return [X]
    a, b = T(X[1], P), T(X[2], P)
    if X[0] == ">": return [ch(a, y) for y in b]
    if X[0] == "&": return a + b
    if X[0] == "~": return [ch(a, y) for y in b] + [ch(b, x) for x in a]
    return [i(ch(a, q), ch(b, q), q) for q in P]
def sub(f, s): return s.get(f, f) if isinstance(f, str) else (f[0], sub(f[1], s), sub(f[2], s))
parts = [A, i(A, B), ("&", A, B), ("v", A, B), ("v", ("&", A, B), i(B, A)), i(("v", A, B), ("&", B, A))]
cnt = 0; ok = True
for n, f in AX.items():
    v = sorted(vs(f))
    for t in itertools.product(parts if len(v) < 3 else parts[:4], repeat=len(v)):
        for g in T(sub(f, dict(zip(v, t))), "AB"): cnt += 1; ok &= pure(g) and prov(g)
J(ok, "step 4: %d translated members of instances of the 13 axioms, all follow from I" % cnt)
def head(f):
    while not isinstance(f, str): f = f[2]
    return f
J(all(head(g) in "ABC" for X in parts for Y in parts for o in ">&v~" for g in T((o, X, Y), "ABC")) and all(T(f, "ABC") == [f] for f in F),
  "step 2: every member ends in a variable of P; pure formulas unchanged")

# lemma (d)
d = lambda q, X=A, Y=B: i(i(X, q), i(Y, q), q)
J(not prov(d(E), [d(D)]) and not val(i(d(D), d(E)), dict(A=0, B=0, D=1, E=0), {">": [[1, 1], [0, 1]]}),
  "(d) as argued is no inference: from the premise d_D the formula with E put for D does not follow (A=B=E=false, D=true)")
z = i(C, A); s = sub(d(A), {A: z})
J(s != i(i(A, z), i(B, z), z) and s == i(i(z, z), i(B, z), z), "(d): if p occurs in T(X), putting z for p in d_p changes T(X) too and is another formula")
J(not prov(E, [d(A), d(B), d(D), i(A, E), i(B, E)]), "(d) needs more than 'd_p for every p in P': with z = E, E not in P, the conclusion fails")
Z = [f for k in range(3) for f in trees(k, "ABC")]; n = 0; ok = True
for X, Y in itertools.product(parts[:4], repeat=2):
    TX, TY = T(X, "ABC"), T(Y, "ABC")
    for z in Z[::2]:
        cs, q = [], z
        while not isinstance(q, str): cs.append(q[1]); q = q[2]
        a, b = ch(TX, z), ch(TY, z); dp = i(ch(TX, q), ch(TY, q), q)
        ok &= prov(ch(TX, q), [a] + cs) and prov(ch(TY, q), [b] + cs) and prov(q, [dp, ch(TX, q), ch(TY, q)]) and prov(z, [dp, a, b]); n += 1
J(ok, "(d) mended: z = c1..ck => p, premises c, use d_p for its last variable p only: %d cases, each part follows from I" % n)
bad = dict(AX, IV3=i(i(A, B), i(B, A), ("~", A, C)))["IV3"]
J(refuted(bad) and refuted(i(A, C)) and prov(i(A, A)), "r12.1 with C is not valid in the tables (with B it is, J01), and A->C is refuted")
print("%d of %d pass, %.0f s" % (sum(res), len(res), time.time() - t0)); sys.exit(not all(res))
