"""Referee's own checks; independent of proof/checks.  Numbers begin with 1."""
import itertools, random, sys
bad = 0
def J(n, ok, msg):
    global bad; bad += not ok
    print(f"J{n:02d} {'PASS' if ok else 'FAIL'} {msg}", flush=True)

def alike(s, t, T):
    s, t = (1,) + s, (1,) + t
    for i in range(len(s)):
        for j in range(i):
            d, e = s[i] - s[j], t[i] - t[j]
            if d != e and not (abs(d) > T and abs(e) > T):
                return False
    return True

# J01 lemma step: for alike tuples and any c SOME d exists (searched, the proof's choice not used)
ok, n = True, 0
rng = random.Random(3)
for T, k, N in ((2, 1, 12), (2, 2, 10), (4, 1, 16), (4, 2, 13), (8, 2, 22)):
    ts = list(itertools.product(range(1, N + 1), repeat=k))
    pairs = [(a, b) for a in ts for b in ts if alike(a, b, T)]
    for a, b in rng.sample(pairs, min(len(pairs), 700)):
        for c in range(1, N + T + 2):
            n += 1
            ok &= any(alike(a + (c,), b + (d,), T // 2) for d in range(1, N + 2 * T + 3))
J(1, ok, f"an answering number exists in {n} sampled moves (thresholds 2, 4, 8)")

# J02 the statement of B on random formulas of depth <= 2 in Seq and =: constant on pairs with x, y, |x-y| > 4
M = 22          # x, y up to M; bound variables range to M+10
def gen(vars_, q, size):
    r = rng.random()
    if q and (r < 0.35 or size == 0):
        v = len(vars_)
        return (rng.choice("EA"), gen(vars_ + [v], q - 1, size))
    if size == 0 or r > 0.75:
        return (rng.choice(["eq", "seq"]), rng.choice(vars_), rng.choice(vars_))
    if r < 0.5:
        return ("not", gen(vars_, q, size - 1))
    return (rng.choice(["and", "or", "imp"]), gen(vars_, q, size - 1), gen(vars_, q, size - 1))
def ev(f, env):
    o = f[0]
    if o == "eq": return env[f[1]] == env[f[2]]
    if o == "seq": return env[f[2]] == env[f[1]] + 1
    if o == "not": return not ev(f[1], env)
    if o == "and": return ev(f[1], env) and ev(f[2], env)
    if o == "or": return ev(f[1], env) or ev(f[2], env)
    if o == "imp": return not ev(f[1], env) or ev(f[2], env)
    g = (ev(f[1], env + [z]) for z in range(1, M + 11))
    return any(g) if o == "E" else all(g)
far = [(x, y) for x in range(6, M + 1) for y in range(6, M + 1) if abs(x - y) > 4]
ok = True
for _ in range(120):
    f = gen([0, 1], 2, 3)
    ok &= len({ev(f, [x, y]) for x, y in far}) == 1
J(2, ok, f"120 random formulas of depth <= 2 take one value on all {len(far)} far pairs, above and below every ratio there")

# J03 sum lemma, J04 product: closure of functions on a grid
G = range(1, 7)
W = 40
def tab(fn): return tuple(fn(a, b) for a in range(1, W) for b in range(1, W))
def at(t, a, b): return t[(a - 1) * (W - 1) + (b - 1)]
pts = [(a, b) for a in G for b in G]
def val(t): return tuple(at(t, a, b) for a, b in pts)
base = [tab(lambda a, b: a), tab(lambda a, b: b), tab(lambda a, b: 1)]
def close(fs):
    out = {val(t): t for t in fs}
    def add(fn):
        try:
            t = tab(fn)
        except IndexError:
            return
        out.setdefault(val(t), t)
    cl = lambda v: min(v, W - 1)          # arguments stay far above the grid of comparison
    for f in fs:
        add(lambda a, b: at(f, a, b) + 1)
    for f, u, v in itertools.product(fs, repeat=3):
        add(lambda a, b: at(f, cl(at(u, a, b)), cl(at(v, a, b))))
    for g, h in itertools.product(fs, repeat=2):
        add(lambda a, b: at(g, a, 1) if b == 1 else at(h, a, b - 1))
    return list(out.values())
F1 = close(base)
F2 = close(F1[:14])
plus = tuple(a + b for a, b in pts); times = tuple(a * b for a, b in pts)
allf = F1 + F2
J(3, all(val(t) not in (plus, times) for t in allf), f"{len(allf)} functions built without own values (two rounds): none is a+b or a.b")
ok, n = True, 0
for g in F1:
    for x, c in itertools.product("abo1", range(0, 4)):
        n += 1
        same = True
        for a in G:
            v = at(g, a, 1)
            for b in G:
                same &= v == a * b
                v = {"a": a, "b": b, "o": v, "1": 1}[x] + c
        ok &= not same
J(4, ok, f"{n} recursions with own value and successor only (h = x+c): none is a.b")

# J05 the formula for a recursion: every (u,v) that satisfies the clauses gives the right last value
def rem(u, m, c): return 1 <= c < m and (u == c or any(u == k * m + c for k in range(1, u // m + 1)))
ok, n = True, 0
for g, h in ((lambda a: a, lambda a, i, d: d + a), (lambda a: 1, lambda a, i, d: d + i), (lambda a: a, lambda a, i, d: d * 2)):
    for a, b in itertools.product((1, 2, 3), (1, 2, 3)):
        f = g(a)
        for i in range(1, b): f = h(a, i, f)
        for v in range(1, 31):
            for u in range(1, 3000):
                r = [u % (1 + i * v) for i in range(1, b + 1)]
                if r[0] == g(a) and all(r[i] == h(a, i, r[i - 1]) for i in range(1, b)):
                    n += 1; ok &= r[-1] == f
ok &= all(rem(u, m, c) == (c >= 1 and u % m == c) for u in range(1, 80) for m in range(2, 12) for c in range(1, 14))
J(5, ok and n > 0, f"all {n} pairs (u,v) in range satisfying the clauses give f(a,b); remainder formula with k >= 1 agrees")

# J06 C4, C2
ok = all(((a * c + 1) * (b * c + 1) == c * c * (a * b + 1) + 1) == (a + b == c)
         for a in range(1, 61) for b in range(1, 61) for c in range(1, 130))
plus_def = lambda a, b: next(c for c in range(1, 200) if (a * c + 1) * (b * c + 1) == c * c * (a * b + 1) + 1)
less = lambda p, q: p < q and plus_def(p, q - p) == q
ok &= all(less(x * x, y * y + y * y) == (x * x < 2 * y * y) for x in range(1, 10) for y in range(1, 10))
J(6, ok, "the product identity gives exactly a+b=c (to 60, 60, 129), and with it x.x<y.y+y.y")
sys.exit(bad > 0)
