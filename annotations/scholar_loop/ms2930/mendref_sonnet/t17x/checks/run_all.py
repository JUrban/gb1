"""Referee's own checks. No code of the first reader is used.
Formulas: ('p',name,args) ('n',F) ('b',op,F,G) ('q','A'|'E',v,F). Free and bound letters are different sorts."""
import itertools, random, sys, time

FREE = "abcde"
BND = "xyzwt"
T0 = time.time()
bad = 0


def J(n, ok, txt):
    global bad
    bad += not ok
    print(f"J{n:02d} {'PASS' if ok else 'FAIL'} {txt}", flush=True)


def wf(F, s=()):
    k = F[0]
    if k == "p": return all(t in FREE or t in s for t in F[2])
    if k == "n": return wf(F[1], s)
    if k == "b": return wf(F[2], s) and wf(F[3], s)
    return F[2] not in s and F[2] in BND and wf(F[3], s + (F[2],))


def lets(F):
    k = F[0]
    if k == "p": return set(F[2])
    if k == "n": return lets(F[1])
    if k == "b": return lets(F[2]) | lets(F[3])
    return {F[2]} | lets(F[3])


def sw(F, s, t):
    k = F[0]
    if k == "p": return ("p", F[1], tuple(t if z == s else z for z in F[2]))
    if k == "n": return ("n", sw(F[1], s, t))
    if k == "b": return ("b", F[1], sw(F[2], s, t), sw(F[3], s, t))
    return ("q", F[1], t if F[2] == s else F[2], sw(F[3], s, t))


def quants(F, p=()):
    """positions of the quantifiers, outer before inner"""
    k = F[0]
    if k == "p": return []
    if k == "n": return quants(F[1], p + (1,))
    if k == "b": return quants(F[2], p + (2,)) + quants(F[3], p + (3,))
    return [p] + quants(F[3], p + (3,))


def get(F, p):
    for i in p: F = F[i]
    return F


def put(F, p, G):
    if not p: return G
    return F[:p[0]] + (put(F[p[0]], p[1:], G),) + F[p[0] + 1:]


def ren(F, p, w):
    S = get(F, p)
    assert S[0] == "q" and w in BND and w not in lets(S[3]), "renaming: collision"
    G = put(F, p, ("q", S[1], w, sw(S[3], S[2], w)))
    assert wf(G), "renaming: no formula"
    return G


def subst(F, s, t):
    assert s in FREE and t in FREE
    G = sw(F, s, t); assert wf(G), "substitution: no formula"
    return G


def schema(F, dual):
    assert F[0] == "b" and F[1] == ">"
    Ba, A = (F[2], F[3]) if dual else (F[3], F[2])
    assert "a" not in lets(A), "a outside the argument place"
    assert "x" not in lets(Ba), "x in B(a)"
    Q = ("q", "E" if dual else "A", "x", sw(Ba, "a", "x"))
    G = ("b", ">", Q, A) if dual else ("b", ">", A, Q)
    assert wf(G)
    return G


def rename_every(F, root, s, t):
    n = 0
    for p in quants(get(F, root)):
        if get(F, root + p)[2] == s:
            F = ren(F, root + p, t); n += 1
    return F, n


def derive(A, B, u, v, dual):
    """premise A->B(u) (dual B(u)->A), end A->(v)B(v); the answer's steps 1-6 with the skips it names"""
    F = ("b", ">", B, A) if dual else ("b", ">", A, B)
    side = (2,) if dual else (3,)
    c = None
    if u != "a" and "a" in lets(F):
        c = next(z for z in FREE if z not in lets(F) | {u, "a"}); F = subst(F, "a", c)
    if u != "a": F = subst(F, u, "a")
    if v != "x": F, _ = rename_every(F, side, "x", v)
    F = schema(F, dual)
    if c: F = subst(F, c, "a")
    if v != "x":
        z = next(z for z in BND if z not in lets(F) | {"x", v})
        F = ren(F, side, z)
        F, _ = rename_every(F, side, v, "x")
        F = ren(F, side, v)
    return F


def goal(A, B, u, v, dual):
    M = ("q", "E" if dual else "A", v, sw(B, u, v))
    return ("b", ">", M, A) if dual else ("b", ">", A, M)


def forms(q, k, s, free, bnd):
    """all formulas with q quantifiers and k connectives (~, or, and, ->), bound letters in scope s"""
    if q == 0 and k == 0:
        L = free + s
        for t in L: yield ("p", "P", (t,))
        for t in L:
            for r in L: yield ("p", "R", (t, r))
    if q:
        for v in bnd:
            if v not in s:
                for Q in "AE":
                    for f in forms(q - 1, k, s + (v,), free, bnd): yield ("q", Q, v, f)
    if k:
        for f in forms(q, k - 1, s, free, bnd): yield ("n", f)
        for i in range(q + 1):
            for j in range(k):
                R = list(forms(q - i, k - 1 - j, s, free, bnd))
                for f in forms(i, j, s, free, bnd):
                    for o in "|&>":
                        for g in R: yield ("b", o, f, g)


P = lambda *t: ("p", "P", t)
R = lambda s, t: ("p", "R", (s, t))
S = ("p", "S", ())
q = lambda Q, v, F: ("q", Q, v, F)
AS = [S, P("a"), P("c"), R("a", "c"), q("A", "x", R("x", "a")), q("E", "y", R("a", "y")),
      q("A", "x", q("E", "y", R("x", "y"))), ("b", "&", q("A", "y", P("y")), q("E", "x", R("x", "c")))]

# J01 derivation, exhaustive for small B, every (u,v) of a sample of letters
cnt = 0; ok = True; bounds = ((0, 0), (1, 0), (0, 1), (2, 0))
for u, v in (("b", "y"), ("a", "y"), ("b", "x"), ("d", "z")):
    free = tuple(dict.fromkeys(("a", u))); bnd = tuple(z for z in "xyzw" if z != v)[:2]
    if "x" not in bnd: bnd = ("x",) + bnd[:1] if v != "x" else bnd
    for qk in bounds:
        for B in forms(*qk, (), free, bnd):
            if u not in lets(B): continue
            for A in AS:
                if u in lets(A): continue
                for dual in (False, True):
                    ok &= derive(A, B, u, v, dual) == goal(A, B, u, v, dual); cnt += 1
J(1, ok, f"derivation accepted and ends in the goal: {cnt} cases, B exhaustive up to (quantifiers,connectives)=(0,1),(2,0), eight A, (u,v)=(b,y),(a,y),(b,x),(d,z)")

# J02 derivation on B with one quantifier and one connective, sampled deeper ones
rng = random.Random(5)


def gen(d, free, bnd, s=()):
    x = rng.random()
    if d == 0 or x < .15:
        L = free + s + s
        return R(rng.choice(L), rng.choice(L)) if rng.random() < .65 else P(rng.choice(L))
    if x < .5:
        o = [z for z in bnd if z not in s]
        if o:
            v = rng.choice(o); return q(rng.choice("AE"), v, gen(d - 1, free, bnd, s + (v,)))
    if x < .6: return ("n", gen(d - 1, free, bnd, s))
    return ("b", rng.choice("|&>"), gen(d - 1, free, bnd, s), gen(d - 1, free, bnd, s))


cnt = 0; ok = True
one = [B for B in forms(1, 1, (), ("a", "b"), ("x", "z")) if "b" in lets(B)]
for B in one:
    for A in (P("a"), q("A", "y", R("y", "c"))):
        for dual in (False, True):
            ok &= derive(A, B, "b", "y", dual) == goal(A, B, "b", "y", dual); cnt += 1
for _ in range(4000):
    u, v = rng.choice("abcd"), rng.choice(BND)
    A = gen(4, tuple(z for z in FREE if z != u), tuple(BND))
    B = gen(5, tuple(dict.fromkeys(("a", "c", u))), tuple(z for z in BND if z != v)[:3])
    for dual in (False, True):
        try:
            ok &= derive(A, B, u, v, dual) == goal(A, B, u, v, dual); cnt += 1
        except StopIteration:
            pass
J(2, ok, f"the same on all B with one quantifier and one connective ({len(one)}) and 4000 random pairs with any u in abcd, v in xyzwt: {cnt} cases")

# J03 semantics: in every structure on 2 things where the premise holds for all values, the conclusion does


def ev(F, env, I):
    k = F[0]
    if k == "p":
        if F[1] == "S": return I[2]
        if F[1] == "P": return I[0][env[F[2][0]]]
        return I[1][2 * env[F[2][0]] + env[F[2][1]]]
    if k == "n": return not ev(F[1], env, I)
    if k == "b":
        x = ev(F[2], env, I)
        if F[1] == "|": return x or ev(F[3], env, I)
        if F[1] == "&": return x and ev(F[3], env, I)
        return (not x) or ev(F[3], env, I)
    g = (ev(F[3], {**env, F[2]: d}, I) for d in (0, 1))
    return all(g) if F[1] == "A" else any(g)


INT = [(p, r, s) for p in itertools.product((0, 1), repeat=2) for r in itertools.product((0, 1), repeat=4) for s in (0, 1)]


def holds(F, I):
    L = sorted(z for z in lets(F) if z in FREE)
    return all(ev(F, dict(zip(L, t)), I) for t in itertools.product((0, 1), repeat=len(L)))


ok = True; used = 0; pairs = 0
small = [B for qk in ((0, 0), (1, 0), (0, 1)) for B in forms(*qk, (), ("a", "b"), ("x", "z")) if "b" in lets(B)]
for B in rng.sample(small, min(150, len(small))):
    for A in AS[:6]:
        for dual in (False, True):
            prem = ("b", ">", B, A) if dual else ("b", ">", A, B)
            g = goal(A, B, "b", "y", dual); pairs += 1
            for I in INT[::3]:
                if holds(prem, I):
                    used += 1; ok &= bool(holds(g, I))
J(3, ok and used > 0, f"soundness in structures of 2 things (every third of {len(INT)}): {pairs} rule instances, {used} structures satisfying the premise, conclusion holds in all")

# J04 Lemma 1: any free letter for any free letter gives a formula with the same quantifiers
cnt = 0; ok = True
for qk in ((0, 0), (1, 0), (2, 0), (0, 1), (1, 1)):
    for F in forms(*qk, (), ("a", "b"), ("x", "y")):
        for s, t in (("a", "b"), ("b", "c"), ("a", "a")):
            G = sw(F, s, t); ok &= wf(G) and [get(F, p)[2] for p in quants(F)] == [get(G, p)[2] for p in quants(G)]; cnt += 1
J(4, ok, f"Lemma 1 on all formulas up to (2,0),(1,1): {cnt} substitutions")

# J05 Lemma 2: y not in F; renaming x->y one quantifier at a time, every order, gives F[y for x]; also back
cnt = 0; ok = True


def lemma2(F):
    global cnt, ok
    ps = [p for p in quants(F) if get(F, p)[2] == "x"]
    for o in itertools.permutations(ps):
        G = F
        for p in o: G = ren(G, p, "y")
        ok &= G == sw(F, "x", "y") and "x" not in lets(G)
        for p in o: G = ren(G, p, "x")
        ok &= G == F; cnt += 1


for qk in ((1, 0), (2, 0), (1, 1)):
    for F in forms(*qk, (), ("a",), ("x", "z")): lemma2(F)
for _ in range(3000):
    F = gen(5, ("a", "b"), ("x", "z", "w"))
    if sum(get(F, p)[2] == "x" for p in quants(F)) <= 5: lemma2(F)
J(5, ok, f"Lemma 2 exhaustive to (2,0),(1,1) and random to depth 5: {cnt} orders, there and back")

# J06 necessity of the hypotheses: a structure where the premise holds and the forced conclusion fails


def refutes(prem, concl):
    return any(holds(prem, I) and not holds(concl, I) for I in INT)


taut = lambda F: ("b", "|", F, ("n", F))
ex1 = refutes(("b", ">", P("b"), P("b")), ("b", ">", P("b"), q("A", "y", P("y"))))
ex2 = refutes(("b", ">", taut(S), ("b", ">", R("b", "b"), R("b", "b"))), ("b", ">", taut(S), q("A", "y", ("b", ">", R("b", "b"), R("y", "b")))))
ex3 = not wf(q("A", "y", q("E", "y", R("y", "y"))))
J(6, ex1 and ex2 and ex3, "b also in A, b elsewhere in B: conclusion refuted although premise holds; y bound in B(b): no formula")

# J07 the claim 'without renaming the theorem fails': EVERY rule of page 63, axioms and formula substitution included,
# commutes with reading each (y)F as false


def drop(F):
    k = F[0]
    if k == "p": return F
    if k == "n": return ("n", drop(F[1]))
    if k == "b": return ("b", F[1], drop(F[2]), drop(F[3]))
    if F[1] == "A" and F[2] == "y": return ("n", taut(S))
    return ("q", F[1], F[2], drop(F[3]))


def fsub(F, H):
    """formula variable P(.) replaced by H(.), H using the neutral letter e"""
    k = F[0]
    if k == "p": return sw(H, "e", F[2][0]) if F[1] == "P" else F
    if k == "n": return ("n", fsub(F[1], H))
    if k == "b": return ("b", F[1], fsub(F[2], H), fsub(F[3], H))
    return ("q", F[1], F[2], fsub(F[3], H))


ok = True; cnt = 0
for _ in range(4000):
    Phi = gen(4, ("a", "b"), ("x", "y"))
    H = gen(3, ("e", "d"), ("z", "w", "t"))
    if rng.random() < .5: H = sw(H, "z", "y")
    G = fsub(Phi, H)
    if not wf(G): continue
    cnt += 1
    ok &= drop(G) == fsub(drop(Phi), drop(H)) and drop(sw(Phi, "a", "c")) == sw(drop(Phi), "a", "c")
ax = [("b", ">", q("A", "x", P("x")), P("a")), ("b", ">", P("a"), q("E", "x", P("x")))]
ok &= all(drop(F) == F for F in ax)
T = taut(P("d")); Tb = taut(P("b"))
g = goal(T, Tb, "b", "y", False)
ok &= all(holds(drop(("b", ">", T, Tb)), I) for I in INT) and not all(holds(drop(g), I) for I in INT)
J(7, ok, f"reading (y)F as false commutes with formula substitution ({cnt} samples) and free substitution, leaves both axioms of 63 r07 unchanged, and refutes the conclusion")

print(f"# {time.time() - T0:.0f}s, failures: {bad}")
sys.exit(bad > 0)
