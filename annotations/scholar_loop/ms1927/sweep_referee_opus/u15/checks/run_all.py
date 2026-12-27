"""Referee's own checks for item 15 (R147, R148). Exact arithmetic. J09 and J10 examine the first reader's program."""
import contextlib, io, os, random
from fractions import Fraction as F
from itertools import combinations, product

HERE = os.path.dirname(os.path.abspath(__file__))
FIRST = os.path.join(HERE, "..", "proof", "checks", "run_all.py")
n_ = 0


def out(ok, text):
    global n_
    n_ += 1
    print("J%02d %s %s" % (n_, "PASS" if ok else "FAIL", text))


# ---- R148. Without equality and with S, P only, truth depends on which of the four types (S,P) are inhabited:
# the 16 sets of types decide the formulas for every domain, infinite and empty ones included.
TYPES = list(product((False, True), repeat=2))
WORLDS = [list(c) for r in range(5) for c in combinations(TYPES, r)]


def A(w): return all(p for s, p in w if s)
def E(w): return all(not p for s, p in w if s)
def exSnotP(w): return any(s and not p for s, p in w)
def exSP(w): return any(s and p for s, p in w)


out(len(WORLDS) == 16 and all(A(w) == (not exSnotP(w)) for w in WORLDS),
    "all S are P <-> no S that is not P: all 16 sets of inhabited types (decides every domain)")
out(all(E(w) == (not exSP(w)) for w in WORLDS), "no S is P <-> no S that is P: the same 16 sets")
out(all((A(w) != (not exSnotP(w) and any(s for s, p in w))) == (not any(s for s, p in w)) and
        (((any(s for s, p in w) and A(w)) != (not exSnotP(w))) == (not any(s for s, p in w))) for w in WORLDS),
    "with import, failure exactly when nothing is S, both directions, all 16 sets")


# ---- R147
def pmul(a, b):
    r = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            r[i + j] += x * y
    return r


def psub(a, b):
    m = max(len(a), len(b))
    r = [(a[i] if i < len(a) else 0) - (b[i] if i < len(b) else 0) for i in range(m)]
    while r and r[-1] == 0:
        r.pop()
    return r


# over the denominator 4k(2k-1): 4k - 2k - (2k-1) and (1/2)(4k - 2(2k-1)), coefficient lists in k
left = psub(psub([0, 4], [0, 2]), [-1, 2])
right = [F(c, 2) for c in psub([0, 4], pmul([2], [-1, 2]))]
out(left == [1] and right == [1], "block identity as an identity of polynomials in k (all k)")


def place(n):
    if n % 2:
        return 3 * ((n + 1) // 2 - 1) + 1
    return 3 * ((n + 2) // 4 - 1) + 2 if n % 4 == 2 else 3 * (n // 4 - 1) + 3


def term(q):
    k, r = (q - 1) // 3 + 1, (q - 1) % 3
    return (2 * k - 1, 4 * k - 2, 4 * k)[r]


out(all(term(place(n)) == n and place(term(n)) == n for n in range(1, 20001)),
    "rearrangement: explicit inverse map, two-sided, up to 20000")

S, T, ok = F(0), F(0), True
low = up = None
for m in range(1, 201):
    S += F(1, 2 * m - 1) - F(1, 2 * m)
    for q in range(3 * m - 2, 3 * m + 1):
        n = term(q)
        T += F(1, n) if n % 2 else F(-1, n)
    ok &= 2 * T == S and S == sum(F(1, j) for j in range(m + 1, 2 * m + 1))
    low, up = S, S + F(1, 2 * m + 1)   # L lies between S_2m and S_2m+1
out(ok, "2 T_3m = S_2m, and S_2m = 1/(m+1)+...+1/(2m) (m <= 200)")
out(up / 2 < low, "enclosures of L and L/2 are disjoint, so the two sums differ")

random.seed(5)
ok = True
for _ in range(300):
    N = random.randint(1, 30)
    a = [F(random.randint(-9, 9), random.randint(1, 9)) for _ in range(N)]
    b = [F(random.randint(-9, 9), random.randint(1, 9)) for _ in range(N)]
    c = F(random.randint(-9, 9), 7)
    part = [sum(a[:i + 1]) for i in range(N)]
    ok &= all(sum(c * x + y for x, y in zip(a[:i], b[:i])) == c * sum(a[:i]) + sum(b[:i]) for i in range(N + 1))
    cuts = sorted(random.sample(range(1, N + 1), random.randint(1, N)))
    blocks = [sum(a[i:j]) for i, j in zip([0] + cuts, cuts)]
    ok &= [sum(blocks[:i + 1]) for i in range(len(blocks))] == [part[j - 1] for j in cuts]
    p = a[:]
    random.shuffle(p)
    ok &= sum(p) == part[-1]
out(ok, "finite sums: linearity, bracketed partial sums are a subsequence, reordering harmless (300 random)")

# ---- the first reader's derivation checker: spoil his derivations, test what it still accepts
ns = {"__name__": "first"}
with contextlib.redirect_stdout(io.StringIO()):
    exec(compile(open(FIRST, encoding="utf-8").read(), FIRST, "exec"), ns)


def val(f, w, env):
    k = f[0]
    if k == "at":
        return env[f[2]][0 if f[1] == "S" else 1]
    if k == "bot":
        return False
    if k in ("all", "ex"):
        g = (val(f[2], w, {**env, f[1]: d}) for d in w)
        return all(g) if k == "all" else any(g)
    v = [val(g, w, env) for g in f[1:]]
    return {"not": lambda: not v[0], "and": lambda: v[0] and v[1], "imp": lambda: not v[0] or v[1],
            "iff": lambda: v[0] == v[1]}[k]()


def sound(G, f):
    return all(val(f, w, {"a": d, "b": e}) for w in WORLDS if w for d in w for e in w
               if all(val(g, w, {"a": d, "b": e}) for g in G))


tried = accepted = bad = 0
for neg in (False, True):
    pr = ns["derivation"](neg)
    pool = [l[1] for l in pr]
    for _ in range(6000):
        q = [list(l) for l in pr[:random.randint(3, len(pr))]]
        i = random.randrange(len(q))
        how = random.randrange(3)
        if how == 0:
            q[i][1] = random.choice(pool)
        elif how == 1 and q[i][2] and i:
            q[i][2] = [random.randrange(i) for _ in q[i][2]]
        elif len(q[i]) > 3:
            q[i][3] = "b"
        else:
            q[i][0] = random.choice(["andE", "impE", "dne", "notI", "impI", "notE"])
        tried += 1
        try:
            G, f = ns["check"](q)
        except (AssertionError, IndexError, TypeError):
            continue
        accepted += 1
        bad += not sound(G, f)
out(accepted > 0 and bad == 0,
    "first reader's checker: %d spoiled derivations, %d still accepted, %d of these unsound" % (tried, accepted, bad))

cm = [[]]   # pretend the equivalence with import failed in the empty domain ONLY
out(bool(cm) and all(not any(s for s, p in m) for m in cm) and [] in cm,
    "finding: the condition of K10 would pass even if the only failure were the empty domain (one direction untested)")
