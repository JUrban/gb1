"""The referee's own checks for R061.  Uses nothing of the first reader's code nor of tools/logic.py.
A formula: a string (variable) or a tuple (sign, left, right), sign one of > & v ~ ."""
import itertools, random, sys, time
sys.setrecursionlimit(10000)
t0 = time.time(); num = [0, 0]
def J(ok, text):
    num[0] += 1; num[1] += bool(ok); print("J%02d %s %s" % (num[0], "PASS" if ok else "FAIL", text), flush=True)
def i(*xs):
    r = xs[-1]
    for x in reversed(xs[:-1]): r = (">", x, r)
    return r
A, B, C = "A", "B", "C"
AX = {"I1": i(A, B, A), "I2": i(i(A, A, B), A, B), "I3": i(i(A, B, C), B, A, C), "I4": i(i(B, C), i(A, B), A, C),
      "II1": i(("&", A, B), A), "II2": i(("&", A, B), B), "II3": i(i(A, B), i(A, C), A, ("&", B, C)),
      "III1": i(A, ("v", A, B)), "III2": i(B, ("v", A, B)), "III3": i(i(B, A), i(C, A), ("v", B, C), A),
      "IV1": i(("~", A, B), A, B), "IV2": i(("~", A, B), B, A), "IV3": i(i(A, B), i(B, A), ("~", A, B))}
def sub(f, s): return s.get(f, f) if isinstance(f, str) else (f[0], sub(f[1], s), sub(f[2], s))
def vs(f): return {f} if isinstance(f, str) else vs(f[1]) | vs(f[2])
def match(f, g, s):
    if isinstance(f, str): return s.setdefault(f, g) == g
    return not isinstance(g, str) and f[0] == g[0] and match(f[1], g[1], s) and match(f[2], g[2], s)

# ---- a line checker: lines are formulas; each must be an instance of an allowed axiom or come from two earlier lines
def lines_ok(lines, allowed):
    seen, by = set(), {}
    for f in lines:
        if not any(match(AX[k], f, {}) for k in allowed) and not any(a in seen for a in by.get(f, ())): return False
        seen.add(f)
        if not isinstance(f, str): by.setdefault(f[2], []).append(f[1])
    return True

# ---- Kripke tables: rooted trees, values are upward closed sets as bit masks
def trees(n):
    for par in itertools.product(*[range(k) for k in range(1, n)]):
        up = [1 << k for k in range(n)]
        for k in range(n - 1, 0, -1): up[par[k - 1]] |= up[k]
        yield up
def ups(up): return [m for m in range(1 << len(up)) if all(up[k] & ~m == 0 for k in range(len(up)) if m >> k & 1)]
def arrow(a, b, up): return sum(1 << k for k in range(len(up)) if up[k] & a & ~b == 0)
def ev(f, val, up, memo):
    if isinstance(f, str): return val[f]
    if f in memo: return memo[f]
    a, b = ev(f[1], val, up, memo), ev(f[2], val, up, memo); s = f[0]
    r = a & b if s == "&" else a | b if s == "v" else arrow(a, b, up) if s == ">" else arrow(a, b, up) & arrow(b, a, up)
    memo[f] = r; return r
def models(names, nmax):
    for n in range(1, nmax + 1):
        for up in trees(n):
            U = ups(up)
            for t in itertools.product(U, repeat=len(names)): yield dict(zip(names, t)), up
def filt(forms, names, nmax):
    """the formulas true at the root of every table"""
    left = list(forms)
    for val, up in models(names, nmax):
        memo = {}; full = (1 << len(up)) - 1; left = [f for f in left if ev(f, val, up, memo) == full]
    return left

# ---- a prover for -> alone (normal proofs, with loop check) that returns a term, and the term as lines from group I
def prove(goal, ctx=(), limit=20000):
    cnt = [0]; done = {}
    def go(g, cx, path):
        new = []
        while not isinstance(g, str): new.append(g[1]); g = g[2]
        cx2 = cx | frozenset(new); key = (cx2, g); cnt[0] += 1
        if cnt[0] > limit: raise TimeoutError
        if key in path: return None
        if key not in done:
            for h in sorted(cx2, key=str):
                args, t = [], h
                while not isinstance(t, str): args.append(t[1]); t = t[2]
                if t != g: continue
                term = ("hyp", h)
                for x in args:
                    q = go(x, cx2, path | {key})
                    if q is None: break
                    term = ("app", term, q)
                else: done[key] = term; break
            else: return None
        t = done[key]
        for h in reversed(new): t = ("lam", h, t)
        return t
    return go(goal, frozenset(ctx), frozenset())
def S(a, b, c): return i(i(a, b, c), i(a, b), a, c)
def S_lines(a, b, c):
    ab, ac, bc, abc = i(a, b), i(a, c), i(b, c), i(a, b, c); x, y, z = i(a, ab, ac), i(ab, a, ac), i(ab, ac)
    bb0, bb1 = i(bc, ab, ac), i(abc, x)                       # I4;  prefixed by a
    w0 = i(i(a, ac), ac); w1 = i(y, z)
    return [bb0, i(bb0, bb1), bb1, i(x, y), i(i(x, y), bb1, i(abc, y)), i(bb1, abc, y), i(abc, y),
            w0, i(w0, w1), w1, i(w1, i(abc, y), i(abc, z)), i(i(abc, y), abc, z), i(abc, z)]
def lines_of(term):
    """all lam removed by the classical deduction theorem; gives the lines of a derivation from I"""
    def ty(t):
        return t[1] if t[0] in ("hyp", "ax") else ty(t[1])[2] if t[0] == "app" else i(t[1], ty(t[2]))
    def occurs(h, t): return t[0] == "hyp" and t[1] == h or t[0] == "app" and (occurs(h, t[1]) or occurs(h, t[2]))
    def rem(h, t):
        T = ty(t)
        if not occurs(h, t): return ("app", ("ax", i(T, h, T)), t)
        if t[0] == "hyp": return ("app", ("ax", i(i(h, h, h), h, h)), ("ax", i(h, h, h)))
        a = ty(t[2]); return ("app", ("app", ("ax", S(h, a, T)), rem(h, t[1])), rem(h, t[2]))
    def flat(t):
        if t[0] == "app": return ("app", flat(t[1]), flat(t[2]))
        return rem(t[1], flat(t[2])) if t[0] == "lam" else t
    out, seen = [], set()
    def put(f):
        if f not in seen: seen.add(f); out.append(f)
    def walk(t):
        if t[0] == "app": walk(t[1]); walk(t[2]); put(ty(t))
        elif t[0] == "ax":
            f = t[1]
            if any(match(AX[k], f, {}) for k in ("I1", "I2", "I3", "I4")): put(f)
            else:
                for l in S_lines(f[1][1], f[1][2][1], f[1][2][2]): put(l)
        else: raise ValueError("premise left")
    walk(flat(term)); return out
I = ("I1", "I2", "I3", "I4")

# ---- the translation, typed anew from step 2 of answer.md
def T(f, P):
    if isinstance(f, str): return [f]
    s, a, b = f
    if s == ">": return [i(*T(a, P), y) for y in T(b, P)]
    if s == "&": return T(a, P) + T(b, P)
    if s == "~": return T(i(a, b), P) + T(i(b, a), P)
    return [i(i(*T(a, P), p), i(*T(b, P), p), p) for p in P]
def pures(k, at):
    return list(at) if k == 0 else [i(l, r) for j in range(k) for l in pures(j, at) for r in pures(k - 1 - j, at)]
def provable(f, ctx=()):
    try: return prove(f, ctx) is not None
    except TimeoutError: return None

# J01
L = S_lines(A, B, C)
J(lines_ok(L, I) and L[-1] == S(A, B, C) and not lines_ok(L[1:], I) and not lines_ok([i(A, B)], I),
  "step 0: the distribution formula from I2, I3, I4 in %d lines, my own lines and checker" % len(L))
# J02
bad = sum(1 for n in range(1, 5) for up in trees(n) for t in itertools.product(ups(up), repeat=3) for f in AX.values()
          if ev(f, dict(zip("ABC", t)), up, {}) != (1 << n) - 1)
J(bad == 0, "I-IV take the value 'true' in every tree table with up to 4 worlds, so what these tables refute is not derivable from I-IV")
# J03 the statement itself
def statement(forms, names, nmax):
    cand = filt(forms, names, nmax); der = 0
    for f in cand:
        t = prove(f); l = t and lines_of(t)
        if not l or f not in l or not lines_ok(l[:l.index(f) + 1], I): return None   # repeated lines are written once, so f may stand earlier
        der += 1
    return len(forms), der, len(forms) - der
r = statement([f for k in range(6) for f in pures(k, "AB")], "AB", 4)
J(r, "the statement, all formulas in A, B up to 5 arrows (all, derived from I, refuted for I-IV): %s, none left over" % (r,))
r = statement([f for k in range(5) for f in pures(k, "ABC")], "ABC", 3)
J(r, "the statement, all formulas in A, B, C up to 4 arrows: %s, none left over" % (r,))
# lemmas
small = ["A", "B", i(A, B), ("&", A, B), ("v", A, B), ("~", A, B), i(("v", A, B), A), ("v", i(A, B), B), ("&", A, ("v", A, B))]
P = "AB"; res = []
for X, Y in itertools.product(small, repeat=2):
    for z in T(X, P): pass
    ctx = T(X, P); res += [provable(z, ctx) for z in T(("v", X, Y), P) + T(("v", Y, X), P)]
J(res and all(res), "lemma (c): %d members, each proved in -> alone by my own prover" % len(res))
res = []
for X, Y, Z in itertools.product(small, repeat=3):
    ctx = T(i(X, Z), P) + T(i(Y, Z), P) + T(("v", X, Y), P); res += [provable(z, ctx) for z in T(Z, P)]
J(res.count(False) == 0 and res.count(True) > 700, "lemma (d): %d members, proved %d, search given up %d, refuted %d" % (len(res), res.count(True), res.count(None), res.count(False)))
# the condition that p is in P
ctx = T(i(A, C), "AB") + T(i(B, C), "AB")
J(provable(C, ctx + T(("v", A, B), "AB")) is False and provable(C, ctx + T(("v", A, B), "ABC")) is True,
  "lemma (d) fails if P leaves out a variable of Z (A v B, Z = C) and holds with it: the end of step 2 is really used")
# step 4 for all axioms
res = []
for k, f in AX.items():
    names = sorted(vs(f))
    for t in itertools.product(small[:7], repeat=len(names)): res += [provable(z) for z in T(sub(f, dict(zip(names, t))), P)]
J(res.count(False) == 0 and res.count(True) > 2000, "step 4: %d members of translated instances, proved %d, given up %d, refuted %d" % (len(res), res.count(True), res.count(None), res.count(False)))
# steps 4+5 together, seen from outside: whatever holds in I-IV has a translation that holds
def allf(k, at): return list(at) if k == 0 else [(s, l, r) for s in ">&v~" for j in range(k) for l in allf(j, at) for r in allf(k - 1 - j, at)]
F = [f for k in range(4) for f in allf(k, "AB")]; G = filt(F, "AB", 4)
M = sorted({z for f in G for z in T(f, P)}, key=str); res = [provable(z) for z in M]
J(res.count(False) == 0 and res.count(True) > 100, "all %d formulas in the four signs up to 3 signs that pass the tables (of %d): %d different members, proved %d, given up %d, refuted %d" % (len(G), len(F), len(M), res.count(True), res.count(None), res.count(False)))
# the sharper claim
f0 = "f"; n = lambda X, P: i(*T(X, P), f0); res = []; Q = "ABf"
for X, Y in itertools.product(small[:7], repeat=2):
    res += [provable(i(*T(i(X, Y), Q), n(Y, Q), n(X, Q)))]
    res += [provable(i(i(*T(X, Q), n(X, Q)), n(X, Q))), provable(i(*T(X, Q), i(n(X, Q), f0)))]
v3 = i(i(i(A, f0), f0), A); peirce = i(i(i(A, B), A), A)
J(all(res) and provable(v3) is False and not filt([v3], ["A", "f"], 2) and not filt([peirce], "AB", 2),
  "V1, V2 in both forms translated: %d formulas proved; the translation of V3 and Peirce's formula refuted by two worlds" % len(res))
# page 22 r12.1
AX["IV3C"] = i(i(A, B), i(B, A), ("~", A, C))
aa = i(A, A); w = [i(A, A, A), i(i(A, A, A), aa), aa, i(aa, aa, ("~", A, C)), i(aa, ("~", A, C)), ("~", A, C), i(("~", A, C), A, C), i(A, C)]
J(lines_ok(w, I + ("IV1", "IV3C")) and not lines_ok(w, I + ("IV1", "IV3")) and not filt([i(A, C)], "AC", 1),
  "with A~C at page 22 r12.1 as transcribed A->C is derived in 8 lines: the statement needs the reading A~B")
print("%d of %d pass, %.0f s" % (num[1], num[0], time.time() - t0)); sys.exit(num[0] != num[1])
