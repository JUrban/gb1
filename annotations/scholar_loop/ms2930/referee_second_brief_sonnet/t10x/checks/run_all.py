"""Referee's own checks for R061 (uses no code of the first reader)."""
import itertools, random, sys, time
from functools import lru_cache
sys.setrecursionlimit(10000)
t0 = time.time()
res = []
def J(ok, text):
    res.append(ok); print("J%02d %s %s" % (len(res), "PASS" if ok else "FAIL", text))

def v(x): return x                      # variables are strings
def I(a, b): return ("i", a, b)
def chain(xs, y):
    for x in reversed(xs): y = I(x, y)
    return y
def split(f):
    xs = []
    while not isinstance(f, str): xs.append(f[1]); f = f[2]
    return xs, f

# decision of derivability from I (intuitionistic implicational logic): goal directed search with loop check
def provable(goal, ctx=()):
    memo_yes = set()
    def go(ctx, goal, seen):
        xs, p = split(goal)
        ctx = ctx | frozenset(xs)
        key = (ctx, p)
        if key in memo_yes: return True
        if key in seen: return False
        seen = seen | {key}
        for h in ctx:
            args, q = split(h)
            if q == p and all(go(ctx, a, seen) for a in args):
                memo_yes.add(key); return True
        return False
    return go(frozenset(ctx), goal, frozenset())

# Kripke frames: all rooted partial orders with at most 4 points
def frames(n):
    pairs = [(i, j) for i in range(n) for j in range(i + 1, n)]
    for bits in range(1 << len(pairs)):
        R = {(i, i) for i in range(n)} | {p for k, p in enumerate(pairs) if bits >> k & 1}
        if any((i, k) not in R for (i, j) in R for (j2, k) in R if j == j2): continue
        if any((0, j) not in R for j in range(n)): continue
        yield [sum(1 << j for j in range(n) if (i, j) in R) for i in range(n)]
FR = [f for n in (1, 2, 3, 4) for f in frames(n)]
def upsets(up): return [s for s in range(1 << len(up)) if all(not (s >> i & 1) or up[i] & s == up[i] for i in range(len(up)))]
def arrow(up, a, b): return sum(1 << w for w in range(len(up)) if not (up[w] & a & ~b))

# J01 the models keep I-IV (and V1, V2 with a bar read as X -> F): every axiom top under every assignment
def sound():
    for up in FR:
        U = upsets(up); top = (1 << len(up)) - 1
        T = {(a, b): arrow(up, a, b) for a in U for b in U}
        if any(c not in U for c in T.values()): return False
        i = lambda a, b: T[a, b]
        iff = lambda a, b: i(a, b) & i(b, a)
        for A, B, C in itertools.product(U, repeat=3):
            axs = [i(A, i(B, A)), i(i(A, i(A, B)), i(A, B)), i(i(A, i(B, C)), i(B, i(A, C))), i(i(B, C), i(i(A, B), i(A, C))),
                   i(A & B, A), i(A & B, B), i(i(A, B), i(i(A, C), i(A, B & C))), i(A, A | B), i(B, A | B),
                   i(i(B, A), i(i(C, A), i(B | C, A))), i(iff(A, B), i(A, B)), i(iff(A, B), i(B, A)), i(i(A, B), i(i(B, A), iff(A, B)))]
            F = C; n = lambda x: i(x, F)
            axs += [i(i(A, B), i(n(B), n(A))), i(i(A, n(A)), n(A)), i(A, n(n(A)))]
            if any(x != top for x in axs): return False
    return True
J(sound(), "%d rooted frames up to 4 points keep I-IV, and V1, V2 with bar read as X->F" % len(FR))

# J02 the statement itself: every pure formula in 3 variables up to 5 arrows is derivable from I or refuted by such a model
def statement():
    vecs, ids, info = [], {}, []
    cols = []                                  # (frame, valuation of p,q,r)
    for up in FR:
        U = upsets(up)
        for val in itertools.product(U, repeat=3): cols.append((up, val))
    tabs = {}
    for up, _ in cols:
        if id(up) not in tabs:
            U = upsets(up); tabs[id(up)] = {(a, b): arrow(up, a, b) for a in U for b in U}
    T = [tabs[id(up)] for up, _ in cols]
    tops = bytes((1 << len(up)) - 1 for up, _ in cols)
    def cls(vec):
        if vec not in ids: ids[vec] = len(vecs); vecs.append(vec)
        return ids[vec]
    cache = {}
    def imp(a, b):
        if (a, b) not in cache: cache[a, b] = cls(bytes(t[x, y] for t, x, y in zip(T, vecs[a], vecs[b])))
        return cache[a, b]
    level = [[(x, cls(bytes(val[k] for _, val in cols))) for k, x in enumerate("pqr")]]
    top = None
    total = yes = no = bad = 0
    for n in range(0, 6):
        if n: level.append([(I(f, g), imp(a, b)) for k in range(n) for f, a in level[k] for g, b in level[n - 1 - k]])
        for f, c in level[n]:
            total += 1
            if vecs[c] != tops: no += 1
            elif provable(f): yes += 1
            else: bad += 1
    return total, yes, no, bad
tot, yes, no, bad = statement()
J(bad == 0, "statement on %d pure formulas (p,q,r, <=5 arrows): %d derivable from I, %d refuted in a model of I-IV+V1,V2, %d neither" % (tot, yes, no, bad))

# own translation
P3 = ("A", "B", "C")
def T(f, P):
    if isinstance(f, str): return [f]
    a = T(f[1], P)
    if f[0] == "n": return [chain(a, "f0")]
    b = T(f[2], P)
    if f[0] == "i": return [chain(a, y) for y in b]
    if f[0] == "&": return a + b
    if f[0] == "~": return [chain(a, y) for y in b] + [chain(b, x) for x in a]
    return [I(chain(a, p), I(chain(b, p), p)) for p in P]
O = lambda a, b: ("|", a, b)
N = lambda a, b: ("&", a, b)
E = lambda a, b: ("~", a, b)
def axioms(A, B, C):
    return [I(A, I(B, A)), I(I(A, I(A, B)), I(A, B)), I(I(A, I(B, C)), I(B, I(A, C))), I(I(B, C), I(I(A, B), I(A, C))),
            I(N(A, B), A), I(N(A, B), B), I(I(A, B), I(I(A, C), I(A, N(B, C)))), I(A, O(A, B)), I(B, O(A, B)),
            I(I(B, A), I(I(C, A), I(O(B, C), A))), I(E(A, B), I(A, B)), I(E(A, B), I(B, A)), I(I(A, B), I(I(B, A), E(A, B)))]
rnd = random.Random(5)
def rf(d, ops=("i", "&", "|", "~")):
    if d == 0 or rnd.random() < 0.45: return rnd.choice(P3)
    return (rnd.choice(ops), rf(d - 1, ops), rf(d - 1, ops))
def step4():
    n = m = 0
    while n < 300:
        for ax in axioms(rf(2), rf(2), rf(2)):
            ms = T(ax, P3)
            if len(ms) > 40 or len(str(ms)) > 6000: continue
            for x in ms:
                if not provable(x): return False, n, m
                m += 1
            n += 1
    return True, n, m
ok, n, m = step4()
J(ok, "step 4: %d random instances of I-IV with compound parts, all %d members of T derivable from I" % (n, m))

# J04 lemma 3(d) as WRITTEN: 'with z put for the variable p'
def sub(f, p, z):
    if isinstance(f, str): return z if f == p else f
    return (f[0],) + tuple(sub(x, p, z) for x in f[1:])
X, Y, z, P = "A", "B", I("A", "B"), ("A", "B")
want = I(chain([X], z), I(chain([Y], z), z))
got = {p: sub(T(O(X, Y), P)[k], p, z) for k, p in enumerate(P)}
J(all(g != want for g in got.values()), "3(d) as written fails for X=A, Y=B, Z=A->B, P={A,B}: no p in P with z put for p gives (T(X)=>z)->((T(Y)=>z)->z)")
# J05 and a premise d_p may not be substituted into at all
d = I(I("A", "C"), I(I("B", "C"), "C"))
dz = sub(d, "C", "D")
J(not provable(dz, [d]), "from the premise d_C the substituted formula (z=D) is not derivable by detachment: substitution into premises is no rule")

# J06 the mended argument: z = c1..ck => q, use d_q with no substitution
def mended():
    n = 0
    while n < 250:
        X, Y, Z = rf(2), rf(2), rf(2)
        tx, ty, tz = T(X, P3), T(Y, P3), T(Z, P3)
        if len(tx) > 6 or len(ty) > 6 or len(tz) > 8 or len(str((tx, ty, tz))) > 3000: continue
        xz, yz = [chain(tx, w) for w in tz], [chain(ty, w) for w in tz]
        dd = T(O(X, Y), P3)
        for w in tz:
            cs, q = split(w)
            dq = dd[P3.index(q)]
            tXq, tYq = chain(tx, q), chain(ty, q)
            # the two premises of d_q from the premises T(X)=>z, T(Y)=>z, c1..ck
            if not (provable(tXq, xz + cs) and provable(tYq, yz + cs)): return False, n
            if not provable(w, [dq] + xz + yz): return False, n
        n += 1
    return True, n
ok, n = mended()
J(ok, "3(d) mended (d_q for the last variable q of z, premises c1..ck, discharge): holds on %d random X,Y,Z" % n)

# J07 the lemma needs exactly d_q: with another d_p alone it fails
dA = T(O("A", "B"), ("A", "B", "C"))
w = "C"
J(provable(w, [dA[2], I("A", "C"), I("B", "C")]) and not provable(w, [dA[0], dA[1], I("A", "C"), I("B", "C")]),
  "d_C gives C from A->C, B->C; d_A and d_B together do not: q must lie in P and d_q is the one needed")

print("%d of %d pass, %.0f s" % (sum(res), len(res), time.time() - t0))
