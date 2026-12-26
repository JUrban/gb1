"""The referee's own checks on R061.  Uses none of the first reader's code.
Formulas: a string is a variable; (op, x, y) with op in > & v ~ ; ("-", x) for the bar."""
import itertools, random, sys, time
from functools import lru_cache
sys.setrecursionlimit(100000)
t0 = time.time(); res = []
def J(ok, text):
    res.append(bool(ok)); print("J%02d %s %s" % (len(res), "PASS" if ok else "FAIL", text))
def im(x, y): return (">", x, y)
def ch(xs, y):
    for x in reversed(xs): y = im(x, y)
    return y
def sub(f, s): return s.get(f, f) if isinstance(f, str) else (f[0],) + tuple(sub(x, s) for x in f[1:])
def vs(f): return {f} if isinstance(f, str) else set().union(*(vs(x) for x in f[1:]))

AX = {"I1": im("A", im("B", "A")), "I2": im(im("A", im("A", "B")), im("A", "B")),
      "I3": im(im("A", im("B", "C")), im("B", im("A", "C"))), "I4": im(im("B", "C"), im(im("A", "B"), im("A", "C"))),
      "II1": im(("&", "A", "B"), "A"), "II2": im(("&", "A", "B"), "B"),
      "II3": im(im("A", "B"), im(im("A", "C"), im("A", ("&", "B", "C")))),
      "III1": im("A", ("v", "A", "B")), "III2": im("B", ("v", "A", "B")),
      "III3": im(im("B", "A"), im(im("C", "A"), im(("v", "B", "C"), "A"))),
      "IV1": im(("~", "A", "B"), im("A", "B")), "IV2": im(("~", "A", "B"), im("B", "A")),
      "IV3": im(im("A", "B"), im(im("B", "A"), ("~", "A", "B")))}

# --- decision procedure for -> alone (contraction-free sequent calculus; complete for the formulas derivable from I)
@lru_cache(None)
def prov(G, g):
    while not isinstance(g, str): G = G | {g[1]}; g = g[2]
    if g in G: return True
    for f in G:
        if not isinstance(f, str) and isinstance(f[1], str) and f[1] in G: return prov((G - {f}) | {f[2]}, g)
    for f in G:
        if not isinstance(f, str) and not isinstance(f[1], str):
            H = G - {f}; c, d = f[1][1], f[1][2]
            if prov(H | {im(d, f[2])}, f[1]) and prov(H | {f[2]}, g): return True
    return False
def th(f, prem=()): return prov(frozenset(prem), f)

# --- small ordered models: value of a formula = set of points (bit mask) closed upwards
def models(n):
    pairs = [(i, j) for i in range(n) for j in range(i + 1, n) if i]
    for bits in itertools.product((0, 1), repeat=len(pairs)):
        le = {(i, i) for i in range(n)} | {(0, j) for j in range(n)} | {p for p, b in zip(pairs, bits) if b}
        if all((a, d) in le for a, b in le for c, d in le if b == c): yield [sum(1 << j for j in range(n) if (i, j) in le) for i in range(n)]
class M:
    def __init__(s, up):
        n = len(up); s.top = (1 << n) - 1
        s.vals = [m for m in range(1 << n) if all(up[i] & ~m == 0 for i in range(n) if m >> i & 1)]
        s.imp = {(a, b): sum(1 << i for i in range(n) if up[i] & a & ~b == 0) for a in s.vals for b in s.vals}
    def ev(s, f, e):
        if isinstance(f, str): return e[f]
        a, b = s.ev(f[1], e), s.ev(f[2], e)
        return s.imp[a, b] if f[0] == ">" else a & b if f[0] == "&" else a | b if f[0] == "v" else s.imp[a, b] & s.imp[b, a]
    def refutes(s, f):
        v = sorted(vs(f)); return any(s.ev(f, dict(zip(v, t))) != s.top for t in itertools.product(s.vals, repeat=len(v)))
MS = [M(u) for n in (1, 2, 3, 4) for u in models(n)]
def refuted(f): return any(m.refutes(f) for m in MS)

# --- the statement itself
def trees(k, at):
    if k == 0: return list(at)
    return [im(l, r) for i in range(k) for l in trees(i, at) for r in trees(k - 1 - i, at)]
okax = not any(m.refutes(f) for m in MS for f in AX.values()) and all(m.imp[m.top, x] != m.top for m in MS for x in m.vals if x != m.top)
J(okax, "the axioms I-IV hold in all %d rooted ordered models of up to 4 points, detachment keeps the top value" % len(MS))
def dich(F):
    p = r = 0
    for f in F:
        a, b = th(f), refuted(f)
        if a == b: return None
        p += a; r += b
    return p, r
d2 = dich([f for k in range(6) for f in trees(k, "AB")])
J(d2, "every -> formula in A, B up to 5 arrows is derivable from I or fails in a model of I-IV: %s" % (d2,))
d3 = dich([f for k in range(5) for f in trees(k, "ABC")])
J(d3, "the same in A, B, C up to 4 arrows: %s" % (d3,))

# --- the translation, written anew
def T(f, P):
    if isinstance(f, str): return [f]
    a, b = T(f[1], P), T(f[2], P)
    if f[0] == ">": return [ch(a, y) for y in b]
    if f[0] == "&": return a + b
    if f[0] == "~": return [ch(a, y) for y in b] + [ch(b, x) for x in a]
    return [im(ch(a, p), im(ch(b, p), p)) for p in P]
parts = ["A", "B", im("A", "B"), ("&", "A", "B"), ("v", "A", "B"), ("~", "A", "B"), ("v", ("&", "A", "B"), "B")]
n = 0; ok = True
for k, f in AX.items():
    v = sorted(vs(f))
    for t in itertools.product(parts, repeat=len(v)):
        for y in T(sub(f, dict(zip(v, t))), "AB"): n += 1; ok &= th(y)
J(ok, "all %d members of T(axiom instance), 7 kinds of parts, are derivable from I by a separate decision procedure" % n)

# --- step 3 (d) as written: "with z put for the variable p"
w = lambda f, e: e[f] if isinstance(f, str) else (not w(f[1], e)) or w(f[2], e)
d = lambda x, y, p: im(im(x, p), im(im(y, p), p))
z = im("A", "B"); e = {"A": True, "B": False}
inst = sub(d("A", "B", "A"), {"A": z}); want = d("A", "B", z)
J(inst != want and sub(d("A", "B", "B"), {"B": z}) != want and w(d("A", "B", "A"), e) and w(d("A", "B", "B"), e) and not w(inst, e),
  "(d) as written fails: X=A, Y=B, Z=A->B, P={A,B}: no substitution in d_A or d_B gives the formula wanted; at A true, B false all of T(XvY) is true and the substituted d_A false")
e = {"A": False, "B": False, "C": True}
J(w(d("A", "B", "C"), e) and not w(d("A", "B", "B"), e) and not th(d("A", "B", "B"), (d("A", "B", "C"),)),
  "(d) as written fails also for a variable foreign to X and Y: from the premise d_C the formula with B put for C does not follow")

# --- (d) mended: use d_q, q the last variable of z
def last(f):
    while not isinstance(f, str): f = f[2]
    return f
pure = [f for k in range(3) for f in trees(k, "AB")]
ok = all(th(d(x, y, z), (d(x, y, last(z)),)) for x in pure for y in pure for z in pure)
J(ok, "(d) mended: from d_q alone, q the last variable of z, (X=>z)->((Y=>z)->z) is derivable: all %d triples X, Y, z up to 2 arrows" % len(pure) ** 3)
bad = sum(not th(d(x, y, z), (d(x, y, "BA"[last(z) == "B"]),)) for x in pure for y in pure for z in pure)
J(bad > 0, "the choice of q matters: with the other variable %d of these triples fail" % bad)

# --- random derivations from I-IV by detachment: pure results must be derivable from I, all others through T
rnd = random.Random(7); pool = set(); at = ["A", "B", im("A", "B"), im("A", "A"), ("v", "A", "B"), ("&", "A", "B"), ("~", "A", "B")]
def size(f): return 0 if isinstance(f, str) else 1 + sum(size(x) for x in f[1:])
for k, f in AX.items():
    v = sorted(vs(f))
    for t in itertools.product(at, repeat=len(v)): pool.add(sub(f, dict(zip(v, t))))
base = set(pool)
for _ in range(3):
    pool |= {f[2] for f in pool if f[0] == ">" and f[1] in pool}
new = sorted(pool - base, key=repr); ok = all(th(y) for f in new for y in T(f, "AB"))
pu = [f for f in new if not any(c in repr(f) for c in "&v~")]
J(ok and new, "3 rounds of detachment on %d axiom instances: %d new formulas, all members of T derivable from I; %d of them pure" % (len(base), len(new), len(pu)))

# --- the reading of r12.1
bad = im(im("A", "B"), im(im("B", "A"), ("~", "A", "C")))
J(th(im("A", "A")) and sub(bad, {"B": "A"}) == im(im("A", "A"), im(im("A", "A"), ("~", "A", "C"))) and refuted(im("A", "C")),
  "with A~C in page 22 r12 one gets A->C, which fails in a model: the statement needs A~B")
print("%d of %d pass, %.0f s" % (sum(res), len(res), time.time() - t0)); sys.exit(not all(res))
