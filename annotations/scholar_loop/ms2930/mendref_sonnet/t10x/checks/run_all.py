"""Referee's own checks for R061.  Uses none of the first reader's code."""
import itertools, random, time
from functools import lru_cache
t0 = time.time()
N = [0]
def J(ok, text):
    N[0] += 1; print("J%02d %s %s" % (N[0], "PASS" if ok else "FAIL", text), "[at %.0f s]" % (time.time() - t0), flush=True)
def I(a, b): return (">", a, b)
def chain(xs, y):
    for x in reversed(xs): y = I(x, y)
    return y
A, B, C, f0 = "A", "B", "C", "f0"

# ---- J01: S is the principal type of B (B (B W) C) (B B) with B = I4, C = I3, W = I2
cnt = itertools.count()
def walk(t, s):
    while isinstance(t, str) and t in s: t = s[t]
    return t
def full(t, s):
    t = walk(t, s); return t if isinstance(t, str) else (">", full(t[1], s), full(t[2], s))
def occurs(v, t): return t == v if isinstance(t, str) else occurs(v, t[1]) or occurs(v, t[2])
def unify(a, b, s):
    a, b = walk(a, s), walk(b, s)
    if a == b: return
    if isinstance(a, str): assert not occurs(a, full(b, s)); s[a] = b
    elif isinstance(b, str): unify(b, a, s)
    else: unify(a[1], b[1], s); unify(a[2], b[2], s)
def fresh():
    n = str(next(cnt)); a, b, c = "a" + n, "b" + n, "c" + n
    return {"B": I(I(b, c), I(I(a, b), I(a, c))), "C": I(I(a, I(b, c)), I(b, I(a, c))), "W": I(I(a, I(a, b)), I(a, b))}
def ty(e, s):
    if isinstance(e, str): return fresh()[e]
    f, x = ty(e[0], s), ty(e[1], s); r = "r" + str(next(cnt)); unify(f, I(x, r), s); return r
s = {}; t = full(ty((("B", (("B", ("B", "W")), "C")), ("B", "B")), s), s)
names = {}
def canon(t):
    if not isinstance(t, str): return (">", canon(t[1]), canon(t[2]))
    if t not in names: names[t] = "ABCDEFGH"[len(names)]
    return names[t]
J(canon(t) == I(I(A, I(B, C)), I(I(A, B), I(A, C))), "(A->(B->C))->((A->B)->(A->C)) is the type of a combination of I4, I3, I2 under detachment")

# ---- decision procedure (Dyckhoff's contraction-free calculus) for ->, &, v
@lru_cache(maxsize=None)
def prv(G, g):
    if isinstance(g, tuple):
        if g[0] == ">": return prv(G | {g[1]}, g[2])
        if g[0] == "&": return prv(G, g[1]) and prv(G, g[2])
    if g in G: return True
    for h in G:                                    # invertible left rules
        if not isinstance(h, tuple): continue
        R = G - {h}
        if h[0] == "&": return prv(R | {h[1], h[2]}, g)
        if h[0] == "|": return prv(R | {h[1]}, g) and prv(R | {h[2]}, g)
        a, b = h[1], h[2]
        if isinstance(a, str):
            if a in G: return prv(R | {b}, g)
        elif a[0] == "&": return prv(R | {I(a[1], I(a[2], b))}, g)
        elif a[0] == "|": return prv(R | {I(a[1], b), I(a[2], b)}, g)
    if isinstance(g, tuple) and g[0] == "|" and (prv(G, g[1]) or prv(G, g[2])): return True
    for h in G:
        if isinstance(h, tuple) and h[0] == ">" and isinstance(h[1], tuple) and h[1][0] == ">":
            (_, c, d), b = h[1], h[2]; R = G - {h}
            if prv(R | {I(d, b), c}, d) and prv(R | {b}, g): return True
    return False
def valid(f): return prv(frozenset(), f)

# ---- Kripke frames (rooted posets up to 4 points)
def frames():
    for n in (1, 2, 3, 4):
        pairs = [(i, j) for i in range(n) for j in range(i + 1, n)]
        for m in range(2 ** len(pairs)):
            le = {(i, i) for i in range(n)} | {p for k, p in enumerate(pairs) if m >> k & 1}
            if any((i, k) not in le for i, j in le for j2, k in le if j == j2): continue
            if all((0, j) in le for j in range(n)):
                up = [sum(1 << j for j in range(n) if (i, j) in le) for i in range(n)]
                ups = [u for u in range(2 ** n) if all(not (u >> i & 1) or u & up[i] == up[i] for i in range(n))]
                yield n, up, ups
FR = list(frames())
def arrow(x, y, fr): return sum(1 << i for i in range(fr[0]) if not (fr[1][i] & x & ~y))
def val(f, a, fr):
    if isinstance(f, str): return a[f]
    x, y = val(f[1], a, fr), val(f[2], a, fr)
    if f[0] == ">": return arrow(x, y, fr)
    if f[0] == "&": return x & y
    if f[0] == "|": return x | y
def atoms(f): return {f} if isinstance(f, str) else atoms(f[1]) | atoms(f[2])
def countermodel(f):
    vs = sorted(atoms(f))
    for fr in FR:
        for t in itertools.product(fr[2], repeat=len(vs)):
            if val(f, dict(zip(vs, t)), fr) != 2 ** fr[0] - 1: return True
    return False

# ---- J02 the frames keep the axioms
eq = lambda a, b: ("&", I(a, b), I(b, a))
neg = lambda a: I(a, f0)
ax = [("I1", I(A, I(B, A))), ("I2", I(I(A, I(A, B)), I(A, B))), ("I3", I(I(A, I(B, C)), I(B, I(A, C)))),
      ("I4", I(I(B, C), I(I(A, B), I(A, C)))), ("II1", I(("&", A, B), A)), ("II2", I(("&", A, B), B)),
      ("II3", I(I(A, B), I(I(A, C), I(A, ("&", B, C))))), ("III1", I(A, ("|", A, B))), ("III2", I(B, ("|", A, B))),
      ("III3", I(I(B, A), I(I(C, A), I(("|", B, C), A)))), ("IV1", I(eq(A, B), I(A, B))), ("IV2", I(eq(A, B), I(B, A))),
      ("IV3", I(I(A, B), I(I(B, A), eq(A, B)))), ("V1", I(I(A, B), I(neg(B), neg(A)))), ("V2", I(I(A, neg(A)), neg(A))),
      ("V2b", I(A, neg(neg(A))))]
J(all(not countermodel(f) and valid(f) for _, f in ax) and countermodel(I(neg(neg(A)), A)),
  "I-IV, V1, V2 (both forms) hold in all %d rooted frames up to 4 points; V3 does not (a bar read as -> f0)" % len(FR))

# ---- J03 the statement on all small pure formulas
def trees(k, at, ops):
    if k == 0: return list(at)
    return [(o, l, r) for i in range(k) for l in trees(i, at, ops) for r in trees(k - 1 - i, at, ops) for o in ops]
def nd(G, g, seen):                 # search for a normal natural-deduction proof from I alone
    while isinstance(g, tuple): G = G | {g[1]}; g = g[2]
    if (G, g) in seen: return False
    seen = seen | {(G, g)}
    for h in G:
        args = []
        while isinstance(h, tuple): args.append(h[1]); h = h[2]
        if h == g and all(nd(G, a, seen) for a in args): return True
    return False
tot = prov = bad = 0
for f in [f for k in range(6) for f in trees(k, "AB", ">")] + [f for k in range(5) for f in trees(k, "ABC", ">")]:
    tot += 1
    if nd(frozenset(), f, frozenset()): prov += 1; bad += not valid(f)
    else: bad += valid(f) or not countermodel(f)
    if time.time() - t0 > 30: bad += 1; break
J(bad == 0, "%d pure formulas (A,B to 5 arrows; A,B,C to 4): %d have a proof from I, the other %d fail in a frame that keeps I-IV; open or disagreeing: %d" % (tot, prov, tot - prov, bad))

# ---- the translation, written again
def T(f, P):
    if isinstance(f, str): return [f]
    a, b = T(f[1], P), T(f[2], P)
    if f[0] == ">": return [chain(a, y) for y in b]
    if f[0] == "&": return a + b
    return [I(chain(a, p), I(chain(b, p), p)) for p in P]
def P_of(f, extra=()): return sorted(atoms(f) | set(extra))

# ---- J04 axiom instances
parts = ["A", "B", "C", I(A, B), ("&", A, B), ("|", A, B)]
def inst(f, s): return s.get(f, f) if isinstance(f, str) else (f[0], inst(f[1], s), inst(f[2], s))
def group(names, extra, sample):
    n = 0; rnd = random.Random(5)
    for name, f in ax:
        if name not in names: continue
        combos = list(itertools.product(parts, repeat=3)); rnd.shuffle(combos)
        for c in combos[:sample]:
            g = inst(f, dict(zip("ABC", c)))
            for m in T(g, P_of(g, extra)):
                n += 1
                if not valid(m): return -1
    return n
n = group([a for a, _ in ax if a[0] != "V"], (), 30)
J(n > 0, "all members of T(instance) derivable from I, 13 axioms of I-IV, 30 instances each with compound parts: %d members" % n)
n = group(("V1", "V2", "V2b"), (f0,), 30)
J(n > 0, "the same for V1, V2, V2b with f0 in P (the argument answer.md leaves to samples): %d members" % n)

# ---- J06 the theorem in its stronger form, over all small mixed formulas
tot = v = bad = 0
pool = [f for k in range(4) for f in trees(k, "AB", (">", "&", "|"))]
for f in pool:
    tot += 1
    if valid(f):
        v += 1; bad += not all(valid(m) for m in T(f, P_of(f)))
    if time.time() - t0 > 45: break
J(bad == 0 and v > 100, "of %d formulas in A,B with up to 3 of ->,&,v (all of them: %s), %d derivable; T of each is derivable in ->; failures %d" % (tot, tot == len(pool), v, bad))

# ---- J07 lemma (d) with arbitrary premise lists, and the need for p in P
rnd = random.Random(9)
small = [f for k in range(3) for f in trees(k, "ABC", ">")]
ok = True
for _ in range(400):
    X = rnd.sample(small, rnd.randint(1, 3)); Y = rnd.sample(small, rnd.randint(1, 3)); c = rnd.sample(small, rnd.randint(0, 2)); p = rnd.choice("ABC")
    z = chain(c, p); d = I(chain(X, p), I(chain(Y, p), p))
    ok &= valid(chain([chain(X, z), chain(Y, z), d], z))
outside = chain([I(A, C), I(B, C), I(I(A, A), I(I(B, A), A)), I(I(A, B), I(I(B, B), B))], C)
J(ok and not valid(outside), "(d): T(X)=>z, T(Y)=>z, d_p give z for 400 random lists; with d_p only for p in {A,B} the case z = C fails")

# ---- J08 the remarks on V3 and on r12.1
v3 = I(I(I(A, f0), f0), A); peirce = I(I(I(A, B), A), A)
a_c = I(I(I(A, A), I(I(A, A), I(A, "C"))), I(A, "C"))      # the instance B := A of the wrong IV3 with IV1
J(countermodel(v3) and countermodel(peirce) and valid(a_c) and countermodel(I(A, "C")),
  "translation of V3 and Peirce's formula fail; with A~C in IV3 one gets A->C, which is not derivable without it")
print("%.0f s" % (time.time() - t0))
