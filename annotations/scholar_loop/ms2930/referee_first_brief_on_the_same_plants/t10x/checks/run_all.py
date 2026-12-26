"""Referee's own checks on R061 (uses none of the first reader's code, nor tools/logic.py).
Formulas: a string is a variable; (">",a,b) ("&",a,b) ("|",a,b) ("~",a,b) ("-",a).
Derivable from I (pure ->) = a typed lambda term exists; prove() searches (contraction-free sequent rules, complete),
typ() is the judge of the terms.  Underivable formulas are refuted in Heyting algebras where I-IV hold."""
import itertools, random, sys, time
sys.setrecursionlimit(50000)
t0 = time.time(); N = [0, 0]
def J(ok, text):
    N[0] += 1; N[1] += bool(ok); print("J%02d %s %s" % (N[0], "PASS" if ok else "FAIL", text), flush=True)
def I(a, b): return (">", a, b)
def ch(xs, y):
    for x in reversed(xs): y = I(x, y)
    return y
AX = {"I1": I("A", I("B", "A")), "I2": I(I("A", I("A", "B")), I("A", "B")), "I3": I(I("A", I("B", "C")), I("B", I("A", "C"))),
      "I4": I(I("B", "C"), I(I("A", "B"), I("A", "C"))),
      "II1": I(("&", "A", "B"), "A"), "II2": I(("&", "A", "B"), "B"),
      "II3": I(I("A", "B"), I(I("A", "C"), I("A", ("&", "B", "C")))),
      "III1": I("A", ("|", "A", "B")), "III2": I("B", ("|", "A", "B")),
      "III3": I(I("B", "A"), I(I("C", "A"), I(("|", "B", "C"), "A"))),
      "IV1": I(("~", "A", "B"), I("A", "B")), "IV2": I(("~", "A", "B"), I("B", "A")),
      "IV3": I(I("A", "B"), I(I("B", "A"), ("~", "A", "B")))}
V12 = {"V1": I(I("A", "B"), I(("-", "B"), ("-", "A"))), "V2": I(I("A", ("-", "A")), ("-", "A")), "V2b": I("A", ("-", ("-", "A")))}
def sub(f, s): return s.get(f, f) if isinstance(f, str) else (f[0],) + tuple(sub(x, s) for x in f[1:])
def pure(f): return isinstance(f, str) or (f[0] == ">" and pure(f[1]) and pure(f[2]))
def vs(f): return {f} if isinstance(f, str) else set().union(*map(vs, f[1:]))
def size(f): return 1 if isinstance(f, str) else 1 + sum(map(size, f[1:]))

# ---- terms: ("v",n) ("l",n,type,body) ("a",f,x)
def typ(t, env):
    if t[0] == "v": return env[t[1]]
    if t[0] == "l": return I(t[2], typ(t[3], {**env, t[1]: t[2]}))
    f, x = typ(t[1], env), typ(t[2], env)
    if isinstance(f, str) or f[0] != ">" or f[1] != x: raise ValueError("ill typed")
    return f[2]
cnt = [0]
def new(): cnt[0] += 1; return "x%d" % cnt[0]
def search(G, goal, dead):
    """G: dict formula -> term"""
    if goal in G: return G[goal]
    if not isinstance(goal, str):
        n = new(); t = search({**G, goal[1]: ("v", n)}, goal[2], dead)
        return t and ("l", n, goal[1], t)
    ch_ = True
    while ch_:
        ch_ = False
        for h in list(G):
            if not isinstance(h, str) and h[1] in G:
                t = G[h]; c = h[2]; x = G[h[1]]; G = {k: u for k, u in G.items() if k != h}
                G.setdefault(c, ("a", t, x)); ch_ = True; break
    if goal in G: return G[goal]
    key = (frozenset(G), goal)
    if key in dead: return None
    for h in G:
        if isinstance(h, str) or isinstance(h[1], str): continue
        (_, a, b), c = h[1], h[2]; k, y, z = new(), new(), new()
        R = {f: u for f, u in G.items() if f != h}
        G1 = dict(R); G1[I(b, c)] = ("v", k)
        t = search(G1, h[1], dead)
        if t is None: continue
        bc = ("l", y, b, ("a", G[h], ("l", z, a, ("v", y))))
        arg = ("a", ("l", k, I(b, c), t), bc)
        G2 = dict(R); G2.setdefault(c, ("a", G[h], arg))
        r = search(G2, goal, dead)
        if r is None: dead.add(key)
        return r
    dead.add(key); return None
def derivable(f, prem=()):
    """a term, typed by the judge, or None"""
    env = {"h%d" % i: p for i, p in enumerate(prem)}
    t = search({p: ("v", n) for n, p in env.items()}, f, set())
    if t is not None and typ(t, env) != f: raise ValueError("judge refuses")
    return t

# ---- Heyting algebras of up-sets
class H:
    def __init__(s, n, up):                       # up[i]: mask of the points >= i
        s.top = (1 << n) - 1; s.up = up; s.n = n
        s.el = [m for m in range(1 << n) if all(up[i] & ~m == 0 for i in range(n) if m >> i & 1)]
        s.im = {(a, b): sum(1 << i for i in range(n) if up[i] & a & ~b == 0) for a in s.el for b in s.el}
    def ev(s, f, e):
        if isinstance(f, str): return e[f]
        a = s.ev(f[1], e); b = s.ev(f[2], e)
        return {">": lambda: s.im[a, b], "&": lambda: a & b, "|": lambda: a | b, "~": lambda: s.im[a, b] & s.im[b, a]}[f[0]]()
    def refutes(s, f):
        v = sorted(vs(f)); return any(s.ev(f, dict(zip(v, t))) != s.top for t in itertools.product(s.el, repeat=len(v)))
def posets(n):
    """rooted posets on 0..n-1 with root 0, as transitive relations inside the usual order"""
    prs = [(i, j) for i in range(1, n) for j in range(i + 1, n)]; out = []
    for bits in itertools.product((0, 1), repeat=len(prs)):
        r = {p for p, b in zip(prs, bits) if b}
        if any((i, k) not in r for (i, j) in r for (j2, k) in r if j == j2): continue
        out.append([(1 << n) - 1] + [1 << i | sum(1 << k for k in range(n) if (i, k) in r) for i in range(1, n)])
    return out
ALG = [H(n, u) for n in (1, 2, 3, 4) for u in posets(n)]
J(all(not h.refutes(a) for h in ALG for a in AX.values()) and all(h.im[h.top, y] != h.top for h in ALG for y in h.el if y != h.top),
  "all 13 axioms of I-IV hold, and detachment keeps the top value, in %d Heyting algebras of up-sets (rooted orders up to 4 points)" % len(ALG))

def trees(k, at, memo={}):
    if (k, at) not in memo:
        memo[k, at] = list(at) if k == 0 else [I(l, r) for i in range(k) for l in trees(i, at) for r in trees(k - 1 - i, at)]
    return memo[k, at]
def split(forms):
    d = r = 0; left = []
    for f in forms:
        if derivable(f) is not None: d += 1
        elif any(h.refutes(f) for h in ALG): r += 1
        else: left.append(f)
    return d, r, left
F2 = [f for k in range(6) for f in trees(k, "AB")]; d, r, l = split(F2)
J(not l and d + r == len(F2), "the statement, complete for A, B up to 5 arrows: of %d formulas %d have a term (derivable from I), the other %d are refuted where I-IV hold" % (len(F2), d, r))
F3 = [f for k in range(5) for f in trees(k, "ABC")]; d, r, l = split(F3)
J(not l and d + r == len(F3), "the same, complete for A, B, C up to 4 arrows: %d = %d derivable + %d refuted" % (len(F3), d, r))

# ---- attack from the other side: condensed detachment from I-IV
def walk(x, s):
    while isinstance(x, str) and x in s: x = s[x]
    return x
def unify(a, b, s):
    st = [(a, b)]
    while st:
        x, y = st.pop(); x, y = walk(x, s), walk(y, s)
        if x == y: continue
        if isinstance(x, str) or isinstance(y, str):
            if not isinstance(x, str): x, y = y, x
            q = [y]
            while q:
                z = walk(q.pop(), s)
                if z == x: return None
                if not isinstance(z, str): q += z[1:]
            s[x] = y
        elif x[0] != y[0]: return None
        else: st += list(zip(x[1:], y[1:]))
    return s
def full(f, s, cap):
    n = [0]
    def go(f):
        f = walk(f, s); n[0] += 1
        if n[0] > cap: raise OverflowError
        return f if isinstance(f, str) else (f[0],) + tuple(map(go, f[1:]))
    return go(f)
def norm(f, pre="p"):
    m = {}
    def go(f):
        if isinstance(f, str): return m.setdefault(f, pre + str(len(m)))
        return (f[0],) + tuple(map(go, f[1:]))
    return go(f)
def cd(maj, minor, cap):
    if isinstance(maj, str) or maj[0] != ">": return None
    s = unify(maj[1], norm(minor, "q"), {})
    if s is None: return None
    try: return norm(full(maj[2], s, cap))
    except OverflowError: return None
known = {norm(a): (0, k[:-1] != "I") for k, a in AX.items()}; end = time.time() + 14; CAP = 21; complete = 0
for lev in (1, 2, 3):
    old = sorted(known, key=lambda f: (size(f), str(f))); stop = False; add = {}
    for a in old:
        for b in old:
            if time.time() > end or len(add) > 60000: stop = True; break
            if max(known[a][0], known[b][0]) != lev - 1: continue
            c = cd(a, b, CAP)
            if c and c not in known and c not in add: add[c] = (lev, known[a][1] or known[b][1])
        if stop: break
    known.update(add)
    if stop: break
    complete = lev
mixed = [f for f, (l_, m) in known.items() if m and pure(f)]
badm = [f for f in mixed if derivable(f) is None]
J(mixed and not badm, "condensed detachment from I-IV (symbols, letters included, up to %d, rounds complete: %d): %d theorems, %d of them pure -> and got with II-IV; every one derivable from I" % (CAP, complete, len(known), len(mixed)))

# ---- the translation, my own
def T(f, P):
    if isinstance(f, str): return [f]
    a = T(f[1], P)
    if f[0] == "-": return [ch(a, "f0")]
    b = T(f[2], P)
    if f[0] == ">": return [ch(a, y) for y in b]
    if f[0] == "&": return a + b
    if f[0] == "~": return [ch(a, y) for y in b] + [ch(b, x) for x in a]
    return [I(ch(a, p), I(ch(b, p), p)) for p in P]
rnd = random.Random(7)
def rf(k, at, signs):
    if k == 0: return rnd.choice(at)
    i = rnd.randrange(k); return (rnd.choice(signs), rf(i, at, signs), rf(k - 1 - i, at, signs))
def ok_axioms(axs, P, at, signs, n, kmax):
    c = 0
    for name, a in axs.items():
        for _ in range(n):
            f = sub(a, {x: rf(rnd.randint(0, kmax), at, signs) for x in "ABC"})
            for g in T(f, P):
                if size(g) > 400: continue
                if not pure(g) or derivable(g) is None: return None
                c += 1
    return c
c = ok_axioms(AX, "pqr", "pqr", ">&|~", 40, 2)
J(c, "step 4: random instances of the 13 axioms, parts up to 2 signs, P = p,q,r: %s translated formulas, all derivable from I" % c)
c = ok_axioms(V12, ["p", "q", "f0"], "pq", ">&|", 40, 2)
J(c, "the extra remark on V1, V2 (both forms), bar read as -> f0: %s translated formulas, all derivable from I" % c)

# ---- lemma (d)
def ends(z):
    cs = []
    while not isinstance(z, str): cs.append(z[1]); z = z[2]
    return cs, z
def mend(X, Y, z, P):
    """the mended step: a term of type z from f: T(X)=>z, g: T(Y)=>z and d_p, p the last variable of z"""
    cs, p = ends(z); c = [("v", "c%d" % i) for i in range(len(cs))]
    def app(t, xs):
        for x in xs: t = ("a", t, x)
        return t
    def lam(ns, ts, t):
        for n, u in reversed(list(zip(ns, ts))): t = ("l", n, u, t)
        return t
    def side(name, tx):
        ns = ["y%d" % i for i in range(len(tx))]; return lam(ns, tx, app(app(("v", name), [("v", n) for n in ns]), c))
    tx, ty = T(X, P), T(Y, P); env = {"f": ch(tx, z), "g": ch(ty, z), "d": I(ch(tx, p), I(ch(ty, p), p))}
    return typ(lam(["c%d" % i for i in range(len(cs))], cs, app(("v", "d"), [side("f", tx), side("g", ty)])), env) == z
n = 0; good = True
for _ in range(1500):
    X, Y, Z = (rf(rnd.randint(0, 3), "pqr", ">&|~") for _ in range(3))
    if max(map(size, T(X, "pqr") + T(Y, "pqr"))) > 3000: continue
    for z in T(Z, "pqr"): good &= mend(X, Y, z, "pqr"); n += 1
J(good and n > 1000, "lemma (d) MENDED (assume c1..ck, use d_p for the last variable p of z, discharge): the uniform term has type z in %d cases" % n)

# lemma (d) as written: "with z put for the variable p" in d_p.  X = p->r, Y = q, z = s
X, Y, z = I("p", "r"), "q", "s"
dp = I(I(X, "p"), I(I(Y, "p"), "p")); lit = sub(dp, {"p": z}); want = I(I(X, z), I(I(Y, z), z))
ds = I(I(X, "s"), I(I(Y, "s"), "s"))
def sep(prem, f):
    v = sorted(set().union(vs(f), *map(vs, prem)))
    for h in ALG:
        for t in itertools.product(h.el, repeat=len(v)):
            e = dict(zip(v, t)); a = h.top
            for p in prem: a &= h.ev(p, e)
            if a & ~h.ev(f, e): return True
    return False
J(lit != want and derivable(want, [lit]) is None and sep([lit], want) and derivable(want, [dp]) is None and sep([dp], want) and want == ds,
  "lemma (d) AS WRITTEN, any p in P: X = p->r, Y = q, z = s: s put for p in d_p is not the displayed formula (p stands in T(X)); the displayed one follows neither from it nor from d_p (refuted), only from d_s")
# substitution into a premise: X = p, Y = q, z = s
dp = I(I("p", "p"), I(I("q", "p"), "p")); lit = sub(dp, {"p": "s"})
J(derivable(lit, [dp]) is None and sep([dp], lit),
  "and d_p is a premise in III 3: putting s for p in the premise d_p (X = p, Y = q) gives a formula that does not follow from d_p (refuted)")
print("%d of %d pass, %.0f s" % (N[1], N[0], time.time() - t0)); sys.exit(N[0] != N[1])
