"""Referee's checks on R061 (II, III, IV conservative over I in -> alone).  Uses none of the first reader's code.
Formulas: a string is a variable; ('>',a,b) ('&',a,b) ('v',a,b) ('~',a,b)."""
import itertools, random, sys, time
from functools import lru_cache
sys.setrecursionlimit(10000)
t0 = time.time(); tot = [0, 0]
def J(ok, s): tot[0] += 1; tot[1] += bool(ok); print("J%02d %s %s" % (tot[0], "PASS" if ok else "FAIL", s), flush=True)
def I(a, b): return (">", a, b)
def ch(xs, y):
    for x in reversed(xs): y = I(x, y)
    return y
def vs(f): return frozenset([f]) if isinstance(f, str) else vs(f[1]) | vs(f[2])
def sub(f, s): return s[f] if isinstance(f, str) else (f[0], sub(f[1], s), sub(f[2], s))

# decision procedure for positive implicational logic (contraction-free sequent calculus)
@lru_cache(None)
def pr(G, g):
    if not isinstance(g, str): return pr(G | {g[1]}, g[2])
    if g in G: return True
    for h in G:
        if not isinstance(h, str) and isinstance(h[1], str) and h[1] in G: return pr((G - {h}) | {h[2]}, g)
    for h in G:
        if not isinstance(h, str) and not isinstance(h[1], str):
            R = G - {h}; c, d = h[1][1], h[1][2]
            if pr(R | {I(d, h[2])}, h[1]) and pr(R | {h[2]}, g): return True
    return False
def flat(f):
    xs = []
    while not isinstance(f, str): xs.append(f[1]); f = f[2]
    return xs, f
def gd(G, g, k):
    """goal-directed search for a normal proof to depth k: a yes is a proof, a no only says none was found"""
    xs, p = flat(g); G = G | frozenset(xs)
    if p in G: return True
    key = (G, p)
    if yes.get(key): return True
    if no.get(key, -1) >= k or k == 0: return False
    for h in sorted(G, key=lambda h: len(str(h))):
        ys, q = flat(h)
        if q == p and all(gd(G, y, k - 1) for y in ys): yes[key] = True; return True
    no[key] = k; return False
yes, no = {}, {}
def der(f, H=()): return pr(frozenset(H), f)
def der2(f, H=()):
    """for long formulas: a normal proof found, or a countermodel with up to 3 worlds, or (rarely) the full procedure"""
    if any(gd(frozenset(H), f, k) for k in (2, 4, 6)): return True
    if refut(ch(list(H), f)): return False
    return der(f, H)

# Kripke models: posets on n worlds, values = up-closed sets as bit masks
def models(n):
    pairs = [(i, j) for i in range(n) for j in range(i + 1, n)]
    for bits in itertools.product((0, 1), repeat=len(pairs)):
        r = {p for p, b in zip(pairs, bits) if b}
        if any((i, l) not in r for (i, j) in r for (k, l) in r if j == k): continue
        yield tuple((1 << i) | sum(1 << j for j in range(i + 1, n) if (i, j) in r) for i in range(n))
class M:
    def __init__(s, up):
        s.up = up; n = len(up); s.full = (1 << n) - 1
        s.U = [m for m in range(1 << n) if all(up[i] & ~m == 0 for i in range(n) if m >> i & 1)]
        s.im = {(a, b): sum(1 << i for i in range(n) if up[i] & a & ~b == 0) for a in s.U for b in s.U}
    def ev(s, f, e):
        if isinstance(f, str): return e[f]
        a, b = s.ev(f[1], e), s.ev(f[2], e)
        return s.im[a, b] if f[0] == ">" else a & b if f[0] == "&" else a | b if f[0] == "v" else s.im[a, b] & s.im[b, a]
    def valid(s, f):
        V = sorted(vs(f)); return all(s.ev(f, dict(zip(V, t))) == s.full for t in itertools.product(s.U, repeat=len(V)))
MS = [M(u) for n in (1, 2, 3) for u in models(n)]
M4 = [M(u) for u in models(4)]

a, b, c = "a", "b", "c"
AX = {"I1": I(a, I(b, a)), "I2": I(I(a, I(a, b)), I(a, b)), "I3": I(I(a, I(b, c)), I(b, I(a, c))), "I4": I(I(b, c), I(I(a, b), I(a, c))),
      "II1": I(("&", a, b), a), "II2": I(("&", a, b), b), "II3": I(I(a, b), I(I(a, c), I(a, ("&", b, c)))),
      "III1": I(a, ("v", a, b)), "III2": I(b, ("v", a, b)), "III3": I(I(b, a), I(I(c, a), I(("v", b, c), a))),
      "IV1": I(("~", a, b), I(a, b)), "IV2": I(("~", a, b), I(b, a)), "IV3": I(I(a, b), I(I(b, a), ("~", a, b)))}

def T(f, P, printed):
    """the translation; printed=True: d_p only for p occurring in the disjunction (answer.md); False: for every p in P"""
    if isinstance(f, str): return [f]
    x, y = T(f[1], P, printed), T(f[2], P, printed)
    if f[0] == ">": return [ch(x, q) for q in y]
    if f[0] == "&": return x + y
    if f[0] == "~": return [ch(x, q) for q in y] + [ch(y, q) for q in x]
    return [I(ch(x, p), I(ch(y, p), p)) for p in sorted(P) if not printed or p in vs(f)]

# J01 S from B, C, W by principal types
def S_type():
    s, k = {}, [0]
    def w(t):
        while isinstance(t, int) and t in s: t = s[t]
        return t
    def occ(n, t): t = w(t); return t == n if isinstance(t, int) else occ(n, t[1]) or occ(n, t[2])
    def un(x, y):
        x, y = w(x), w(y)
        if x == y: return
        if isinstance(x, int): assert not occ(x, y); s[x] = y
        elif isinstance(y, int): un(y, x)
        else: un(x[1], y[1]); un(x[2], y[2])
    def ty(t):
        if isinstance(t, str): k[0] += 3; return sub({"B": AX["I4"], "C": AX["I3"], "W": AX["I2"]}[t], dict(a=k[0], b=k[0] + 1, c=k[0] + 2))
        f, x = ty(t[0]), ty(t[1]); k[0] += 3; un(f, I(x, k[0])); return k[0]
    r, names = ty((("B", (("B", ("B", "W")), "C")), ("B", "B"))), {}
    def out(t): t = w(t); return names.setdefault(t, "abcdefgh"[len(names)]) if isinstance(t, int) else (t[0], out(t[1]), out(t[2]))
    return out(r)
J(S_type() == I(I(a, I(b, c)), I(I(a, b), I(a, c))), "I2, I3, I4 give the distribution formula exactly (principal type of B(B(BW)C)(BB)), so the deduction theorem holds in I")

J(all(m.valid(f) for m in MS for f in AX.values()), "I-IV hold in all %d ordered models with up to 3 worlds (detachment and substitution keep validity)" % len(MS))

def trees(k, at): return list(at) if k == 0 else [I(l, r) for i in range(k) for l in trees(i, at) for r in trees(k - 1 - i, at)]
def refut(f, MS=MS):
    V = sorted(vs(f))
    return any(m.ev(f, dict(zip(V, t))) != m.full for m in MS for t in itertools.product(m.U, repeat=len(V)))
fs = [f for k in range(6) for f in trees(k, "ab")] + [f for k in range(4) for f in trees(k, "abc")]
d = [der(f) for f in fs]; un = [f for f, x in zip(fs, d) if (refut(f) if x else not (refut(f) or refut(f, M4)))]
J(not un, "the statement itself: of %d pure formulas (a,b to 5 arrows; a,b,c to 3) %d are derivable from I, every other one fails in a model of I-IV; undecided or contradictory: %d" % (len(fs), sum(d), len(un)))

# the step that fails as printed
inst = AX["III3"]; PT = T(inst, "abc", True)
m = M((7, 2, 4)); e = {"a": 0, "b": 2, "c": 4}          # root below two worlds, b in one, c in the other, a nowhere
e2 = {"a": 6, "b": 2, "c": 4}                           # a in both upper worlds
J(len(PT) == 1 and m.ev(PT[0], e2) != m.full and not der(PT[0]) and all(m.valid(AX[k]) for k in ("I1", "I2", "I3", "I4")),
  "COUNTEREXAMPLE to 3(d)/4 as printed: with d_p only for p occurring in B or C, T(III 3) for variables A, B, C fails in a 3-world model of I")
J(all(der(q) for q in T(inst, "abc", False)), "with d_p for every p in P the same formula is derivable from I")

parts = [a, b, c, I(a, b), ("&", a, c), ("v", b, c), ("~", a, b), ("v", a, a), I(("v", a, b), c)]
bad = {True: {}, False: {}}; n = 0
for k, f in AX.items():
    V = sorted(vs(f))
    for t in itertools.product(parts, repeat=len(V)):
        n += 1; X = sub(f, dict(zip(V, t)))
        for pri in (True, False):
            if not all(der2(q) for q in T(X, "abc", pri)): bad[pri][k] = bad[pri].get(k, 0) + 1
J(not bad[False], "T with every p in P: all %d instances of the axioms I-IV (9 kinds of parts) go into formulas derivable from I" % n)
J(set(bad[True]) == {"III3"}, "T as printed: only III 3 breaks, at %s instances" % bad[True])

rnd = random.Random(7)
def rf(k): return rnd.choice("abc") if k == 0 else (lambda i: (rnd.choice(">&v~"), rf(i), rf(k - 1 - i)))(rnd.randrange(k))
ok = cnt = 0
for _ in range(300):
    X, Y = rf(rnd.randint(0, 2)), rf(rnd.randint(0, 2)); H = T(X, "abc", False) + T(I(X, Y), "abc", False)
    cnt += 1; ok += all(der2(q, H) for q in T(Y, "abc", False))
J(ok == cnt, "step 5: T(X), T(X->Y) give T(Y) for %d random compound pairs" % cnt)
J(all(T(f, "abc", False) == [f] for f in fs), "T leaves the %d pure formulas unchanged" % len(fs))
wr = I(I(a, a), I(I(a, a), ("~", a, c)))
J(not der(I(a, c)) and T(wr, "abc", False)[0] == I(I(a, a), I(I(a, a), I(a, c))), "r12.1 with C for B would yield a->c: the reading B (seen in the ink) is needed")
print("%d of %d pass, %.1f s" % (tot[1], tot[0], time.time() - t0)); sys.exit(tot[0] != tot[1])
