"""Checks for item 15 (R147, R148). Exact arithmetic; no floating point."""
from fractions import Fraction as F
from itertools import product

N = 0


def out(ok, text):
    global N
    N += 1
    print("K%02d %s %s" % (N, "PASS" if ok else "FAIL", text))


# ---------------- R147 ----------------
# 1-1+1-...
a = [(-1) ** n for n in range(2000)]
s, t = [], 0
for x in a:
    t += x
    s.append(t)
out(all(s[i] == (1 if i % 2 == 0 else 0) for i in range(len(s))),
    "1-1+1-...: partial sums alternate 1, 0 (first 2000)")
g0 = [a[2 * i] + a[2 * i + 1] for i in range(999)]
g1 = [a[0]] + [a[2 * i + 1] + a[2 * i + 2] for i in range(999)]
out(all(x == 0 for x in g0) and g1[0] == 1 and all(x == 0 for x in g1[1:]),
    "the two bracketings have partial sums constantly 0 and constantly 1")

# block identity for all k: both sides times 4k(2k-1) are polynomials of degree <= 2
ok = all((F(1, 2 * k - 1) - F(1, 4 * k - 2) - F(1, 4 * k)) * 4 * k * (2 * k - 1) == 1
         and F(1, 2) * (F(1, 2 * k - 1) - F(1, 2 * k)) * 4 * k * (2 * k - 1) == 1
         for k in range(1, 6))
out(ok, "block identity 1/(2k-1)-1/(4k-2)-1/(4k) = (1/(2k-1)-1/(2k))/2 (5 points, degree <= 2)")


def h(n):
    return F((-1) ** (n + 1), n)


def block(k):
    return [2 * k - 1, 4 * k - 2, 4 * k]


ok = True
for m in range(1, 301):
    idx = [n for k in range(1, m + 1) for n in block(k)]
    ok &= len(set(idx)) == 3 * m
    ok &= all(n in set(idx) for n in range(1, 2 * m + 1))
out(ok, "rearrangement: no index twice, 1..2m all used in m blocks (m <= 300)")

S = T = F(0)
ok, prev = True, F(0)
for m in range(1, 301):
    S += h(2 * m - 1) + h(2 * m)
    p, q, r = block(m)
    T1 = T + h(p)
    T2 = T1 + h(q)
    T3 = T2 + h(r)
    ok &= h(p) == F(1, p) and h(q) == F(-1, q) and h(r) == F(-1, r)
    ok &= T3 == S / 2 and prev < S and F(1, 2) <= S < 1
    ok &= abs(T1 - T) <= F(1, 2 * m - 1) and abs(T2 - T) <= F(1, 2 * m - 1)
    T, prev = T3, S
out(ok, "T_3m = S_2m/2, S_2m increasing in [1/2,1), inner partial sums within 1/(2m-1) (m <= 300)")


# ---------------- R148 : natural deduction checker ----------------
def sub(f, x, t):
    k = f[0]
    if k == "at":
        return ("at", f[1], t if f[2] == x else f[2])
    if k == "bot":
        return f
    if k in ("all", "ex"):
        return f if f[1] == x else (k, f[1], sub(f[2], x, t))
    return (k,) + tuple(sub(g, x, t) for g in f[1:])


def free(f):
    k = f[0]
    if k == "at":
        return {f[2]}
    if k == "bot":
        return set()
    if k in ("all", "ex"):
        return free(f[2]) - {f[1]}
    return set().union(*[free(g) for g in f[1:]])


PARAMS = {"a", "b"}  # never bound, so substitution cannot capture


def check(proof):
    L = []
    for rule, f, refs, *arg in proof:
        P = [L[i] for i in refs]
        G = frozenset().union(*[p[0] for p in P]) if P else frozenset()
        if rule == "ass":
            assert not P
            G = frozenset([f])
        elif rule == "andE":
            assert P[0][1][0] == "and" and f in P[0][1][1:]
        elif rule == "andI":
            assert f == ("and", P[0][1], P[1][1])
        elif rule == "impE":
            assert P[0][1] == ("imp", P[1][1], f)
        elif rule == "impI":
            assert f[0] == "imp" and f[2] == P[0][1]
            G = G - {f[1]}
        elif rule == "notE":
            assert f == ("bot",) and P[1][1] == ("not", P[0][1])
        elif rule == "notI":
            assert f[0] == "not" and P[0][1] == ("bot",)
            G = G - {f[1]}
        elif rule == "dne":
            assert P[0][1] == ("not", ("not", f))
        elif rule == "allE":
            u, t = P[0][1], arg[0]
            assert u[0] == "all" and t in PARAMS and f == sub(u[2], u[1], t)
        elif rule == "allI":
            t = arg[0]
            assert f[0] == "all" and t in PARAMS and sub(f[2], f[1], t) == P[0][1]
            assert t not in free(f) and all(t not in free(g) for g in G)
        elif rule == "exI":
            t = arg[0]
            assert f[0] == "ex" and t in PARAMS and sub(f[2], f[1], t) == P[0][1]
        elif rule == "exE":
            e, c, t = P[0][1], P[1], arg[0]
            assert e[0] == "ex" and t in PARAMS and f == c[1]
            inst = sub(e[2], e[1], t)
            G = P[0][0] | (c[0] - {inst})
            assert t not in free(f) and t not in free(e) and all(t not in free(g) for g in G)
        elif rule == "iffI":
            assert P[0][1][0] == "imp" and P[1][1] == ("imp", P[0][1][2], P[0][1][1])
            assert f == ("iff", P[0][1][1], P[0][1][2])
        else:
            raise AssertionError(rule)
        L.append((G, f))
    return L[-1]


def at(p, t):
    return ("at", p, t)


def neg(f):
    return ("not", f)


BOT = ("bot",)
S_, P_ = at("S", "a"), at("P", "a")


def forms(negated):
    """negated False: all S are P; True: no S is P."""
    Q = (lambda t: neg(at("P", t))) if negated else (lambda t: at("P", t))
    R = (lambda t: at("P", t)) if negated else (lambda t: neg(at("P", t)))
    A = ("all", "x", ("imp", at("S", "x"), Q("x")))
    E = ("ex", "x", ("and", at("S", "x"), R("x")))
    return Q("a"), R("a"), A, E


def derivation(negated):
    q, r, A, E = forms(negated)
    body = ("and", S_, r)
    pr = [
        ("ass", A, []),                            # 0
        ("ass", E, []),                            # 1
        ("ass", body, []),                         # 2
        ("allE", ("imp", S_, q), [0], "a"),        # 3
        ("andE", S_, [2]),                         # 4
        ("impE", q, [3, 4]),                       # 5
        ("andE", r, [2]),                          # 6
    ]
    # contradiction between q and r (one is the negation of the other)
    pr.append(("notE", BOT, [6, 5] if negated else [5, 6]))   # 7
    pr += [
        ("exE", BOT, [1, 7], "a"),                 # 8
        ("notI", neg(E), [8]),                     # 9
        ("impI", ("imp", A, neg(E)), [9]),         # 10
        ("ass", neg(E), []),                       # 11
        ("ass", S_, []),                           # 12
    ]
    if not negated:
        pr += [
            ("ass", r, []),                        # 13  not P a
            ("andI", body, [12, 13]),              # 14
            ("exI", E, [14], "a"),                 # 15
            ("notE", BOT, [15, 11]),               # 16
            ("notI", neg(r), [16]),                # 17
            ("dne", q, [17]),                      # 18
        ]
    else:
        pr += [
            ("ass", r, []),                        # 13  P a
            ("andI", body, [12, 13]),              # 14
            ("exI", E, [14], "a"),                 # 15
            ("notE", BOT, [15, 11]),               # 16
            ("notI", q, [16]),                     # 17  not P a
        ]
    last = len(pr) - 1
    pr.append(("impI", ("imp", S_, q), [last]))
    pr.append(("allI", A, [len(pr) - 1], "a"))
    pr.append(("impI", ("imp", neg(E), A), [len(pr) - 1]))
    pr.append(("iffI", ("iff", A, neg(E)), [10, len(pr) - 1]))
    return pr


for negated, name in ((False, "all S are P <-> no S that is not P"),
                      (True, "no S is P <-> no S that is P")):
    _, _, A, E = forms(negated)
    pr = derivation(negated)
    G, f = check(pr)
    out(G == frozenset() and f == ("iff", A, neg(E)),
        "derivation checked, %d lines, no open assumption: %s" % (len(pr), name))


def rejected(pr):
    try:
        check(pr)
    except AssertionError:
        return True
    return False


bad1 = [("ass", S_, []), ("allI", ("all", "x", at("S", "x")), [0], "a")]
bad2 = [("ass", ("ex", "x", at("S", "x")), []), ("ass", S_, []), ("exE", S_, [0, 1], "a")]
out(rejected(bad1) and rejected(bad2), "checker rejects two eigenvariable violations")


def models():
    for n in range(0, 5):
        for S in product((0, 1), repeat=n):
            for P in product((0, 1), repeat=n):
                yield list(zip(S, P))


ok = all(all((not s) or p for s, p in m) == (not any(s and not p for s, p in m))
         and all((not s) or not p for s, p in m) == (not any(s and p for s, p in m))
         for m in models())
out(ok, "both equivalences true in every model with 0..4 things (cross-check)")


def with_import(m):
    return any(s for s, p in m) and all((not s) or p for s, p in m)


cm = [m for m in models() if with_import(m) != (not any(s and not p for s, p in m))]
out(bool(cm) and all(not any(s for s, p in m) for m in cm) and [] in cm,
    "with existential import the equivalence fails, exactly when nothing is S")
