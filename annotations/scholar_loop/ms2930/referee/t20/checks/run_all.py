"""Referee's own checks. Own formulas (NAMED bound variables, so renaming is a real step), own rules, own truth tables."""
import itertools as I
bad = 0; num = 0
def J(ok, s):
    global bad, num
    num += 1; bad += not ok; print(f"J{num:02d} {'PASS' if ok else 'FAIL'} {s}")
imp = lambda a, b: ("imp", a, b)
con = lambda a, b: ("and", a, b)
neg = lambda a: ("not", a)
Q = ("all", "ex")
class No(Exception): pass
def need(c, w="rule"):
    if not c: raise No(w)
def names(f):                                     # every name occurring, bound or free
    if f[0] == "at": return set(f[1:])
    if f[0] in Q: return {f[1]} | names(f[2])
    return set().union(*map(names, f[1:]))
def free(f):
    if f[0] == "at": return set(f[1:])
    if f[0] in Q: return free(f[2]) - {f[1]}
    return set().union(*map(free, f[1:]))
def ren(f, v, w):                                 # blind exchange of the name v for w
    if f[0] == "at": return ("at",) + tuple(w if t == v else t for t in f[1:])
    if f[0] in Q: return (f[0], f[1], ren(f[2], v, w)) if f[1] != v else f
    return (f[0],) + tuple(ren(g, v, w) for g in f[1:])
def atoms(f): return {f} if f[0] in ("at",) + Q else set().union(*map(atoms, f[1:]))
def tv(f, v):
    if f in v: return v[f]
    if f[0] == "not": return not tv(f[1], v)
    if f[0] == "and": return tv(f[1], v) and tv(f[2], v)
    return not tv(f[1], v) or tv(f[2], v)
def taut(f):
    A = sorted(atoms(f), key=repr)
    return all(tv(f, dict(zip(A, b))) for b in I.product((0, 1), repeat=len(A)))
def by(g, *fs):                                   # g from the lines fs by an identical formula and detachments
    h = g
    for f in reversed(fs): h = imp(f, h)
    need(taut(h), "not identical"); return g
# ---- the rules (pages 63, 64, 114), with their provisos
def bindr(q, f, v, w):                            # all: U -> V(v) / U -> (w)V(w);   ex: V(v) -> U / (Ew)V(w) -> U
    need(f[0] == "imp"); l, r = f[1:]
    need(v not in free(l if q == "all" else r), "proviso"); body = r if q == "all" else l
    need(w not in names(body), "name")
    n = (q, w, ren(body, v, w)); return imp(l, n) if q == "all" else imp(n, r)
def unbind(q, f, t):                              # page 114, backwards
    need(f[0] == "imp"); l, r = f[1:]; body = r if q == "all" else l
    need(body[0] == q and body[1] in "XYZ"); g = ren(body[2], body[1], t)
    return imp(l, g) if q == "all" else imp(g, r)
def subt(f, v, t): need(v in "abc" and t in "abc"); return ren(f, v, t)
def subf(f, V, body):                             # body: a formula with the neutral argument '*'
    if f[0] == "at":
        return ren(body, "*", f[2]) if f[1] == V else f
    if f[0] in Q:                                 # a sign may not stand over a place filled with its own variable
        if V not in free(f): return f
        need(f[1] not in names(body), "capture"); return (f[0], f[1], subf(f[2], V, body))
    return (f[0],) + tuple(subf(g, V, body) for g in f[1:])
def subF(f, V, body):
    def cap(g):                                   # an argument must not be caught by a sign inside body
        if g[0] == "at": return g[1] == V and g[2] in names(body) - free(body)
        return cap(g[2]) if g[0] in Q else any(map(cap, g[1:]))
    need(not cap(f), "capture"); return subf(f, V, body)
def rename(f, path, w):
    if not path: need(f[0] in Q and w not in names(f)); return (f[0], w, ren(f[2], f[1], w))
    k = path[0]; return f[:k] + (rename(f[k], path[1:], w),) + f[k+1:]
def signs(f, p=()):
    if f[0] in Q: yield p
    if f[0] != "at":
        for k in range(2 if f[0] in Q else 1, len(f)): yield from signs(f[k], p + (k,))
# ---- truth, second order, one-place predicates
def ev(f, n, m):
    k = f[0]
    if k == "at": return m[f[1]] >> m[f[2]] & 1
    if k == "not": return not ev(f[1], n, m)
    if k == "and": return ev(f[1], n, m) and ev(f[2], n, m)
    if k == "imp": return not ev(f[1], n, m) or ev(f[2], n, m)
    return (all if k == "all" else any)(ev(f[2], n, {**m, f[1]: d}) for d in range(2**n if f[1].isupper() else n))
def valid(f, N=2):
    V = sorted(free(f))
    return all(ev(f, n, dict(zip(V, d))) for n in range(1, N+1)
               for d in I.product(*[range(2**n if v.isupper() else n) for v in V]))
# ---- J01: the statement itself, complete for the propositional formulas in A, B
R = range(16); fn = lambda t, a, b: t >> (2*a+b) & 1
def reach(t):                                     # all that substitution and the propositional calculus give from t: the meet of all instances
    m = 15
    for p, q in I.product(R, R): m &= sum(fn(t, fn(p, a, b), fn(q, a, b)) << (2*a+b) for a in (0, 1) for b in (0, 1))
    return m
rc = [reach(t) for t in R]
J(all(((rc[s] & ~t & 15) == 0 and (rc[t] & ~s & 15) == 0) == ((s == 15) == (t == 15)) for s in R for t in R),
  "statement, all 256 pairs of truth functions of A, B: derivable from each other (by all 256 substitutions) iff the closures (X)(Y).. have the same truth value")
# ---- the pool of formulas
at = lambda P, t: ("at", P, t)
base = [at("A", "a"), at("A", "b"), at("B", "a")]
one = base + [neg(at("A", "a"))] + [o(p, q) for o in (con, imp) for p in base for q in base]
def close1(f, v, w, q): return (q, w, ren(f, v, w))
qs = [close1(f, v, w, q) for f in one for v, w in (("a", "x"), ("A", "X")) for q in Q if v in free(f)]
pool = one + qs + [imp(p, q) for p in base for q in qs] + [imp(q, p) for p in base for q in qs]
closed = [("all", "X", ("all", "x", at("X", "x"))), ("all", "X", ("ex", "x", at("X", "x"))), ("ex", "X", ("all", "x", at("X", "x"))),
          ("all", "x", ("ex", "X", neg(at("X", "x")))), ("all", "X", ("all", "x", imp(at("X", "x"), ("all", "Y", at("Y", "x"))))),
          ("all", "X", ("all", "x", ("all", "y", imp(at("X", "x"), at("X", "y")))))]
bodies = [at("B", "*"), at("A", "b"), neg(at("A", "*")), ("all", "x", at("A", "x")), ("all", "y", imp(at("A", "y"), at("B", "*"))), ("ex", "X", at("X", "*"))]
def moves(f):
    """every application of a one-line rule to f: (rule, conclusion, the rule as a function)"""
    c = [("subt", lambda g, v=v, t=t: subt(g, v, t)) for v in "ab" for t in "abc"]
    c += [("subF", lambda g, V=V, b=b: subF(g, V, b)) for V in "AB" for b in bodies]
    c += [(q, lambda g, q=q, v=v, w=w: bindr(q, g, v, w)) for q in Q for v in "abAB" for w in ("XY" if v.isupper() else "xy")]
    c += [("un" + q, lambda g, q=q, t=t: unbind(q, g, t)) for q in Q for t in "ABC"]
    for name, r in c:
        try: yield name, r(f), r
        except No: pass
def lifted(P, f, name, g, r):
    """P -> g out of P -> f, as cases 4-7 of answer.md say; the rule r is applied anew, with its proviso"""
    h = imp(P, f)
    if name[:3] == "sub": need(r(h) == imp(P, g), "P is changed"); return
    l, rr = f[1:]
    if name.endswith("all"): k = r(by(imp(con(P, l), rr), h))
    else: k = r(by(imp(l, imp(P, rr)), h))
    by(imp(P, g), k)
from collections import Counter
cnt = Counter(); fail = Counter(); firsts = [(f, *m) for f in pool for m in moves(f)]
for P in closed:
    for f, name, g, r in firsts:
        cnt[name] += 1
        try: lifted(P, f, name, g, r)
        except No: fail[name] += 1
J(not fail and min(cnt.values()) > 50 and len(cnt) == 6, f"cases 4-7, all one-line steps on {len(pool)} formulas, {len(closed)} closed P: " + " ".join(f"{k}:{v}" for k, v in sorted(cnt.items())))
fail = Counter(); wrong = Counter()
for P in (at("A", "a"), ("all", "x", at("A", "x")), ("ex", "X", at("X", "a"))):
    for f, name, g, r in firsts:
        try: lifted(P, f, name, g, r)
        except No:
            fail[name] += 1
            if wrong[name] < 1 and valid(imp(P, f)) and not valid(imp(P, g)): wrong[name] += 1
J(set(fail) == {"subt", "subF", "all", "ex"} and set(wrong) == set(fail),
  "control, open P: exactly substitution and the two binding schemata break, and each gives a false P -> G from a true one: " + " ".join(f"{k}:{v}" for k, v in sorted(fail.items())))
n = m = 0; ok = True
for P in closed:
    for f, name, g, r in firsts[::3]:
        if valid(imp(P, f)): n += 1; ok &= valid(imp(P, g))
J(ok and n > 1000, f"the same by truth in 1 and 2 things, {n} steps with P -> F true: P -> G true")
# cases 1-3 as schemata in opaque parts
p, u, g = at("P", "a"), at("U", "a"), at("G", "a")
J(taut(imp(g, imp(p, g))) and taut(imp(p, p)) and taut(imp(imp(p, u), imp(imp(p, imp(u, g)), imp(p, g)))) and
  not taut(imp(imp(p, imp(u, g)), imp(p, g))), "cases 1-3 identical in P, U, G; without P -> U case 3 fails")
# case 8 with named variables
k = clash = 0; ok = True
for P in closed:
    for f in pool + closed:
        for path in signs(f):
            for w in "xyzXYZ":
                try: h = rename(f, path, w)
                except No: continue
                s = f
                for i in path: s = s[i]
                if s[1].isupper() != w.isupper(): continue
                k += 1; clash += w in names(P); ok &= rename(imp(P, f), (2,) + path, w) == imp(P, h)
J(ok and clash > 200, f"case 8 (untested by the first reader): {k} renamings carried out in the part G of P -> G, {clash} of them to a name that P binds; no clash arises")
# dropping and binding, every order of the prefix
T = imp(at("D", "d"), at("D", "d")); k = 0; ok = True
def drop(f, t):
    if f[1].isupper(): return by(unbind("all", by(imp(T, f), f), t)[2], unbind("all", imp(T, f), t))
    body = ren(f[2], f[1], "*")                   # in (x)A(x) -> A(e), e new: body for A, then t for e
    ax = imp(("all", f[1], at("A", f[1])), at("A", "e")); i = ren(subF(ax, "A", body), "e", t)
    need(i[1] == f); return by(i[2], i, f)
for f in one + [con(at("A", "a"), con(at("B", "b"), at("C", "a")))]:
    V = sorted(free(f))
    for o in I.permutations(V):
        c = f; mp = dict(zip([v for v in V if v.islower()], "xy")) | dict(zip([v for v in V if v.isupper()], "XYZ"))
        for v in o: c = by(bindr("all", imp(T, c), v, mp[v])[2], bindr("all", by(imp(T, c), c), v, mp[v]))
        ok &= not free(c); d = c
        for v in reversed(o): d = drop(d, v)
        ok &= d == f; k += 1
J(ok, f"theorem, binding to cl and dropping back: {k} prefixes in every order return the formula")
# every step keeps the closures: cl F -> cl G in 1, 2, 3 things
def cl(f):
    for v, w in zip(sorted(free(f)), "uvwst"): f = ("all", w if v.islower() else w.upper(), ren(f, v, w if v.islower() else w.upper()))
    return f
S = {(f, g) for f, _, g, _ in firsts}; S = sorted(S, key=repr)[::4]; ok = all(valid(imp(cl(f), cl(g)), 3) for f, g in S)
one2 = [(at("A", "a"), con(at("A", "a"), at("B", "b"))), (at("A", "a"), neg(at("A", "a"))), (imp(at("A", "a"), ("all", "x", at("A", "x"))), imp(at("A", "a"), at("A", "b")))]
ok2 = all(valid(imp(cl(f), cl(g)), 3) and valid(imp(cl(g), cl(f)), 3) and not (valid(imp(f, g)) and valid(imp(g, f))) for f, g in one2)
J(ok and ok2, f"(=>) by truth in 1-3 things: {len(S)} derivation steps F / G have cl F -> cl G true; 3 deductively equal pairs, not equivalent open, equivalent closed")
print(f"{num-bad} of {num} pass"); raise SystemExit(bool(bad))
