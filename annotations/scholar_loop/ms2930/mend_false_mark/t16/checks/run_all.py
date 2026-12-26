import itertools, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from calculus import *
n = 0
def K(ok, text):
    global n; n += 1; print(f"K{n:02d} {'PASS' if ok else 'FAIL'} {text}")
V = lambda s: ("var", s)
def layer(fs, qs=()):
    return list(dict.fromkeys(fs + [("not", f) for f in fs] + [(o, f, g) for o in BIN for f in fs for g in fs]
                + [(q, x, put(f, {a: x})) for q in Q for a, x in qs for f in fs if x not in letters(f)]))
def rand(r, d, atoms, free, bound):
    """random context; under a quantifier the new bound letter becomes available to the atoms"""
    if d == 0 or r.random() < .1: return atoms(r, free)
    k = r.choice(("not", "and", "or", "imp", "iff") + (("all", "ex") * 2 if bound else ()))
    if k == "not": return (k, rand(r, d - 1, atoms, free, bound))
    if k in Q: return (k, bound[0], rand(r, d - 1, atoms, free + [bound[0]] * 2, bound[1:]))
    # the second member one layer shorter now and then, to keep the size bounded
    return (k, rand(r, d - 1, atoms, free, bound), rand(r, max(0, d - r.choice((1, 3))), atoms, free, bound))
def depth(f): return 0 if f[0] in ("var", "pred") else 1 + max(depth(g) for g in f[1:] if isinstance(g, tuple))

# --- truth functions (p. 65)
K(all(logic.taut(s) for s in S.values()), f"the {len(S)} identical formulas used are identical (truth tables)")
tabs = list(itertools.product((0, 1), repeat=4))
K(all(t[2*x+u] == t[2*y+v] for t in tabs for x, y, u, v in itertools.product((0, 1), repeat=4) if x == y and u == v),
  "induction step for each of the 16 two-place truth functions: equal values in, equal values out")
un = [(0, 0), (1, 1), (0, 1), (1, 0)]
K(all((t[2*f[0]+g[0]], t[2*f[1]+g[1]]) in un for t in tabs for f in un for g in un) and all(f[x] == f[y] for f in un for x in (0,1) for y in (0,1) if x == y),
  "for fixed other letters a context is one of 4 functions of the value put in; the 4 are closed under all connectives")

# --- derivations, propositional contexts
A, B = V("A"), V("B")
c2 = layer(layer([V("H"), V("C")])); res = [derive(c, A, B) for c in c2 if has(c)]
K(all(r[0] is True for r in res), f"propositional: derivation checked for all {len(res)} contexts in H, C up to depth 2, at most {max(len(r[1]) for r in res)} lines")
c1 = layer([V("H"), V("C"), V("D")]); res = [derive(c, A, B) for o in c1[3:] for c in (("not", o), ("imp", o, V("H")), ("iff", V("H"), ("not", o))) if has(c)]
K(all(r[0] is True for r in res), f"propositional: {len(res)} further contexts with two side letters")
r = random.Random(65); at = lambda r, f: V(r.choice("HHCDE")); done = []
while len(done) < 150:
    c = rand(r, 7, at, [], [])
    if has(c) and depth(c) >= 5: done.append((depth(c), derive(c, A, B)))
K(all(d[1][0] is True for d in done), f"propositional: 150 random contexts of depth 5 to {max(d[0] for d in done)}")

# --- derivations, contexts with quantifiers
pr = lambda s: P(s)
A1, B1 = pr("A(a)"), pr("B(a)")
base = [pr("H(a)"), pr("H(b)"), pr("Q(a,b)")]
l1 = layer(base, (("a", "x"), ("b", "y"))); l2 = [(q, x, put(f, {a: x})) for q in Q for a, x in (("a", "x"), ("b", "y")) for f in l1 if x not in letters(f)]
l2 += [("not", f) for f in l1] + [(o, f, g) for o in BIN for f in l1 for g in base]
l3 = [(q, x, put(f, {a: x})) for q in Q for a, x in (("a", "x"), ("b", "y")) for f in l2 if x not in letters(f)]
cs = [c for c in dict.fromkeys(l1 + l2 + l3) if has(c)]; res = [derive(c, A1, B1, ("a",)) for c in cs]
K(all(x[0] is True for x in res), f"quantifiers: derivation checked for {len(res)} contexts up to depth 3, H with one argument")
A2, B2 = pr("A(a,b)"), pr("B(a,b)"); at2 = lambda r, f: ("pred", r.choice("HHQ"), (r.choice(f), r.choice(f))); done = []
r = random.Random(71)
while len(done) < 150:
    c = rand(r, 7, at2, ["a", "b", "c"], ["x", "y", "z", "u"])
    if has(c) and depth(c) >= 5: done.append((depth(c), derive(c, A2, B2, ("a", "b"))))
K(all(d[1][0] is True for d in done), f"quantifiers: 150 random contexts of depth 5 to {max(d[0] for d in done)}, H with two arguments")
met = set().union(*[d[1][2] for d in done]); K(met == {"pred", "not", "and", "or", "imp", "iff", "all", "ex"}, "in them every case of the induction occurs with the part inside")
c = pr("all x. (Q(x) -> (ex y. H(x,y)))"); d = derive(c, A2, B2, ("a", "b"))
K(d[0] is True and logic.show(d[4]) == logic.show(pr("all x. (Q(x) -> (ex y. B(x,y)))")), f"example (x)(Q(x) -> (Ey)A(x,y)): {len(d[1])} lines")
A3, B3 = pr("~(all z. ~R(z,a))"), pr("ex z. R(z,a)"); d = derive(pr("all x. (Q(x) | H(x))"), A3, B3, ("a",))
K(d[0] is True and logic.valid_upto(logic.show(("iff", A3, B3)), 2) is None and logic.valid_upto(logic.show(d[1][-1][0]), 2) is None,
  "a pair with signs of its own: not-(z)not-R(z,a) for (Ez)R(z,a) behind (x); premise and result hold in domains of 1 and 2")

# --- the checker refuses what it should
L = derive(pr("all x. H(x)"), A1, B1, ("a",))[1]; goal = L[-1][0]; giv = ("iff", A1, B1)
bad = 0
for i in range(len(L)):
    M = list(L); M[i] = (("not", M[i][0]), M[i][1]); bad += check(M, giv, goal) is not True
i = [k for k, l in enumerate(L) if l[1][0] == "rule"][0]; a, x = L[i][1][3:]
# rule (x) with the letter a left in the front member: A(a) -> B(a) / A(a) -> (x)B(x)
W = [(("imp", pr("A(a)"), pr("A(a)")), ("given",)), (("imp", pr("A(a)"), pr("all x. A(x)")), ("rule", "all", 0, "a", "x"))]
K(bad == len(L) and check(W, W[0][0], W[1][0]) is not True, f"control: each of {len(L)} spoiled lines is refused, and so is A(a) -> (x)A(x) from A(a) -> A(a)")

# --- the conditions
K(logic.counter("A <-> B") is not None, "without 'A transformable into B' false: S = A, T = B")
s = "(all x. ex y. R(y,x)) <-> (all x. ex x. R(x,x))"
K(logic.valid_upto("(ex y. R(y,a)) <-> (ex x. R(x,a))", 2) is None and logic.valid_upto(s, 2) is not None and not is_formula(pr("all x. ex x. R(x,x)")),
  "x in B(a) is fatal: (Ey)R(y,a) ~ (Ex)R(x,a) holds, behind (x) it fails in 2 things; that T is no formula by p. 63 r21")
K(logic.valid_upto("(ex y. R(y,a)) <-> (ex z. R(z,a))", 2) is None and derive(pr("all x. H(x)"), pr("ex y. R(y,a)"), pr("ex z. R(z,a)"), ("a",))[0] is True,
  "with the bound letter renamed (p. 66) the same replacement is derived")
K(logic.valid_upto("(A(a) <-> B(a)) -> ((all x. A(x)) <-> (all x. B(x)))", 1) is None and logic.valid_upto("(A(a) <-> B(a)) -> ((all x. A(x)) <-> (all x. B(x)))", 2) is not None,
  "behind a quantifier it is a rule for provable ~, not an implication: refuted by 2 things")

# --- the referee's mark on case 3: H in one member only.  The premise for the other member is then the line of case 0.
def one_sided(c, side, X, Y, args=()):
    """derivation accepted; in the whole chain (derive cuts it where the goal first appears: for H & C after the first
    link) every line is accepted, and side ~ side stands there by case 0 and is used by a detachment"""
    b = Build(X, Y, args); b.go(c); L = b.L; f = ("iff", side, side)
    k = [i for i, l in enumerate(L) if l == (f, ("id", "refl"))]
    return (derive(c, X, Y, args)[0] is True and check(L, ("iff", X, Y), L[-1][0]) is True
            and len(k) == 1 and any(l[1][0] == "mp" and k[0] in l[1][1:] for l in L))
K(derive(V("C"), A, B)[1][-1] == (("iff", V("C"), V("C")), ("id", "refl")) and one_sided(("and", V("H"), V("C")), V("C"), A, B)
  and one_sided(("and", V("C"), V("H")), V("C"), A, B), "case 3 for H & C and C & H: the premise C ~ C for the member without H is case 0, and the chain is accepted")
withH = [c for c in layer([V("H"), V("D")]) if has(c)]; noH = layer([V("C"), V("E")]); n1 = 0; ok = True
for o in ("and", "or", "imp", "iff"):
    for h in withH:
        for s in noH:
            for c in ((o, h, s), (o, s, h)): n1 += 1; ok &= one_sided(c, s, A, B)
qs = [(o, *p) for o in BIN for p in ((pr("ex y. H(y)"), pr("all x. Q(x,b)")), (pr("all x. Q(x,b)"), pr("ex y. H(y)")))]
ok &= all(one_sided(c, pr("all x. Q(x,b)"), A1, B1, ("a",)) for c in qs)
K(ok, f"cases 3-6 with H in one member only: {n1} propositional contexts and {len(qs)} with quantifiers, each with the premise of case 0")
