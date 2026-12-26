"""Referee's own checks for R061.  Uses nothing of proof/ or tools/.  Formulas: str | (op, a, b), op in > & | ="""
import itertools as it, sys, time
sys.setrecursionlimit(9000); t0 = time.time(); N = [0, 0]
def J(ok, s): N[0] += 1; N[1] += bool(ok); print("J%02d %s %s" % (N[0], "PASS" if ok else "FAIL", s))
def I(*x):
    r = x[-1]
    for a in x[-2::-1]: r = (">", a, r)
    return r
A, B, C = "ABC"
def ax(A, B, C):
    a, o, e = ("&", A, B), ("|", A, B), ("=", A, B)
    return {"I1": I(A, B, A), "I2": I(I(A, A, B), A, B), "I3": I(I(A, B, C), B, A, C), "I4": I(I(B, C), I(A, B), A, C),
      "II1": I(a, A), "II2": I(a, B), "II3": I(I(A, B), I(A, C), A, ("&", B, C)),
      "III1": I(A, o), "III2": I(B, o), "III3": I(I(B, A), I(C, A), ("|", B, C), A),
      "IV1": I(e, I(A, B)), "IV2": I(e, I(B, A)), "IV3": I(I(A, B), I(B, A), e)}
# --- backward search in the calculus of -> alone (sound and complete for I: normal proofs, loop test)
def split(f):
    h = []
    while f[0] == ">": h.append(f[1]); f = f[2]
    return h, f
memo = {}
def prov(f, ctx=frozenset(), path=()):
    h, p = split(f); ctx = ctx | set(h); k = (ctx, p)
    if memo.get(k): return True
    if k in path: return False
    for g in ctx:
        a, q = split(g)
        if q == p and all(prov(x, ctx, path + (k,)) for x in a): memo[k] = True; return True
    return False
# --- the translation, written anew
def T(f, P):
    if isinstance(f, str): return [f]
    x, y = T(f[1], P), T(f[2], P)
    if f[0] == ">": return [I(*x, b) for b in y]
    if f[0] == "&": return x + y
    if f[0] == "=": return [I(*x, b) for b in y] + [I(*y, a) for a in x]
    return [I(I(*x, p), I(*y, p), p) for p in P]
# --- Kripke frames: rooted trees; a value is a set of worlds closed upwards (bit mask)
def frames(n):
    for par in it.product(*[range(i) for i in range(1, n)]):
        up = [1 << i for i in range(n)]
        for i in range(n - 1, 0, -1): up[par[i - 1]] |= up[i]
        yield up, [s for s in range(1 << n) if all(up[i] & ~s == 0 for i in range(n) if s >> i & 1)]
def ops(up, U):
    im = {(a, b): sum(1 << i for i, u in enumerate(up) if u & a & ~b == 0) for a in U for b in U}
    return {">": im.__getitem__, "&": lambda t: t[0] & t[1], "|": lambda t: t[0] | t[1], "=": lambda t: im[t] & im[t[1], t[0]]}
def ev(f, v, O): return v[f] if isinstance(f, str) else O[f[0]]((ev(f[1], v, O), ev(f[2], v, O)))
FR = [(up, U, ops(up, U)) for n in range(1, 6) for up, U in frames(n)]
def trees(k, at):
    if k == 0: return list(at)
    return [(">", l, r) for i in range(k) for l in trees(i, at) for r in trees(k - 1 - i, at)]

ok = all(ev(f, dict(zip("ABC", v)), O) == (1 << len(up)) - 1 for up, U, O in FR if len(up) < 5
         for v in it.product(U, repeat=3) for f in ax(A, B, C).values())
J(ok, "I-IV hold in every rooted tree frame up to 4 worlds, all values")
def decide(forms, vs):
    yes = no = 0; left = []
    for f in forms:
        if prov(f): yes += 1; continue
        for up, U, O in FR:
            if len(up) < 5 and any(ev(f, dict(zip(vs, v)), O) & 1 == 0 for v in it.product(U, repeat=len(vs))): no += 1; break
        else: left.append(f)
    return yes, no, left
y, n, l = decide([f for k in range(6) for f in trees(k, "AB")], "AB")
J(not l and y and n, "every -> formula in A,B up to 5 arrows: %d derivable from I, %d refuted in a frame where I-IV hold, %d undecided" % (y, n, len(l)))
y, n, l = decide([f for k in range(5) for f in trees(k, "ABC")], "ABC")
J(not l and y and n, "the same in A,B,C up to 4 arrows: %d, %d, %d" % (y, n, len(l)))
J(all(T(f, "ABC") == [f] for k in range(6) for f in trees(k, "AB")), "own translation leaves -> formulas alone, up to 5 arrows")
parts = [A, B, I(A, B), ("&", A, B), ("|", A, B), ("=", A, B), ("|", ("&", A, B), C), I(("|", A, B), ("&", B, C))]
cnt = 0; bad = []
for t in it.product(parts, repeat=3):
    for k, f in ax(*t).items():
        for g in T(f, "ABC"):
            cnt += 1
            if not prov(g): bad.append((k, t))
J(not bad, "step 4 by own prover: %d translated instances of I-IV, 8 parts in all combinations" % cnt)
# lemma (d) for every pure Z, and the need for the head of Z in P
Zs = [f for k in range(4) for f in trees(k, "ABC")]
J(all(prov(I(I(A, Z), I(B, Z), *T(("|", A, B), "ABC"), Z)) for Z in Zs), "lemma (d): X=A, Y=B, all %d pure Z in A,B,C up to 3 arrows" % len(Zs))
J(not prov(I(I(A, C), I(B, C), *T(("|", A, B), "AB"), C)), "lemma (d) fails if the head of Z is not in P: step 1 is needed")
# forward: detachment closure of instances with small parts, taken over I-IV
small = [A, B, I(A, B), I(A, A), ("&", A, B), ("|", A, B), ("=", A, B), ("|", A, A), ("&", A, A), ("=", A, A)]
th = {f for t in it.product(small, repeat=3) for f in ax(*t).values()}; first = len(th)
for r in range(3): th |= {f[2] for f in th if f[0] == ">" and f[1] in th}
pure = lambda f: isinstance(f, str) or (f[0] == ">" and pure(f[1]) and pure(f[2]))
new = [f for f in th if pure(f)]
J(all(prov(g) for f in th for g in T(f, "AB")), "forward closure under detachment, 3 rounds: %d instances, %d theorems; T of each derivable from I" % (first, len(th)))
J(len(new) > 50 and all(prov(f) for f in new), "of these %d are in -> alone, each derivable from I" % len(new))
# K01's formula by hand-written condensed lines, own judge
def S(a, b, c):
    L = []
    def x(k, *t): L.append(ax(*t)[k]); return L[-1]
    def mp(m, j): assert m in L and j in L and j[:2] == (">", m); L.append(j[2]); return j[2]
    ab, ac, bc = I(a, b), I(a, c), I(b, c)
    def comp(f, g): return mp(f, mp(g, x("I4", f[1], f[2], g[2])))
    f = mp(x("I4", a, b, c), x("I4", a, bc, I(ab, ac)))
    g = x("I3", a, ab, ac); h = mp(x("I2", a, c, c), x("I4", ab, I(a, ac), ac))
    return comp(comp(f, g), h), len(L)
s, k = S(A, B, C); J(s == I(I(A, B, C), I(A, B), A, C), "distribution formula from I2, I3, I4 in %d lines" % k)
f = I(I(A, B), I(B, A), ("=", A, C))
J(not all(prov(g) for g in T(f, "ABC")) and prov(I(A, A)) and not prov(I(I(I(A, B), A), A)) and not prov(I(A, C)),
  "with A~C in r12 the translation fails; prover refuses Peirce and A->C")
print("%d of %d pass, %.0f s" % (N[1], N[0], time.time() - t0)); sys.exit(N[0] != N[1])
