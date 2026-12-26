"""Referee's own checks for R061.  Uses none of the first reader's code (nor tools/logic.py).
Formulas: a string is a variable; tuples ('>',a,b) ('&',a,b) ('v',a,b) ('~',a,b)."""
import itertools, random, sys, time
from functools import lru_cache
sys.setrecursionlimit(10000)
t0 = time.time(); n = 0; bad = 0
def J(ok, text):
    global n, bad
    n += 1; bad += not ok
    print("J%02d %s %s" % (n, "PASS" if ok else "FAIL", text), flush=True)
def i(*xs):
    r = xs[-1]
    for x in reversed(xs[:-1]): r = ('>', x, r)
    return r
A, B, C = "A", "B", "C"
AX = {"I1": i(A, B, A), "I2": i(i(A, A, B), A, B), "I3": i(i(A, B, C), B, A, C), "I4": i(i(B, C), i(A, B), A, C),
      "II1": i(('&', A, B), A), "II2": i(('&', A, B), B), "II3": i(i(A, B), i(A, C), A, ('&', B, C)),
      "III1": i(A, ('v', A, B)), "III2": i(B, ('v', A, B)), "III3": i(i(B, A), i(C, A), ('v', B, C), A),
      "IV1": i(('~', A, B), A, B), "IV2": i(('~', A, B), B, A), "IV3": i(i(A, B), i(B, A), ('~', A, B))}
def sub(f, s): return s.get(f, f) if isinstance(f, str) else (f[0],) + tuple(sub(x, s) for x in f[1:])
def vs(f): return {f} if isinstance(f, str) else set().union(*map(vs, f[1:]))
def trees(k, at):
    if k == 0: return list(at)
    return [('>', l, r) for j in range(k) for l in trees(j, at) for r in trees(k - 1 - j, at)]

# J01 S and A->A from I by condensed detachment (most general results), so step 0 has all it needs
def walk(t, s):
    while isinstance(t, str) and t in s: t = s[t]
    return t
def full(t, s):
    t = walk(t, s); return t if isinstance(t, str) else (t[0],) + tuple(full(x, s) for x in t[1:])
def unify(a, b, s):
    a, b = walk(a, s), walk(b, s)
    if a == b: return s
    if isinstance(a, str) or isinstance(b, str):
        if not isinstance(a, str): a, b = b, a
        if a in vs(full(b, s)): return None
        return {**s, a: b}
    if a[0] != b[0]: return None
    for x, y in zip(a[1:], b[1:]):
        s = unify(x, y, s)
        if s is None: return None
    return s
cnt = itertools.count()
def fresh(f): return sub(f, {v: "x%d" % next(cnt) for v in vs(f)})
def D(major, minor):
    a, b = fresh(major), fresh(minor); s = unify(a[1], b, {}); return None if s is None else full(a[2], s)
def norm(f):
    m = {}
    def g(x):
        if isinstance(x, str): return m.setdefault(x, "v%d" % len(m))
        return (x[0],) + tuple(g(y) for y in x[1:])
    return g(f)
K, W, Cc, Bb = AX["I1"], AX["I2"], AX["I3"], AX["I4"]
# S = B(B(BW)C)(BB)
S = D(D(Bb, D(D(Bb, D(Bb, W)), Cc)), D(Bb, Bb)); Id = D(W, K)
J(norm(S) == norm(i(i(A, B, C), i(A, B), A, C)) and norm(Id) == norm(i(A, A)),
  "step 0: distribution is the most general result of B(B(BW)C)(BB) from I2, I3, I4; A->A from I1, I2")

# decision of derivability from I: contraction-free sequent search (terminating)
def head(f):
    while not isinstance(f, str): f = f[2]
    return f
@lru_cache(None)
def prov(G, g):
    if g in G: return True
    if not isinstance(g, str): return prov(G | {g[1]}, g[2])
    if not any(head(h) == g for h in G): return False          # make g false, all else true
    for h in G:                                    # p, p->B  =>  B   (invertible)
        if not isinstance(h, str) and isinstance(h[1], str) and h[1] in G:
            return prov((G - {h}) | {h[2]}, g)
    for h in sorted(G, key=lambda h: (head(h) != g, len(str(h)))):  # (X->Y)->Z, those ending in g first
        if not isinstance(h, str) and not isinstance(h[1], str):
            _, (_, x, y), z = h; R = G - {h}
            if prov(R | {('>', y, z)}, ('>', x, y)) and prov(R | {z}, g): return True
    return False
def back(G, g, d, seen=frozenset()):
    """sound short cut: normal proofs of depth d, choosing a premise that ends in the goal"""
    while not isinstance(g, str): G, g = G | {g[1]}, g[2]
    if g in G: return True
    if d == 0 or (G, g) in seen: return False
    for h in sorted((h for h in G if head(h) == g), key=lambda h: len(str(h))):
        q = h; args = []
        while not isinstance(q, str): args.append(q[1]); q = q[2]
        if all(back(G, x, d - 1, seen | {(G, g)}) for x in args): return True
    return False
def pr(G, g): return any(back(G, g, d) for d in range(1, 9)) or prov(G, g)
def der(f): return prov(frozenset(), f)
def derq(f): return pr(frozenset(), f)

# Heyting algebras of upward closed sets of small ordered sets
class H:
    def __init__(self, m, less):
        up = [[y for y in range(m) if x == y or (x, y) in less] for x in range(m)]
        self.top = (1 << m) - 1; um = [sum(1 << y for y in u) for u in up]
        self.E = [s for s in range(1 << m) if all(um[x] & ~s == 0 for x in range(m) if s >> x & 1)]
        self.I = {(a, b): sum(1 << x for x in range(m) if um[x] & a & ~b == 0) for a in self.E for b in self.E}
    def val(self, f, e):
        if isinstance(f, str): return e[f]
        a, b = self.val(f[1], e), self.val(f[2], e)
        return {'>': lambda: self.I[a, b], '&': lambda: a & b, 'v': lambda: a | b, '~': lambda: self.I[a, b] & self.I[b, a]}[f[0]]()
    def ref(self, f):
        w = sorted(vs(f)); return any(self.val(f, dict(zip(w, t))) != self.top for t in itertools.product(self.E, repeat=len(w)))
def posets(m):
    pr = [(x, y) for x in range(m) for y in range(x + 1, m)]
    for k in range(1 << len(pr)):
        L = {p for j, p in enumerate(pr) if k >> j & 1}
        if all((x, z) in L for x, y in L for y2, z in L if y == y2) and all((0, y) in L for y in range(1, m)): yield L
Hs = [H(m, L) for m in (1, 2, 3, 4) for L in posets(m)]
J(not any(h.ref(f) for h in Hs for f in AX.values()) and all((h.I[h.top, b] == h.top) == (b == h.top) for h in Hs for b in h.E), "I-IV hold in all %d algebras of rooted ordered sets with up to 4 points (labelled); detachment keeps the top" % len(Hs))

# the statement itself, on all small pure formulas: derivable from I, or refuted where I-IV hold
def dich(F):
    d = r = 0; openf = []
    for f in F:
        if der(f):
            d += 1
            if any(h.ref(f) for h in Hs[:4]): return None
        elif any(h.ref(f) for h in Hs): r += 1
        else: openf.append(f)
    return d, r, openf
F2 = [f for k in range(6) for f in trees(k, "AB")]; F3 = [f for k in range(5) for f in trees(k, "ABC") if len(vs(f)) == 3]
for F, t in ((F2, "in A, B up to 5 arrows"), (F3, "with exactly A, B, C up to 4 arrows")):
    x = dich(F)
    J(x is not None and not x[2], "the statement: all %d pure formulas %s: %s derivable from I, %s refuted in an algebra where I-IV hold, %s undecided" % (len(F), t, x and x[0], x and x[1], x and len(x[2])))

# the translation, written anew
def T(f, P, neg=None):
    if isinstance(f, str): return [f]
    a, b = T(f[1], P), T(f[2], P)
    if f[0] == '>': return [i(*a, y) for y in b]
    if f[0] == '&': return a + b
    if f[0] == '~': return [i(*a, y) for y in b] + [i(*b, x) for x in a]
    return [i(i(*a, p), i(*b, p), p) for p in P]
parts = [A, i(A, B), ('&', A, B), ('v', A, B), ('~', A, B), ('v', ('&', A, C), B), i(('v', A, B), ('&', B, C))]
parts3 = [A, i(A, B), ('&', A, C), ('v', A, B), ('~', B, C)]          # for the schemata in three letters
def step4(P, TT):
    c = 0; fails = set()
    for k, f in AX.items():
        w = sorted(vs(f))
        for t in itertools.product(parts if len(w) < 3 else parts3, repeat=len(w)):
            for z in TT(sub(f, dict(zip(w, t))), P):
                c += 1
                if not derq(z): fails.add(k)
    return c, fails
c, fails = step4("ABC", T)
J(not fails, "step 4: %d members of T(axiom instance), 7 kinds of parts (5 in the schemata with three letters), all derivable from I by the sequent search" % c)

# lemmas (b), (c), (d) as single sequents with random compound X, Y, Z
rnd = random.Random(5)
def rf(k):
    if k == 0: return rnd.choice("ABC")
    j = rnd.randrange(k); return (rnd.choice(">&v~"), rf(j), rf(k - 1 - j))
def ok(X, Y, Z):
    P = "ABC"; t = lambda f: T(f, P); a, b, d, z = t(X), t(Y), t(('v', X, Y)), t(Z)
    if max(map(len, (a, b, z))) > 6: return None
    return (all(pr(frozenset(t(('>', X, Z)) + a), q) for q in z) and all(pr(frozenset(a), q) for q in d)
            and all(pr(frozenset(b), q) for q in d) and all(pr(frozenset(t(('>', X, Z)) + t(('>', Y, Z)) + d), q) for q in z))
res = [ok(rf(rnd.randrange(3)), rf(rnd.randrange(3)), rf(rnd.randrange(4))) for _ in range(300)]
J(False not in res and res.count(True) > 200, "lemmas (b), (c), (d) for %d random triples X, Y, Z" % res.count(True))

# is (d) dependent on having d_p for EVERY p in P?  negative control
def Tbad(f, P): return T(f, "A")
J(step4("ABC", Tbad)[1] == {"III3"}, "control: with d_p for p = A only, exactly III 3 fails, so step 1's choice of P is used and needed")

# substitution at the end of a derivation as well as in the axioms: T of a substituted theorem
th = [i(('v', A, B), ('v', B, A)), i(('&', A, ('v', B, C)), ('v', ('&', A, B), ('&', A, C))), i(('v', A, ('v', B, C)), ('v', ('v', A, B), C)),
      i(('~', A, B), ('~', B, A)), i(i(('v', A, B), C), i(A, C)), i(('v', A, i(A, B)), i(i(i(A, B), A), A))]
bads = [('v', A, i(A, B)), i(i(A, ('v', B, C)), ('v', i(A, B), i(A, C)))]
okth = all(derq(z) for f in th for s in ({}, {A: ('v', B, C)}, {B: i(A, C), C: ('&', A, B)}) for z in T(sub(f, s), "ABC"))
J(okth and not any(h.ref(f) for h in Hs for f in th), "six theorems of I-IV and their substituted forms have T derivable from I")
J(all(any(h.ref(f) for h in Hs) for f in bads) and not all(derq(z) for z in T(bads[0], "AB")), "control: Av(A->B) is refuted by an algebra and its T is not derivable from I")

# pure formulas untouched; the reading of p. 22 r12.1; V 1, V 2 and V 3
J(all(T(f, "ABC") == [f] for f in F2 + F3), "T leaves all %d pure formulas unchanged" % len(F2 + F3))
bad4 = i(i(A, B), i(B, A), ('~', A, C)); g = sub(bad4, {B: A})
J(der(g[1]) and der(g[2][1]) and g[2][2] == ('~', A, C) and not der(i(A, C)), "r12.1 read with C: B:=A and two detachments give A~C, hence A->C, not derivable from I")
f0 = "f0"; ng = lambda X: ('>', X, f0)             # T(neg X) = T(X) => f0 is T(X -> f0)
v12 = [i(i(A, B), ng(B), ng(A)), i(i(A, ng(A)), ng(A)), i(A, ng(ng(A)))]; v3 = i(ng(ng(A)), A)
pp = parts + [ng(A), ('v', ng(A), B)]
J(all(derq(z) for f in v12 for t in itertools.product(pp, repeat=2) for z in T(sub(f, {A: t[0], B: t[1]}), ["A", "B", "C", f0])) and not der(v3),
  "supplement: V 1, V 2, A->~~A translated are derivable from I for 81 pairs of parts, V 3 is not")
print("%d of %d pass, %.0f s" % (n - bad, n, time.time() - t0)); sys.exit(bad > 0)
