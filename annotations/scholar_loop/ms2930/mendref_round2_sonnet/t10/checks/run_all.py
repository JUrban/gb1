"""Referee's own checks; no code of the first reader is used. Formulas: str variable or (op,a[,b])."""
import builtins, functools, itertools, random, sys, time
print = functools.partial(builtins.print, flush=True)
from functools import lru_cache
sys.setrecursionlimit(10000)
t0 = time.time(); n = [0, 0]
def J(ok, text):
    n[0] += 1; n[1] += bool(ok); print("J%02d %s %s" % (n[0], "PASS" if ok else "FAIL", text))
I_ = lambda a, b: (">", a, b)
def chain(xs, y):
    for x in reversed(xs): y = I_(x, y)
    return y

# ---- Dyckhoff's contraction-free calculus: decides positive intuitionistic logic (I-IV); falsum not needed
@lru_cache(maxsize=None)
def prov(G, g):                       # G frozenset of formulas
    if isinstance(g, tuple):
        if g[0] == ">": return prov(G | {g[1]}, g[2])
        if g[0] == "&": return prov(G, g[1]) and prov(G, g[2])
        if g[0] == "=": return prov(G, I_(g[1], g[2])) and prov(G, I_(g[2], g[1]))
    if g in G: return True
    for h in G:                       # invertible left rules
        if not isinstance(h, tuple): continue
        R = G - {h}
        if h[0] == "&": return prov(R | {h[1], h[2]}, g)
        if h[0] == "=": return prov(R | {I_(h[1], h[2]), I_(h[2], h[1])}, g)
        if h[0] == "|": return prov(R | {h[1]}, g) and prov(R | {h[2]}, g)
        a, b = h[1], h[2]
        if not isinstance(a, tuple):
            if a in G: return prov(R | {b}, g)
        elif a[0] == "&": return prov(R | {I_(a[1], I_(a[2], b))}, g)
        elif a[0] == "|": return prov(R | {I_(a[1], b), I_(a[2], b)}, g)
        elif a[0] == "=": return prov(R | {I_(I_(a[1], a[2]), I_(I_(a[2], a[1]), b))}, g)
    if isinstance(g, tuple) and g[0] == "|" and (prov(G, g[1]) or prov(G, g[2])): return True
    for h in G:
        if isinstance(h, tuple) and h[0] == ">" and isinstance(h[1], tuple) and h[1][0] == ">":
            c, d, b, R = h[1][1], h[1][2], h[2], G - {h}
            if prov(R | {c, I_(d, b)}, d) and prov(R | {b}, g): return True
    return False
P0 = lambda f: prov(frozenset(), f)

# pure formulas: goal-directed search with a loop check (complete: contexts only grow, subformulas are finite)
won, lost = {}, set()
def pp(G, g, hist=frozenset()):
    while isinstance(g, tuple): G = G | {g[1]}; g = g[2]
    if g in G: return True
    key = (G, g)
    if key in won: return True
    if key in lost or key in hist: return False
    for h in G:
        args, t = [], h
        while isinstance(t, tuple): args.append(t[1]); t = t[2]
        if t == g and args and all(pp(G, a, hist | {key}) for a in args):
            won[key] = True; return True
    if not hist: lost.add(key)
    return False
PP = lambda f: pp(frozenset(), f)

# ---- J01: distribution from I2, I3, I4 alone, by condensed detachment with unification
def walk(t, s):
    while isinstance(t, str) and t in s: t = s[t]
    return t
def full(t, s):
    t = walk(t, s); return t if isinstance(t, str) else (t[0],) + tuple(full(x, s) for x in t[1:])
def occ(v, t, s):
    t = walk(t, s); return t == v if isinstance(t, str) else any(occ(v, x, s) for x in t[1:])
def unify(a, b, s):
    a, b = walk(a, s), walk(b, s)
    if a == b: return True
    if isinstance(a, str):
        if occ(a, b, s): return False
        s[a] = b; return True
    if isinstance(b, str): return unify(b, a, s)
    return a[0] == b[0] and all(unify(x, y, s) for x, y in zip(a[1:], b[1:]))
ctr = itertools.count()
def fresh(f):
    k = next(ctr)
    def r(t): return "%s_%d" % (t, k) if isinstance(t, str) else (t[0],) + tuple(map(r, t[1:]))
    return r(f)
def cd(major, minor):
    major, minor = fresh(major), fresh(minor); s = {}; out = "o%d" % next(ctr)
    assert unify(major, I_(minor, out), s); return full(out, s)
W = I_(I_("A", I_("A", "B")), I_("A", "B"))
C = I_(I_("A", I_("B", "C")), I_("B", I_("A", "C")))
B = I_(I_("B", "C"), I_(I_("A", "B"), I_("A", "C")))
S = I_(I_("A", I_("B", "C")), I_(I_("A", "B"), I_("A", "C")))
got = cd(cd(B, cd(cd(B, cd(B, W)), C)), cd(B, B))     # S = B (B (B W) C) (B B)
def same(a, b):
    s, t = {}, {}
    def go(x, y):
        if isinstance(x, str) or isinstance(y, str):
            return isinstance(x, str) and isinstance(y, str) and s.setdefault(x, y) == y and t.setdefault(y, x) == x
        return go(x[1], y[1]) and go(x[2], y[2])
    return go(a, b)
J(same(got, S), "distribution formula is the principal type of B(B(BW)C)(BB): from I2, I3, I4 only")

# ---- the statement: every pure formula is provable in -> fragment or has a Kripke countermodel
@lru_cache(maxsize=None)
def trees(k, at):
    if k == 0: return list(at)
    return [I_(l, r) for i in range(k) for l in trees(i, at) for r in trees(k - 1 - i, at)]
# finite rooted posets on 4 points (i<=j only if i<j as numbers); forcing = up-sets
def models():
    pairs = [(i, j) for i in range(1, 4) for j in range(i + 1, 4)]
    seen = []
    for m in range(8):
        le = {(i, i) for i in range(4)} | {(0, j) for j in range(4)} | {p for b, p in enumerate(pairs) if m >> b & 1}
        if any((a, b) in le and (b, c) in le and (a, c) not in le for a in range(4) for b in range(4) for c in range(4)): continue
        up = [frozenset(j for j in range(4) if (i, j) in le) for i in range(4)]
        sets = [frozenset(c) for r in range(5) for c in itertools.combinations(range(4), r) if all(up[i] <= set(c) for i in c)]
        seen.append((up, sets))
    return seen
M = models()
def refute_set(forms, at):
    """subset of the pure forms (closed under subformulas, smaller first) refuted in some model"""
    out = set()
    for up, sets in M:
        idx = {s: k for k, s in enumerate(sets)}
        imp = [[idx[frozenset(w for w in range(4) if all(v not in a or v in b for v in up[w]))] for b in sets] for a in sets]
        top = idx[frozenset(range(4))]
        for val in itertools.product(range(len(sets)), repeat=len(at)):
            v = dict(zip(at, val))
            for f in forms:
                if f not in v: v[f] = imp[v[f[1]]][v[f[2]]]
                if v[f] != top: out.add(f)
    return out
for at, K in ((("A", "B"), 5), (("A", "B", "C"), 4)):
    forms = [f for k in range(K + 1) for f in trees(k, at)]
    ref = refute_set(forms, at)
    bad = sum(P0(f) == (f in ref) or PP(f) != P0(f) for f in forms)
    J(bad == 0, "%d pure formulas, %d variables, up to %d arrows: %d provable, the other %d refuted in a model of I-IV (mismatches %d)"
      % (len(forms), len(at), K, len(forms) - len(ref), len(ref), bad))

# ---- the lemma of step 5: X derivable from I-IV (+V1, V2) => every member of T(X) derivable from I
def T(f, P):
    if isinstance(f, str): return (f,)
    a = T(f[1], P)
    if f[0] == "~": return (chain(a, "f0"),)
    b = T(f[2], P)
    if f[0] == ">": return tuple(chain(a, y) for y in b)
    if f[0] == "&": return a + b
    if f[0] == "=": return tuple(chain(a, y) for y in b) + tuple(chain(b, x) for x in a)
    return tuple(I_(chain(a, p), I_(chain(b, p), p)) for p in P)
def rnd_f(r, d, ops, at):
    if d == 0 or r.random() < .3: return r.choice(at)
    o = r.choice(ops)
    if o == "~": return ("~", rnd_f(r, d - 1, ops, at))
    return (o, rnd_f(r, d - 1, ops, at), rnd_f(r, d - 1, ops, at))
# axioms, instantiated with random compound parts (bars allowed: ~ has no rule of its own here except V1, V2)
def axioms(x, y, z):
    xy, yx, N = I_(x, y), I_(y, x), lambda u: ("~", u)
    return {"I1": I_(x, yx), "I2": I_(I_(x, xy), xy), "I3": I_(I_(x, I_(y, z)), I_(y, I_(x, z))), "I4": I_(I_(y, z), I_(xy, I_(x, z))),
            "II1": I_(("&", x, y), x), "II2": I_(("&", x, y), y), "II3": I_(xy, I_(I_(x, z), I_(x, ("&", y, z)))),
            "III1": I_(x, ("|", x, y)), "III2": I_(y, ("|", x, y)), "III3": I_(yx, I_(I_(z, x), I_(("|", y, z), x))),
            "IV1": I_(("=", x, y), xy), "IV2": I_(("=", x, y), yx), "IV3": I_(xy, I_(yx, ("=", x, y))),
            "V1": I_(xy, I_(N(y), N(x))), "V2": I_(I_(x, N(x)), N(x)), "V2b": I_(x, N(N(x)))}
r = random.Random(7); cnt = 0; bad = []; P = ("A", "B", "f0")
for t in range(250):
    x, y, z = (rnd_f(r, 1 if t < 200 else 2, ">&|=~", "AB") for _ in range(3))
    for name, f in axioms(x, y, z).items():
        if t >= 200 and name in ("III3", "I4", "II3", "I3"): continue
        for m in T(f, P):
            cnt += 1
            if not PP(m): bad.append((name, f))
J(not bad, "%d members of T(axiom of I-IV, V1, V2) with random compound parts, bars included: all provable in -> alone (%d not)" % (cnt, len(bad)))
def nb(f):          # read a bar as -> f0 so that the calculus of I-IV can judge it
    if isinstance(f, str): return f
    return I_(nb(f[1]), "f0") if f[0] == "~" else (f[0], nb(f[1]), nb(f[2]))
r = random.Random(11); yes = fail = tried = 0
while tried < 6000:
    f = rnd_f(r, 3, ">>&|=~", "AB"); tried += 1
    ms = T(f, P)
    if len(ms) > 12: continue
    if P0(nb(f)):
        yes += 1; fail += not all(PP(m) for m in ms)
J(yes > 300 and not fail, "%d random theorems of I-IV (bar as -> f0): all members of T provable in -> alone (%d failures)" % (yes, fail))
d = I_(I_(("~", "A"), "A"), I_(I_(("~", "A"), "A"), "A"))
d = axioms(("~", "A"), ("~", "A"), ("~", "A"))["III3"]
J(not all(PP(m) for m in T(d, ("A",))) and all(PP(m) for m in T(d, ("A", "f0"))), "control: III3 for a barred formula needs f0 in P")
J(not P0(I_(I_(I_("A", "B"), "A"), "A")) and not all(PP(m) for m in T(I_(("~", ("~", "A")), "A"), ("A", "f0"))),
  "control: Peirce's formula and the translation of V3 are not derivable from I")
print("%d of %d pass, %.0f s" % (n[1], n[0], time.time() - t0)); sys.exit(n[1] != n[0])
