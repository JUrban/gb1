import os, sys, random, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kernel import *
import so
n = bad = 0
def K(ok, s):
    global n, bad
    n += 1; bad += not ok; print(f"K{n:02d} {'PASS' if ok else 'FAIL'} {s}")
def raises(g, word):
    try: g()
    except No as e: return word in str(e)
    return False
p = lambda x: ("pred", x, ())
P, A, B, G = map(p, "PABG")
K(all(map(taut, [imp(G, imp(P, G)), imp(P, P), imp(imp(P, A), imp(imp(P, imp(A, B)), imp(P, B))),
    imp(imp(P, imp(A, B)), imp(conj(P, A), B)), imp(imp(conj(P, A), B), imp(P, imp(A, B))),
    imp(imp(P, imp(B, A)), imp(B, imp(P, A))), imp(imp(B, imp(P, A)), imp(P, imp(B, A)))])),
  "the seven propositional formulas used in the induction are identical")

W = lambda name, body, *ps: ((name, len(ps)), (tuple(ps), body))
f = lambda s, **m: F(f"${s}$", m)
# ---- pairs: (name, A, prefix, B, prefix, B out of A, A out of B); prefixes innermost first
S = []
X, Y = f(r"A"), f(r"A\&B")
S.append(("r19-r20: A ; A & B", X, [("A", 0)], Y, [("B", 0), ("A", 0)],
    lambda E, i: E.add("sub", i, *W("A", Y)), lambda E, i: E.by(X, i)))
X, Y = f(r"A(a)"), f(r"(x)A(x)")
S.append(("page 119: A(a) ; (x)A(x)", X, ["a", ("A", 1)], Y, [("A", 1)],
    lambda E, i: E.gen(i, "a"), lambda E, i: E.drop(i, "a")))
X, Y = f(r"A"), f(r"\overline{A}")
S.append(("page 071: A ; not-A", X, [("A", 0)], Y, [("A", 0)],
    lambda E, i: E.add("sub", i, *W("A", ("not", p("A")))),
    lambda E, i: E.by(p("A"), E.add("sub", i, *W("A", ("not", p("A")))))))
X, Y = f(r"(x)A(x)"), f(r"(Ex)A(x)")
def d1(E, i): i = E.drop(i, "a"); return E.add("mp", i, E.add("ax", "ex"))
def d2(E, i):
    c = f(r"A(c)\&\overline{A(c)}"); i = E.add("sub", i, *W("A", tr(c, lambda a, d: "p" if a == "c" else a, so.keepP), "p"))
    j = E.add("taut", imp(c, f(r"(x)A(x)"))); return E.add("mp", i, E.add("ex", j, "c"))
S.append(("page 119: (x)A(x) ; (Ex)A(x)", X, [("A", 1)], Y, [("A", 1)], d1, d2))
A3, B5 = f(r"A(a)\&B(a)"), f(r"A(a)\&B(b)\&C")
def e1(E, i):
    j = E.add("sub", i, "a", "b"); k = E.add("sub", i, *W("A", p("C"), "p")); return E.by(B5, i, j, k)
def e2(E, i): j = E.add("sub", i, "b", "a"); return E.by(A3, i, j)
V3, V5 = ["a", ("B", 1), ("A", 1)], ["b", "a", ("C", 0), ("B", 1), ("A", 1)]
S.append(("shape of r16-r18: A(a)&B(a) ; A(a)&B(b)&C", A3, V3, B5, V5, e1, e2))
X, Y = f(r"a=b \seq (A(a)\seq A(b))"), f(r"a=b \seq (A(b)\seq A(a))")
neg = W("A", ("not", ("pred", "A", ("p",))), "p")
S.append(("page 116: a=b -> (A(a)->A(b)) ; a=b -> (A(b)->A(a))", X, ["b", "a", ("A", 1)], Y, ["b", "a", ("A", 1)],
    lambda E, i: E.by(Y, E.add("sub", i, *neg)), lambda E, i: E.by(X, E.add("sub", i, *neg))))
X, Y = f(r"(X)(X(a)\seq X(b))"), f(r"A(b)\seq A(a)")
S.append(("bound formula variable: (X)(X(a)->X(b)) ; A(b)->A(a)", X, ["b", "a"], Y, ["b", "a", ("A", 1)],
    lambda E, i: E.by(Y, E.add("sub", E.drop(i, ("A", 1)), *neg)),
    lambda E, i: E.gen(E.by(f(r"A(a)\seq A(b)"), E.add("sub", i, *neg)), ("A", 1))))
X, Y = f(r"(EX)(X(a)\&A(a))"), f(r"A(a)")
def g1(E, i): return E.add("mp", i, E.add("ex", E.add("taut", imp(f(r"B(a)\&A(a)"), Y)), ("B", 1)))
def g2(E, i):
    j = E.add("exinv", E.add("taut", imp(X, X)), ("B", 1)); j = E.add("sub", j, *W("B", ("pred", "A", ("p",)), "p")); return E.by(X, i, j)
S.append(("(EX)(X(a) & A(a)) ; A(a)", X, ["a", ("A", 1)], Y, ["a", ("A", 1)], g1, g2))
X, Y = f(r"\overline{Sq(a,0)}\&A(0)"), f(r"(x)\overline{Sq(x,0)}\&A(b)")
def h1(E, i):
    j = E.gen(E.by(f(r"\overline{Sq(a,0)}"), i), "a"); k = E.add("sub", i, *W("A", ("pred", "A", ("b",)), "p")); return E.by(Y, j, k)
def h2(E, i):
    j = E.drop(E.by(f(r"(x)\overline{Sq(x,0)}"), i), "a"); return E.by(X, j, E.add("sub", i, "b", "0"))
S.append(("proper names Sq, 0: not-Sq(a,0) & A(0) ; (x)not-Sq(x,0) & A(b)", X, ["a", ("A", 1)], Y, ["b", ("A", 1)], h1, h2))

EQ = {}
for name, X, vx, Y, vy, d, e in S:
    q = EQ[name] = equivalence(X, vx, Y, vy, d, e); size = len(q.steps)
    good = back(q, X, vx, Y, vy)
    q.by(("iff", closure(Y, vy), closure(X, vx)), size - 1)          # the equivalence turned round, for the other direction
    K(good and back(q, Y, vy, X, vx),
      f"{name}: closures equivalent, derived without premise ({size} steps); and back from the equivalence")
get = lambda k: next(q for s, q in EQ.items() if s.startswith(k)).D[-1]
fl = lambda q: ("iff", q[2], q[1])                                   # undo the turning
K(fl(get("r19")) == F(tok(118, "r20.1")), "the equivalence of the example is r20.1 as read, sign for sign")
M = {"A": lambda X, Y, x: conj(so.P(X, x), so.P(Y, x)), "B": lambda X, Y, Z, x, y: conj(conj(so.P(X, x), so.P(Y, y)), so.P(Z))}
K(fl(get("shape")) == F(tok(118, "r18.2"), M), "the equivalence of the pair of shape r16-r18 is r18.2 as read, for these two formulas")
op = [s for s, X, _, Y, *_ in S if counter(("iff", X, Y), 2)]
print("    not equivalent when open:", len(op)) if len(op) != 7 else None
K(len(op) == 7, f"in {len(op)} of the {len(S)} pairs the open formulas are not equivalent (countermodel in at most 2 things)")

# ---- the induction on random derivations
def rnd(seed):
    R = random.Random(seed); V = ["a", "b", ("A", 1), ("B", 1), ("C", 0)]
    pr = R.choice([f(r"(X)(x)X(x)"), f(r"(X)(Ex)(X(x)\lor X(0))"), f(r"(x)(EX)(X(x)\&\overline{X(0)})"), f(r"(X)(Y)(x)(X(x)\seq Y)"), f(r"(Ex)(y)\overline{Sq(x,y)}")])
    base = [f(s) for s in (r"A(a)", r"B(b)", r"C", r"A(b)\seq C", r"(x)A(x)", r"(X)(X(a)\seq B(b))", r"(EX)(X(b)\&C)", r"(X)X", r"A(a)\&B(a)")]
    E = Der(); E.add("prem", pr)
    for _ in range(200):
        if len(E.D) >= 25: break
        try:
            r = R.choice(["taut", "taut", "mp", "mp", "sub", "all", "ex", "allinv", "exinv", "ax", "weak"]); i = R.randrange(len(E.D)); g = E.D[i]
            if r == "taut":
                a, b = R.choice(base), R.choice(base); E.add("taut", R.choice([imp(a, a), imp(conj(a, b), a), imp(a, ("or", b, a))]))
            elif r == "weak": E.by(imp(R.choice(base), g), i)
            elif r == "ax": E.add("ax", R.choice(sorted(AX)))
            elif r == "mp":
                c = [(i, j) for i, x in enumerate(E.D) for j, y in enumerate(E.D) if y[0] == "imp" and y[1] == x]
                if c: E.add("mp", *R.choice(c))
            elif r == "sub":
                v = R.choice(V)
                if v not in fv(g): continue
                if isinstance(v, str): E.add("sub", i, v, R.choice("ab0"))
                else:
                    ps = ("p",) if v[1] else (); t = R.choice(base); E.add("sub", i, v, (ps, tr(t, lambda a, d: "p" if ps and a == "a" else a, so.keepP)))
            else: E.add(r, i, R.choice(V[2:] if "inv" in r else V))
        except No: pass
    return E, pr
cnt = collections.Counter(); ok = True; N = 400; sem = 0
for s in range(N):
    E, pr = rnd(s); g, _ = check(E.steps); L = lift(E.steps, pr); h, q = check(L.steps); ok &= h == imp(pr, g) and not q
    cnt.update(r for r, _, _ in E.steps)
    if all(r != "ax" or a[0] in ("all", "ex") for r, a, _ in E.steps) and len(free(h)) <= 5:
        sem += 1; ok &= counter(h, 2) is None
K(ok and min(cnt[r] for r in ("prem", "taut", "ax", "mp", "sub", "all", "ex", "allinv", "exinv")) >= 50,
  f"{N} random derivations from a closed premise lifted to P -> G and re-checked; {sem} results also true in 1 and 2 things; uses " + " ".join(f"{k}:{v}" for k, v in sorted(cnt.items())))

# ---- the condition 'closed' is needed, and the converse half has content
E = Der(); Aa = f("A(a)"); E.gen(E.add("prem", Aa), "a")
K(raises(lambda: lift(E.steps, Aa), "not closed") and raises(lambda: lift(E.steps, Aa, True), "variable in the antecedent")
  and counter(f(r"A(a)\seq (x)A(x)"), 2) is not None, "open premise A(a): the all-schema step fails at its proviso; A(a) -> (x)A(x) is false in 2 things")
E = Der(); i = E.add("prem", p("A")); E.add("sub", i, *W("A", ("not", p("A"))))
K(raises(lambda: lift(E.steps, p("A"), True), "sub") and not taut(imp(p("A"), ("not", p("A")))),
  "open premise A: the substitution step fails; A -> not-A is not identical")
K(counter(("iff", f(r"(X)X"), f(r"(X)(X\lor\overline{X})")), 1) is not None,
  "control: A and A v not-A are not deductively equal, and the equivalence of their closures is false")

# ---- added for the mend of case 6: the Eins-schema needs the variable to be absent from U and from P
def ref6(pr, v, V, U):
    """the referee's situation: from pr by the propositional calculus V -> U, then the Eins-schema for v"""
    E = Der(); i = E.add("prem", pr); i = E.by(imp(V, U), i); E.add("ex", i, v); return E
for word, pr, v, V in (("thing variable, P = A(a), not-A(a) -> C", Aa, "a", ("not", Aa)), ("formula variable, P = A, not-A -> C", A, ("A", 0), ("not", A))):
    E = ref6(pr, v, V, p("C")); g, _ = check(E.steps)
    K(v not in fv(p("C")) and v in fv(pr) and raises(lambda: lift(E.steps, pr), "not closed") and raises(lambda: lift(E.steps, pr, True), "variable in the consequent")
      and counter(imp(pr, g), 2) is not None,
      f"case 6, {word}: the variable is not in U, but P is not closed, as the step now demands; lifted all the same, the schema is refused, and P -> G is false")
def case6(pr, v, V, U):
    """case 6 alone: from the line P -> (V -> U), taken as given, to P -> ((Ev)V -> U)"""
    E = Der(); i = E.add("prem", imp(pr, imp(V, U))); i = E.by(imp(V, imp(pr, U)), i); i = E.add("ex", i, v)
    E.by(imp(pr, imp(bind(V, "ex", v), U)), i); check(E.steps); return E.last()
clo = [f(s) for s in (r"(X)(x)X(x)", r"(X)(Ex)(X(x)\lor X(0))", r"(x)(EX)(X(x)\&\overline{X(0)})", r"(X)X", r"(EX)X", r"(Ex)(y)\overline{Sq(x,y)}")]
opn = [f(s) for s in (r"A(a)", r"\overline{A(a)}", r"A(a)\&C", r"B(b)\lor A(a)")]
parts = opn + [f(s) for s in (r"C", r"B(b)", r"(x)A(x)", r"(Ex)\overline{B(x)}", r"A(b)\seq C", r"(X)(X(a)\seq B(b))")]
good = tried = shut = false = 0; ok = True
for v in ("a", ("A", 1)):
    for V, U in itertools.product(parts, parts):
        if v in fv(U): continue
        for pr in clo + opn:
            tried += 1; h = imp(pr, imp(bind(V, "ex", v), U)); low = counter(imp(pr, imp(V, U)), 2) is None
            if v in fv(pr): shut += 1; ok &= raises(lambda: case6(pr, v, V, U), "variable in the consequent"); false += low and counter(h, 2) is not None
            else: good += 1; ok &= case6(pr, v, V, U) == h and not (low and counter(h, 2) is not None)
K(ok and good and shut and false, f"case 6 as mended, {tried} triples P, V, U with the variable not in U: not in P either, {good} times, the step goes through and never leads from true to false; in P, {shut} times, the schema is refused, {false} of them lead from true to false")
print(f"{n-bad} of {n} pass")
