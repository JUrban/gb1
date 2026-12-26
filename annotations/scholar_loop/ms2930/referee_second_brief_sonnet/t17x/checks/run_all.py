"""Referee's own checks. Independent of proof/checks/kernel.py (only J08 reads proof/checks/run_all.py).
Formulas: ('P',t) ('R',s,t) ('S',) ('N',F) ('I'|'C'|'D',F,G) ('A'|'E',v,F). Free a b d c; bound x y z w."""
import ast, itertools, os, random

FREE = "abdc"
BIN = "ICD"


def kids(F):
    if F[0] == "N": return [1]
    if F[0] in BIN: return [1, 2]
    if F[0] in "AE": return [2]
    return []


def letters(F):
    if F[0] in ("P", "R"): return set(F[1:])
    s = {F[1]} if F[0] in ("A", "E") else set()
    for i in kids(F): s |= letters(F[i])
    return s


def wf(F, inside=()):
    if F[0] in ("P", "R"): return all(t in FREE or t in inside for t in F[1:])
    if F[0] in ("A", "E"): return F[1] not in inside and wf(F[2], inside + (F[1],))
    return all(wf(F[i], inside) for i in kids(F))


def sub(F, s, t):
    if F[0] in ("P", "R"): return (F[0],) + tuple(t if q == s else q for q in F[1:])
    L = list(F)
    if F[0] in ("A", "E") and F[1] == s: L[1] = t
    for i in kids(F): L[i] = sub(F[i], s, t)
    return tuple(L)


def quants(F, p=()):
    if F[0] in ("A", "E"): yield p, F[1]
    for i in kids(F): yield from quants(F[i], p + (i,))


def ren(F, p, v, w):
    """rename the one quantifier at path p; w not in its scope; result a formula"""
    def go(G, p):
        if not p:
            assert G[0] in ("A", "E") and G[1] == v and w not in letters(G[2])
            return (G[0], w, sub(G[2], v, w))
        L = list(G); L[p[0]] = go(G[p[0]], p[1:]); return tuple(L)
    R = go(F, p); assert wf(R); return R


def ren_all(F, root, s, t):
    for p, v in list(quants(F)):
        if v == s and p[:len(root)] == root: F = ren(F, p, s, t)
    return F


def prove(A, B, u, v, ex):
    """the six steps of answer.md, each application checked here"""
    F = ("I", B, A) if ex else ("I", A, B)
    assert wf(F) and v not in letters(B)
    side, other = (1, 2) if ex else (2, 1)
    c = "c" if u != "a" and "a" in letters(F) else None
    if c:
        assert c not in letters(F); F = sub(F, "a", c); assert wf(F)
    if u != "a":
        assert "a" not in letters(F); F = sub(F, u, "a"); assert wf(F)
    had = v != "x" and "x" in letters(F[side])
    if had: F = ren_all(F, (side,), "x", v)
    Ba, Ant = F[side], F[other]
    assert "a" not in letters(Ant) and "x" not in letters(Ba)
    q = ("E" if ex else "A", "x", sub(Ba, "a", "x"))
    F = ("I", q, Ant) if ex else ("I", Ant, q); assert wf(F)
    if c: F = sub(F, c, "a"); assert wf(F)
    if v != "x":
        F = ren(F, (side,), "x", "w")
        F = ren_all(F, (side,), v, "x")
        F = ren(F, (side,), "w", v)
    q = ("E" if ex else "A", v, sub(B, u, v))
    want = ("I", q, A) if ex else ("I", A, q)
    return F == want and wf(want)


def forms(n, free, bnd, inside=()):
    """ALL formulas with exactly n operators, every connective and both quantifiers at every depth"""
    if n == 0:
        L = tuple(free) + inside
        yield ("S",)
        for s in L:
            yield ("P", s)
            for t in L: yield ("R", s, t)
        return
    for f in forms(n - 1, free, bnd, inside): yield ("N", f)
    for q in "AE":
        for v in bnd:
            if v not in inside:
                for f in forms(n - 1, free, bnd, inside + (v,)): yield (q, v, f)
    for i in range(n):
        R = list(forms(n - 1 - i, free, bnd, inside))
        for f in forms(i, free, bnd, inside):
            for g in R:
                for k in BIN: yield (k, f, g)


def out(n, ok, txt):
    print(f"J{n:02d} {'PASS' if ok else 'FAIL'} {txt}", flush=True)


AS = [("S",), ("P", "a"), ("P", "d"), ("A", "x", ("R", "x", "a")), ("E", "y", ("R", "a", "y")),
      ("A", "y", ("E", "x", ("R", "x", "y")))]
# J01 the steps, b and y, exhaustive
ok, n, nx = True, 0, 0
for k in (0, 1, 2):
    for B in forms(k, "ab", "xz"):
        for A in AS:
            for ex in (False, True):
                ok &= prove(A, B, "b", "y", ex); n += 1; nx += "x" in letters(B)
out(1, ok, f"the six steps, all B(b) with up to 2 operators (all connectives, A/E at every depth), 6 A, both schemata: {n} derivations, {nx} with x in B")


# J02 random deep, all cases of u and v
def gen(r, d, free, bnd, inside=()):
    x = r.random()
    L = tuple(free) + inside * 2
    if d == 0 or x < .12: return ("R", r.choice(L), r.choice(L)) if r.random() < .7 else ("P", r.choice(L))
    if x < .55:
        o = [v for v in bnd if v not in inside]
        if o:
            v = r.choice(o); return (r.choice("AE"), v, gen(r, d - 1, free, bnd, inside + (v,)))
    if x < .62: return ("N", gen(r, d - 1, free, bnd, inside))
    return (r.choice(BIN), gen(r, d - 1, free, bnd, inside), gen(r, d - 1, free, bnd, inside))


r = random.Random(2026); ok, n = True, 0
for u, v in itertools.product("ab", "xy"):
    for _ in range(1500):
        A = gen(r, 4, [t for t in "abd" if t != u], "xyz")
        B = gen(r, 5, "abd", [t for t in "xyzw" if t != v and t != "w"])
        ok &= prove(A, B, u, v, r.random() < .5); n += 1
out(2, ok, f"the six steps on {n} random deep pairs, the four cases u in a,b and v in x,y")

# J03 Lemma 2, exhaustive, every order
ok, n = True, 0
for k in (1, 2, 3):
    for F in forms(k, "a" if k == 3 else "ab", "xz"):
        ps = [p for p, v in quants(F) if v == "x"]
        if not ps: continue
        for o in itertools.permutations(ps):
            G = F
            for p in o: G = ren(G, p, "x", "y")
            ok &= G == sub(F, "x", "y"); n += 1
out(3, ok, f"Lemma 2: all F with up to 3 operators and no y, every order of the x-quantifiers: {n} sequences legal, give F[x->y]")

# J04 Lemma 1
ok, n = True, 0
for k in (0, 1, 2):
    for F in forms(k, "abd", "xy"):
        for s, t in itertools.permutations("abd", 2):
            G = sub(F, s, t); ok &= wf(G) and [q for q in quants(G)] == [q for q in quants(F)]; n += 1
out(4, ok, f"Lemma 1: {n} free-for-free substitutions keep formulas and bound letters")

# J05-J07 the statement itself in finite domains (per model: premise true for all letters => conclusion true)
MODELS = []
for size in (1, 2):
    D = range(size)
    pairs = list(itertools.product(D, D))
    for S in (0, 1):
        for P in itertools.product((0, 1), repeat=size):
            for Rv in itertools.product((0, 1), repeat=len(pairs)):
                MODELS.append((D, S, P, dict(zip(pairs, Rv))))


def ev(F, M, e):
    k = F[0]
    if k == "S": return M[1]
    if k == "P": return M[2][e[F[1]]]
    if k == "R": return M[3][(e[F[1]], e[F[2]])]
    if k == "N": return not ev(F[1], M, e)
    if k == "I": return (not ev(F[1], M, e)) or ev(F[2], M, e)
    if k == "C": return ev(F[1], M, e) and ev(F[2], M, e)
    if k == "D": return ev(F[1], M, e) or ev(F[2], M, e)
    g = (ev(F[2], M, {**e, F[1]: d}) for d in M[0])
    return all(g) if k == "A" else any(g)


def valid(F, M):
    L = sorted(letters(F) & set(FREE))
    return all(ev(F, M, dict(zip(L, c))) for c in itertools.product(M[0], repeat=len(L)))


def preserved(A, B, ex, models):
    q = ("E" if ex else "A", "y", sub(B, "b", "y"))
    P = ("I", B, A) if ex else ("I", A, B)
    C = ("I", q, A) if ex else ("I", A, q)
    assert wf(C)
    return all(valid(C, M) for M in models if valid(P, M))


Bs = [B for k in (0, 1) for B in forms(k, "ab", "x")]
random.Random(5).shuffle(Bs)
ok, n = True, 0
for B in Bs[:120]:
    for A in AS[:4]:
        for ex in (False, True): ok &= preserved(A, B, ex, MODELS); n += 1
out(5, ok, f"statement in all {len(MODELS)} models with 1 or 2 individuals: {n} sampled instances keep truth")
bad1 = not preserved(("P", "b"), ("P", "b"), False, MODELS)
bad2 = not preserved(("P", "b"), ("P", "b"), True, MODELS)
out(6, bad1 and bad2, "control: with b also in A the conclusion fails in a small model (both quantifiers)")
B = ("R", "b", "a")
q = ("A", "x", ("R", "x", "x"))
P, C = ("I", ("R", "a", "a"), ("R", "a", "a")), ("I", ("R", "a", "a"), q)
out(7, any(valid(P, M) and not valid(C, M) for M in MODELS), "control: step 1 left out (a and b merged, then schema) gives a result false in a small model")

# J08 what K03 of the first reader really enumerates
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "proof", "checks", "run_all.py")).read()
node = next(x for x in ast.parse(src).body if isinstance(x, ast.FunctionDef) and x.name == "forms")
env = {"AT": lambda P, *t: ("at", P, t), "QUANT": ("all", "ex")}
exec(compile(ast.Module([node], []), "forms", "exec"), env)


def seen(F, inside, acc):
    if F[0] == "at": return
    if F[0] in ("all", "ex"):
        if inside: acc.add("inner " + F[0])
        seen(F[2], inside + 1, acc)
    else:
        acc.add(F[0])
        for G in F[1:]: seen(G, inside, acc)


acc = set()
for q, k in ((0, 0), (1, 0), (2, 0), (0, 1), (1, 1)):
    for F in env["forms"](q, k, (), ("a", "b"), ("x", "z")): seen(F, 0, acc)
out(8, "inner all" not in acc and not {"imp", "and"} & acc,
    f"K03 is not 'every B(b)' within its bounds: it has only {sorted(acc)} (no inner universal, no ->, no &)")
