"""Referee's own checks; no code of the first reader is imported.
Semantics over domains of 2 and 3 things; a truth value is a bit set over all interpretations and assignments."""
import itertools, random, time

BIN = ("&", "|", ">", "=")
QS = (("A", "x"), ("E", "x"), ("A", "y"), ("E", "y"))
BOUND = set("xyzw")

def put(f, m):                      # replace argument letters (free occurrences) by m
    k = f[0]
    if k == "at": return ("at", f[1], tuple(m.get(t, t) for t in f[2]))
    if k in "AE": return (k, f[1], put(f[2], {u: v for u, v in m.items() if u != f[1]}))
    return (k,) + tuple(put(g, m) for g in f[1:])
def occurs(f, x):
    if f[0] == "at": return x in f[2]
    if f[0] in "AE": return f[1] == x or occurs(f[2], x)
    return any(occurs(g, x) for g in f[1:])
def formula(f, d=0):                # p. 63 r17-r21 read literally
    if f[0] == "at": return not BOUND & set(f[2])
    if f[0] in "AE":
        g = put(f[2], {f[1]: "n%d" % d})
        return not occurs(g, f[1]) and formula(g, d + 1)
    return all(formula(g, d) for g in f[1:])
def subst(k, X):                    # K[X], X has the displayed letter a
    if k[0] == "at": return put(X, {"a": k[2][0]}) if k[1] == "H" else k
    if k[0] in "AE": return (k[0], k[1], subst(k[2], X))
    return (k[0],) + tuple(subst(g, X) for g in k[1:])
def has(k):
    if k[0] == "at": return k[1] == "H"
    return has(k[2]) if k[0] in "AE" else any(has(g) for g in k[1:])

class Model:
    VARS = "axyzw"
    def __init__(s, n):
        s.n = n
        s.ints = list(itertools.product((0, 1), itertools.product((0, 1), repeat=n), range(2 ** (n * n)))) if n == 2 else None
        if s.ints is None:
            r = random.Random(3)
            s.ints = [(r.randrange(2), tuple(r.randrange(2) for _ in range(n)), r.randrange(2 ** (n * n))) for _ in range(40)]
        s.envs = list(itertools.product(range(n), repeat=len(s.VARS)))
        s.N = len(s.ints) * len(s.envs); s.full = (1 << s.N) - 1
        s.stride = {v: n ** (len(s.VARS) - 1 - i) for i, v in enumerate(s.VARS)}
        s.base = {v: s.bits(lambda I, e: e[v] == 0) for v in s.VARS}
        s.memo = {}
    def bits(s, fn):
        out = []
        for I in s.ints:
            for e in s.envs: out.append("1" if fn(I, dict(zip(s.VARS, e))) else "0")
        return int("".join(reversed(out)), 2)
    def ev(s, f):
        r = s.memo.get(f)
        if r is not None: return r
        k = f[0]
        if k == "at":
            p, t = f[1], f[2]
            if p == "p": r = s.bits(lambda I, e: I[0])
            elif p == "P": r = s.bits(lambda I, e: I[1][e[t[0]]])
            else: r = s.bits(lambda I, e: I[2] >> (e[t[0]] * s.n + e[t[1]]) & 1)
        elif k == "~": r = s.full ^ s.ev(f[1])
        elif k in "AE":
            v, st, b = s.ev(f[2]), s.stride[f[1]], s.base[f[1]]
            parts = [(v >> (st * i)) & b for i in range(s.n)]
            c = parts[0]
            for p in parts[1:]: c = c & p if k == "A" else c | p
            r = 0
            for i in range(s.n): r |= c << (st * i)
        else:
            u, v = s.ev(f[1]), s.ev(f[2])
            r = u & v if k == "&" else u | v if k == "|" else (s.full ^ u) | v if k == ">" else s.full ^ u ^ v
        s.memo[f] = r
        return r

at = lambda p, *t: ("at", p, t)
p, Pa = at("p"), at("P", "a")
PAIRS = [(Pa, ("~", ("~", Pa))),
         (("E", "y", at("R", "y", "a")), ("E", "z", at("R", "z", "a"))),
         (("E", "x", at("R", "x", "a")), ("~", ("A", "z", ("~", at("R", "z", "a"))))),
         (p, ("&", p, ("|", Pa, ("~", Pa)))),
         (("&", ("A", "w", at("R", "a", "w")), Pa), ("&", Pa, ("A", "w", at("R", "a", "w"))))]
atoms = [at("H", "a"), at("H", "x"), at("H", "y"), at("P", "x"), p]
def step(fs):
    return fs + [("~", f) for f in fs] + [(o, f, g) for o in BIN for f in fs for g in fs] + [(q, x, f) for q, x in QS for f in fs]

n_ = 0
def J(ok, text):
    global n_; n_ += 1; print("J%02d %s %s" % (n_, "PASS" if ok else "FAIL", text))

t0 = time.time()
l1 = step(atoms); l2 = list(dict.fromkeys(step(l1)))
rng = random.Random(1)
l3 = [(q, x, f) for q, x in QS for f in rng.sample(l2, 6000)]
ks = [k for k in dict.fromkeys(l2 + l3) if has(k)]

M2 = Model(2); M3 = Model(3)
J(all(M.ev(A) == M.ev(B) for M in (M2, M3) for A, B in PAIRS), "the 5 premise pairs A(a) ~ B(a) hold (2 things, all structures; 3 things, 40 structures)")

good = []
for i, (A, B) in enumerate(PAIRS):
    for k in ks:
        S, T = subst(k, A), subst(k, B)
        if formula(S) and formula(T): good.append((i, k, S, T))
fails = [(i, k) for i, k, S, T in good if M2.ev(S) != M2.ev(T)]
J(not fails and len(good) > 10000, "theorem, semantically, 2 things: K[A] ~ K[B] holds in all %d cases where both are formulas (%d contexts: all to depth 2, plus sampled quantified ones of depth 3)" % (len(good), len(ks)))
M2.memo = {}
samp = rng.sample(good, 800)
J(all(M3.ev(S) == M3.ev(T) for i, k, S, T in samp), "same on %d sampled cases with 3 things (40 structures)" % len(samp))

# control: the formula condition is needed (B(a) with its own bound x)
A, B = PAIRS[2]
k = ("A", "x", at("H", "x"))
S, T = subst(k, A), subst(k, B)
J(not formula(S) and formula(T), "with A = (Ex)R(x,a) under (x), K[A] is no formula while K[B] is: the hypothesis must speak of both")
A2, B2 = ("E", "y", at("R", "y", "a")), ("E", "x", at("R", "x", "a"))
S, T = subst(k, A2), subst(k, B2)
J(M2.ev(A2) == M2.ev(B2) and not formula(T) and M2.ev(S) != M2.ev(T), "without it the conclusion fails: (x)(Ey)R(y,x) and (x)(Ex)R(x,x) differ in 2 things")

# lemma of steps 7 and 8: everything the two schemata need
cnt = 0; ok = True
for i, k, S, T in good:
    if k[0] not in "AE" or not has(k): continue
    x = k[1]; k1a = put(k[2], {x: "c"}); cnt += 1
    for X, W in ((PAIRS[i][0], S), (PAIRS[i][1], T)):
        F = subst(k1a, X)
        ok &= formula(F) and not occurs(F, x) and not occurs(W, "c") and put(F, {"c": x}) == W[2]
J(ok and cnt > 1000, "steps 7, 8 in %d cases: K1(c)[X] is a formula without x, c is not in K[X], and x for c gives back K1(x)[X]" % cnt)

# steps 2-6: the parts of a compound formula K[X] are formulas (needed for the induction hypothesis)
ok = all(formula(g) for i, k, S, T in good if k[0] not in ("at", "A", "E") for W in (S, T) for g in W[1:])
J(ok, "steps 2-6: both parts of every compound K[A], K[B] are formulas again")

# step 1: free letters put into a valid premise, also a letter the premise already has (z stands for a second free letter)
C, D = ("&", at("R", "a", "z"), Pa), ("&", Pa, at("R", "a", "z"))
J(M2.ev(C) == M2.ev(D) and all(M2.ev(put(C, {"a": t})) == M2.ev(put(D, {"a": t})) for t in ("a", "z", "w")), "step 1: substitution for the free letter keeps a valid premise valid")

# propositional paragraph: (A~B) -> (K[A]~K[B]) for all contexts to depth 2 in H, C
def stp(fs): return fs + [("~", f) for f in fs] + [(o, f, g) for o in BIN for f in fs for g in fs]
def tv(f, v):
    if f[0] == "v": return v[f[1]]
    if f[0] == "~": return not tv(f[1], v)
    a, b = tv(f[1], v), tv(f[2], v)
    return (a and b) if f[0] == "&" else (a or b) if f[0] == "|" else (not a or b) if f[0] == ">" else a == b
pc = stp(stp([("v", "H"), ("v", "C")]))
ok = all((bool(a) != bool(b)) or tv(f, {"H": bool(a), "C": bool(c)}) == tv(f, {"H": bool(b), "C": bool(c)}) for f in pc for a in (0, 1) for b in (0, 1) for c in (0, 1))
J(ok, "propositional: (A~B) -> (K[A]~K[B]) is true on all rows for %d contexts" % len(pc))

# two checks of the first reader that cannot fail
junk = [random.random() for _ in range(4)]
J(all(junk[2*x+u] == junk[2*y+v] for x, y, u, v in itertools.product((0, 1), repeat=4) if x == y and u == v),
  "K02's assertion holds for a list of 4 random numbers: it compares an entry with itself and tests nothing")
un = [(0, 0), (1, 1), (0, 1), (1, 0)]
J(set(un) == set(itertools.product((0, 1), repeat=2)), "K03's set of 4 functions is all pairs of bits, so membership in it cannot fail")
