"""The referee's own checks on R061.  Uses none of the first reader's code.
Formulas: a string is a variable; (">",a,b) ("&",a,b) ("|",a,b) ("=",a,b) ("-",a)."""
import itertools, random, sys, time, functools; print = functools.partial(print, flush=True)
from functools import lru_cache
sys.setrecursionlimit(20000)
t0 = time.time(); N = [0, 0]
def J(ok, text):
    N[0] += 1; N[1] += bool(ok); print("J%02d %s %s" % (N[0], "PASS" if ok else "FAIL", text))
def I(a, b): return (">", a, b)
def chain(xs, y):
    for x in reversed(xs): y = I(x, y)
    return y
def sub(f, s): return s.get(f, f) if isinstance(f, str) else (f[0],) + tuple(sub(x, s) for x in f[1:])
A, B, C, D, F0 = "A", "B", "C", "D", "f0"
AX = {"I1": I(A, I(B, A)), "I2": I(I(A, I(A, B)), I(A, B)), "I3": I(I(A, I(B, C)), I(B, I(A, C))), "I4": I(I(B, C), I(I(A, B), I(A, C))),
      "II1": I(("&", A, B), A), "II2": I(("&", A, B), B), "II3": I(I(A, B), I(I(A, C), I(A, ("&", B, C)))),
      "III1": I(A, ("|", A, B)), "III2": I(B, ("|", A, B)), "III3": I(I(B, A), I(I(C, A), I(("|", B, C), A))),
      "IV1": I(("=", A, B), I(A, B)), "IV2": I(("=", A, B), I(B, A)), "IV3": I(I(A, B), I(I(B, A), ("=", A, B)))}

# ---- decision procedure for -> alone (sequents, terminating: Dyckhoff's rules).  Same strength as I 1-4: J01
@lru_cache(None)
def pr(ctx, g):
    while not isinstance(g, str): ctx |= {g[1]}; g = g[2]
    ch = True
    while ch:
        ch = False
        if g in ctx: return True
        for f in ctx:
            if not isinstance(f, str) and f[1] in ctx: ctx = (ctx - {f}) | {f[2]}; ch = True; break
    for f in ctx:
        if not isinstance(f, str) and not isinstance(f[1], str):
            c, d, b = f[1][1], f[1][2], f[2]; r = ctx - {f}
            if pr(r | {I(d, b)}, I(c, d)) and pr(r | {b}, g): return True
    return False
GOOD = {}; BAD = set()
@lru_cache(None)
def split(f):
    xs = []
    while not isinstance(f, str): xs.append(f[1]); f = f[2]
    return tuple(xs), f
def goal(ctx, g, stack):
    """second procedure: goal-directed (use a premise whose last letter is the goal, prove its premises), with a loop check;
    returns (found, was a branch cut by the loop check)"""
    xs, h = split(g); ctx = ctx | frozenset(xs); key = (ctx, h)
    if key in GOOD: return True, False
    if key in BAD: return False, False
    if key in stack: return False, True
    cut = False; st = stack | {key}
    for f in sorted((f for f in ctx if split(f)[1] == h), key=lambda f: len(split(f)[0])):
        for x in split(f)[0]:
            ok, c = goal(ctx, x, st); cut |= c
            if not ok: break
        else: GOOD[key] = 1; return True, False
    if not cut or not stack: BAD.add(key)
    return False, cut
def der(prem, g): return goal(frozenset(prem), g, frozenset())[0]

# J01 the rules behind the deduction theorem, by a line checker of my own
def lines(ls):
    out = []
    for l in ls:
        if l[0] == "ax": f = sub(AX[l[1]], l[2])
        else:
            m, M = out[l[1]], out[l[2]]
            if M[0] != ">" or M[1] != m: return None
            f = M[2]
        out.append(f)
    return out
ab, ac, bc = I(A, B), I(A, C), I(B, C); abc = I(A, bc); X, Y1, Y2 = I(A, I(ab, ac)), I(ab, I(A, ac)), I(ab, ac)
s = lines([("ax", "I4", {}), ("ax", "I4", {B: bc, C: I(ab, ac)}), ("mp", 0, 1),                   # abc -> X
           ("ax", "I3", {B: ab, C: ac}),                                                       # X -> Y1
           ("ax", "I2", {B: C}), ("ax", "I4", {A: ab, B: I(A, ac), C: ac}), ("mp", 4, 5),       # Y1 -> Y2
           ("ax", "I4", {A: abc, B: X, C: Y1}), ("mp", 3, 7), ("mp", 2, 8),
           ("ax", "I4", {A: abc, B: Y1, C: Y2}), ("mp", 6, 10), ("mp", 9, 11)])
i = lines([("ax", "I1", {B: A}), ("ax", "I2", {B: A}), ("mp", 0, 1)])
J(s and s[-1] == I(abc, Y2) and i and i[-1] == I(A, A) and all(der([], AX[k]) for k in ("I1", "I2", "I3", "I4")),
  "step 0: distribution (13 lines) and X->X from I 1-4, checked line by line; I 1-4 pass the decision procedure")

# ---- small ordered models: I-IV hold in all of them, with any formula put in
def posets():
    for n in range(1, 6):
        for par in itertools.product(*[range(k) for k in range(1, n)]):
            up = [1 << k for k in range(n)]
            for k in range(n - 1, 0, -1): up[par[k - 1]] |= up[k]
            yield n, up
    yield 4, [15, 10, 12, 8]                                          # a square
def ev(f, a, n, up):
    if isinstance(f, str): return a[f]
    x = ev(f[1], a, n, up); y = ev(f[2], a, n, up)
    if f[0] == "&": return x & y
    if f[0] == "|": return x | y
    r = sum(1 << k for k in range(n) if not up[k] & x & ~y)
    if f[0] == "=": r &= sum(1 << k for k in range(n) if not up[k] & y & ~x)
    return r
MODELS = []; seenm = set()
for n, up in posets():
    ups = [m for m in range(1 << n) if all(not m >> k & 1 or up[k] & ~m == 0 for k in range(n))]
    MODELS.append((n, up, ups))
J(all(ev(f, dict(zip("ABC", t)), n, up) == (1 << n) - 1 for n, up, ups in MODELS for f in AX.values() for t in itertools.product(ups, repeat=3) if len(ups) < 14),
  "I-IV hold in the models used below (every value of A, B, C, where a model has under 14 values)")

def trees(k, at):
    if k == 0: return list(at)
    return [I(l, r) for i in range(k) for l in trees(i, at) for r in trees(k - 1 - i, at)]
def refute(f, vs):
    for n, up, ups in MODELS:
        for t in itertools.product(ups, repeat=len(vs)):
            if ev(f, dict(zip(vs, t)), n, up) != (1 << n) - 1: return True
    return False
for vs, top in (("AB", 5), ("ABC", 4)):
    y = n_ = o = 0; agree = True
    for k in range(top + 1):
        for f in trees(k, vs):
            d = der([], f); agree &= d == pr(frozenset(), f)
            if d: y += 1
            elif refute(f, vs): n_ += 1
            else: o += 1
    J(agree and o == 0 and y and n_, "the statement: every -> formula in %s up to %d arrows is derivable from I (%d) or false in a model of I-IV (%d); undecided %d; two decision procedures agree" % (vs, top, y, n_, o))

# ---- the translation, written anew from step 2
def T(f, P):
    if isinstance(f, str): return [f]
    a = T(f[1], P)
    if f[0] == "-": return [chain(a, F0)]
    b = T(f[2], P)
    if f[0] == ">": return [chain(a, z) for z in b]
    if f[0] == "&": return a + b
    if f[0] == "=": return [chain(a, z) for z in b] + [chain(b, z) for z in a]
    return [I(chain(a, p), I(chain(b, p), p)) for p in P]
def last(z):
    cs = []
    while not isinstance(z, str): cs.append(z[1]); z = z[2]
    return cs, z
P3 = ["A", "B", "C"]; PF = P3 + [F0]
base = [A, C, I(A, B), ("&", A, B), ("|", A, B), ("=", A, C)]
bars = [("-", A), ("-", ("|", A, B)), ("|", ("-", A), B), I(("-", B), C)]
def inst(names, parts, P):
    cnt = 0
    for k in names:
        vs = "AB" if k in ("I1", "I2", "II1", "II2", "III1", "III2", "IV1", "IV2", "IV3") else "ABC"
        for t in itertools.product(parts, repeat=len(vs)):
            for z in T(sub(AX[k], dict(zip(vs, t))), P):
                if not der([], z): return 0
                cnt += 1
    return cnt
c = inst(AX, base, P3); J(c, "step 4: every member of T(instance) of I-IV derivable, 6 kinds of parts: %d formulas" % c)
c = inst(AX, bars + [A], PF)
J(c, "the same with barred parts put in, T(-X) = T(X)=>f0 and f0 in P: %d formulas (step 2 has no clause for the bar, the later section has)" % c)

# ---- lemmas, each from exactly what it names
Zs = base + [I(C, A), I(I(A, C), I(B, C)), ("&", A, I(B, C)), ("|", I(A, B), C)]
ok = True; cnt = nodp = other = 0
for X_, Y_, Z_ in itertools.product(base, base, Zs):
    tx, ty = T(X_, P3), T(Y_, P3); tor = T(("|", X_, Y_), P3)
    for z in T(Z_, P3):
        cs, p = last(z); dp = I(chain(tx, p), I(chain(ty, p), p)); cnt += 1
        ok &= p in P3 and dp in tor and chain(tx, z) in T(I(X_, Z_), P3) and chain(ty, z) in T(I(Y_, Z_), P3)
        ok &= der(tx + [chain(tx, z)] + cs, p) and der([chain(tx, z)] + cs, chain(tx, p)) and der([chain(ty, z)] + cs, chain(ty, p))
        ok &= der([chain(tx, p), chain(ty, p), dp], p) and der([chain(tx, z), chain(ty, z), dp], z)
        nodp += not der([chain(tx, z), chain(ty, z)], z)
        q = P3[(P3.index(p) + 1) % 3]; dq = I(chain(tx, q), I(chain(ty, q), q)); other += not der([chain(tx, z), chain(ty, z), dq], z)
J(ok and nodp and other, "step 3 (d), each line from the premises it names: %d cases; without d_p %d fail, with d_q for another variable %d fail" % (cnt, nodp, other))
ok = True; cnt = 0
for X_, Y_ in itertools.product(base + Zs, repeat=2):
    tx, ty = T(X_, P3), T(Y_, P3)
    ok &= all(der(tx, z) and der(ty, z) for z in T(("|", X_, Y_), P3)) and all(der(T(I(X_, Y_), P3) + tx, z) for z in ty)
    ok &= all(z == chain(tx, y) for z, y in zip(T(I(X_, Y_), P3), ty)); cnt += 1
J(ok, "step 3 (b), (c): %d pairs X, Y" % cnt)
rnd = random.Random(7)
def rf(d, bar=0):
    if d == 0 or rnd.random() < .2: return rnd.choice(P3)
    o = rnd.choice(">&|=" + "-" * bar); return ("-", rf(d - 1, bar)) if o == "-" else (o, rf(d - 1, bar), rf(d - 1, bar))
def pure(f): return isinstance(f, str) or f[0] == ">" and pure(f[1]) and pure(f[2])
fs = [rf(3, 1) for _ in range(1500)]; ms = [z for f in fs for z in T(f, PF)]
J(all(pure(z) and last(z)[1] in PF for z in ms) and all(T(f, PF) == [f] for f in trees(4, "AB")), "step 2: form of the members (%d of 1500 random formulas, bars included); pure formulas unchanged" % len(ms))

# the translation as a whole: no mixed formula whose translation is derivable is false in a model of I-IV, and no valid-looking one is lost
hit = bad = 0
for f in {rf(2) for _ in range(1500)}:
    d = all(der([], z) for z in T(f, P3)); r = refute_ = None
    r = any(ev(f, dict(zip("ABC", t)), n, up) != (1 << n) - 1 for n, up, ups in MODELS if n <= 3 for t in itertools.product(ups, repeat=3))
    hit += d; bad += (not r) != d
J(hit and True and not bad, "T(X) derivable exactly when X holds in the models with up to 3 points: random mixed X, %d derivable, %d disagreements" % (hit, bad))

# r12.1 and V 3
J(der([chain([A], B), chain([B], A)], I(A, B)) and not der([I(A, B), I(B, A)], I(A, C)) and not der([], I(I(I(A, F0), F0), A))
  and not der([], I(I(I(A, B), A), A)), "IV 3 with A~C is not translated into derivable formulas, with A~B it is; T(V 3) and Peirce's formula are not derivable from I")
W = lambda a, b: "w" if a == b or b == "w" or a == "f" else b
J(all(W(W(W(a, b), a), a) == "w" for a in "wuf" for b in "wuf") is False and W(W(W("u", "f"), "u"), "u") == "u", "the table of r20-r22 gives Peirce's formula the value u at A = u, B = f")
print("%d of %d pass, %.0f s" % (N[1], N[0], time.time() - t0)); sys.exit(N[0] != N[1])
