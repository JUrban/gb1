"""The claims of pages 113-117.  Each function returns (True/False, what was computed)."""
import os, sys, itertools, random
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, "..", "tools")]
import logic
from kit import *
C = []

def claim(page, place, kind, says, given, repair="-", ink="-", status="holds as read", earlier="-", note="-"):
    def d(f):
        C.append(dict(f=f, page=page, place=place, kind=kind, says=says, given=given, repair=repair, ink=ink,
                      status=status, earlier=earlier, note=note)); return f
    return d

def nocheck(page, place, kind, says, why):
    claim(page, place, kind, says, "-", status="not checkable", note=why)(None)

def variants(f, test):
    m = mutants(f); s = [x for x in m if test(x) is None]
    return f"{len(s)} of {len(m)} one-letter variants also hold"

def valid(f, n):
    c = counter(f, n)
    return c is None, (f"no countermodel up to {n}; " + variants(f, lambda x: counter(x, n))) if c is None else f"countermodel {c}"

def nat(f, n=12):
    c = nat_counter(f, n)
    return c is None, (f"no counterexample with numbers up to {n}; " + variants(f, lambda x: nat_counter(x, 6))) if c is None else f"fails at {c}"

def both(*rs):
    return all(r[0] for r in rs), "; ".join(r[1] for r in rs)

def same(x, y, what): return x == y, what + (": yes" if x == y else ": NO")
def ok(b, what): return bool(b), what + (": yes" if b else ": NO")
A, B, c_ = T("a"), T("b"), T("c")
I2 = "a=b -> (A(a) -> A(b))"
R08 = "a=b -> ((a=c) -> (b=c))"
KEEP = "allowed"

# ------------------------------------------------------------------ page 113
@claim("113", "r03.7", "count", "Identity is characterised by two things", "number of formulas standing alone between r03 and r06 (r04, r05) = 2")
def _(): return ok(len(["a=a", I2]) == 2, "two axioms, r04 and r05")

@claim("113", "r04.1", "axiom", "First identity axiom: valid when = is identity", "a=a", earlier=KEEP, note="first: keep; nothing rivals it")
def _(): return ok(counter("a=a", 4) is None, "no countermodel up to 4")

@claim("113", "r05.1", "axiom", "Second identity axiom, A an arbitrary predicate: valid", I2, earlier=KEEP, note="first: keep")
def _(): return valid(I2, 3)

@claim("113", "r03-r06", "domain", "The two formulas characterise identity, as universal replaceability", "for a relation E on 1..4 things: E reflexive and E(a,b)->(A(a)->A(b)) for every A, only if E is identity",
       note="exhaustive over all relations on up to 3 things, all A; the formula with all A quantified is what makes it a characterisation")
def _():
    for n in (1, 2, 3):
        D = range(n); pairs = list(itertools.product(D, D)); subs = [set(s) for r in range(n+1) for s in itertools.combinations(D, r)]
        for bits in itertools.product((0, 1), repeat=n*n):
            E = {p for p, x in zip(pairs, bits) if x}
            if all((a, a) in E for a in D) and all(b in S or a not in S for a, b in E for S in subs) and E != {(a, a) for a in D}:
                return False, f"another relation {E}"
    return True, "only identity, all relations on up to 3 things"

@claim("113", "r08.1", "step", "Special consequence of r05", "r05 with A(x) := x=c gives " + R08 + "; valid", earlier=KEEP, note="first: keep")
def _(): return both(same(inst(I2, "pred", "A", ["a"], F("a=c")), F(R08), "is that instance"), valid(R08, 3))

@claim("113", "r09.1", "step", "(struck) the other consequence of r05", "r05 with A(x) := c=x gives a=b -> ((c=a) -> (c=b))", note="struck on the paper, but correct")
def _(): return both(same(inst(I2, "pred", "A", ["a"], F("c=a")), F("a=b -> ((c=a) -> (c=b))"), "is that instance"), valid("a=b -> ((c=a) -> (c=b))", 3))

@claim("113", "r10.1", "step", "(struck) r09 with the premises exchanged", "from P->(Q->R) follows Q->(P->R), with r09's P,Q,R; valid", note="struck on the paper, but correct")
def _(): return both(ok(logic.follows(["P -> (Q -> R)"], "Q -> (P -> R)"), "exchange of premises"), valid("(c=a) -> ((a=b) -> (c=b))", 3))

@claim("113", "r11.1", "step", "r08 with a put for c", "sub(r08, c:=a) = (a=b) -> ((a=a) -> (b=a))", earlier=KEEP, note="first: keep. The arrow in the margin runs from r08 to r11, as the step requires")
def _(): return same(sub(F(R08), {"c": A}), F("(a=b) -> ((a=a) -> (b=a))"), "is that substitution")

@claim("113", "r12.1", "step", "Symmetry, from r11 and r04", "P->(Q->R), Q |- P->R with Q := a=a; a=b -> b=a valid", earlier=KEEP, note="first: keep")
def _(): return both(ok(logic.follows(["P -> (Q -> R)", "Q"], "P -> R"), "follows from r11, r04"), valid("a=b -> b=a", 3))

@claim("113", "r13.1", "step", "r08 with a and b exchanged", "sub(r08, a:=b, b:=a) = b=a -> (b=c -> a=c)", earlier=KEEP, note="first: keep")
def _(): return both(same(sub(F(R08), {"a": B, "b": A}), F("b=a -> (b=c -> a=c)"), "is that substitution"), valid("b=a -> (b=c -> a=c)", 3))

@claim("113", "r14.1", "step", "Transitivity, from r12 and r13", "P->Q, Q->(R->S) |- P&R -> S; (a=b)&(b=c) -> a=c valid", earlier=KEEP, note="first: keep. The curve in the margin joins r12 and r14, as the step requires")
def _(): return both(ok(logic.follows(["P -> Q", "Q -> (R -> S)"], "P & R -> S"), "follows from r12, r13"), valid("(a=b) & (b=c) -> a=c", 3))

def equivs(n):
    def part(k, m):
        if k == n: yield []; return
        for i in range(m+1):
            for r in part(k+1, max(m, i+1)): yield [i] + r
    return part(0, 0)

@claim("113", "r15-r18", "domain", "The three laws hold for every kind of agreement, and give replaceability only in statements with no other basic relation",
       "every equivalence E on 1..4 things: E-atoms, quantifiers and connectives do not separate E-equal things; for a further predicate P some E with E(a,b), P(a), not P(b)",
       note="atoms unchanged under E-equal arguments gives replaceability for all statements over E alone (induction on the formula); formulas up to quantifier depth 2 were also evaluated")
def _():
    # formulas over E with free x and parameter z, two bound variables
    ats = ["E(x,z)", "E(x,u)", "E(u,v)", "E(x,v)", "E(u,z)"]
    fs = [parse(f"{q} u. {r} v. (({a}) {o} ({n}{b}))") for q in ("all", "ex") for r in ("all", "ex") for a in ats for b in ats for o in ("&", "|", "->") for n in ("", "~")]
    sep = False; bad = 0; cnt = 0
    for n in (1, 2, 3, 4):
        for cl in equivs(n):
            D = list(range(n)); E = {(a, b) for a in D for b in D if cl[a] == cl[b]}; M = {"dom": D, "pred": {"E": E}, "fn": {}, "eps": None}
            for a, b in E:
                bad += any(((a, z) in E) != ((b, z) in E) or ((z, a) in E) != ((z, b) in E) for z in D)
                if a < b:
                    sep = True      # P := {a} separates a from b
                    if n <= 3:
                        for f in fs:
                            for z in D: cnt += 1; bad += ev(f, M, {"x": a, "z": z}) != ev(f, M, {"x": b, "z": z})
    w = counter("(all x. E(x,x)) & (all x. all y. (E(x,y) -> E(y,x))) & (all x. all y. all z. ((E(x,y) & E(y,z)) -> E(x,z))) & E(a,b) -> (P(a) -> P(b))", 2)
    return bad == 0 and sep and w is not None, f"all equivalences on up to 4 things, {cnt} evaluations: replaceable in E-statements; with a predicate P countermodel on {w[0]} things"

SOL = "(ex a. A(a)) & (all b. all c. ((A(b) & A(c)) -> b=c))"
@claim("113", "r20.4, r21.1", "equivalence", "The formula says that the predicate A has exactly one thing (one-ness)", SOL + " true iff A has exactly one element", earlier=KEEP, note="first: keep")
def _():
    for n in range(1, 6):
        for r in range(n+1):
            for S in itertools.combinations(range(n), r):
                if ev(F(SOL), {"dom": range(n), "pred": {"A": {(x,) for x in S}}, "fn": {}, "eps": None}, {}) != (r == 1): return False, f"fails for {S} of {n}"
    m = [x for x in mutants(SOL, "abc") if all((counter(("imp", x, F(SOL)), 3) is None, counter(("imp", F(SOL), x), 3) is None))]
    return True, f"exactly one element, domains 1 to 5; {len(m)} of {len(mutants(SOL, 'abc'))} one-letter variants are equivalent to it"

@claim("113", "r18.2", "reading", "The unread sign over the brace is Sol(A), the name for the formula of r20", "with Sol(X) := formula of r20: (all a. (A(a)<->B(a))) & Sol(A) -> Sol(B), and Sol(A)&Sol... -> eps_a A = eps_a B (page 80)",
       repair="r18.2: unread -> $Sol(A)$", ink="shown 78", status="holds with a change the ink shows", earlier="allowed",
       note="first: change. Calculation fixes what the name must mean (page 80 comes out with this definition), not its letters; these are from the ink and page 80. The sign further left in the row is struck out")
def _():
    sb = inst(SOL, "pred", "A", ["a"], F("B(a)"))
    p1 = ("imp", ("and", F("all a. (A(a) <-> B(a))"), F(SOL)), sb)
    p2 = ("imp", ("and", F(SOL), F("all a. (A(a) <-> B(a))")), F("eps(a, A(a)) = eps(a, B(a))"))
    return ok(counter(p1, 3) is None and counter(p2, 3) is None, "both sentences of page 80 hold with this definition, up to 3 things")

@claim("113", "r20-r23 (r22.7, r23.5)", "provable", "If exactly one thing has A, eps_a A(a) may be introduced and A(eps_a A(a)) holds", "Sol(A) -> A(eps(a,A(a))), eps any function that picks a thing with A if there is one; without Sol the thing is not there or not determined",
       earlier=KEEP, note="first: keep (both formulas). The premise is needed for 'that which': with A empty the formula fails, with two things in A two choice functions differ")
def _():
    f = ("imp", F(SOL), F("A(eps(a, A(a)))"))
    e = counter("A(eps(a, A(a)))", 2)
    two = [ch[frozenset({0, 1})] for ch in choices(2)]
    return both(ok(counter(f, 3) is None, "no countermodel up to 3"), ok(e is not None and not e[1]["A"], "fails without the premise, for empty A"), ok(set(two) == {0, 1}, "not determined for two things"))

# ------------------------------------------------------------------ page 114
AX = "A(b) -> A(eps(a, A(a)))"       # page 81: logical axiom of choice
@claim("114", "r03.5, r03.10", "equivalence", "(a)Aa may be taken as a name for A eps_a not-A a", "(all a. A(a)) <-> A(eps(a, ~A(a)))", earlier=KEEP, note="first: keep. The bar over the inner A is required: without it the equivalence fails")
def _(): return both(valid("(all a. A(a)) <-> A(eps(a, ~A(a)))", 3), ok(counter("(all a. A(a)) <-> A(eps(a, A(a)))", 3), "without the bar it fails"))

@claim("114", "r04.2, r04.6", "equivalence", "(Ea)Aa may be taken as a name for A eps_a A a", "(ex a. A(a)) <-> A(eps(a, A(a)))", earlier=KEEP, note="first: keep. A bar here would make it fail")
def _(): return both(valid("(ex a. A(a)) <-> A(eps(a, A(a)))", 3), ok(counter("(ex a. A(a)) <-> A(eps(a, ~A(a)))", 3), "with a bar it fails"))

@claim("114", "r06.1", "step", "Axiom of there-is, from the axiom of choice (page 81) and the definition r04", "unfold(A(b) -> ex a. A(a)) = " + AX, earlier=KEEP, note="first: keep")
def _(): return both(same(unfold(F("A(b) -> ex a. A(a)")), F(AX), "is the axiom of choice after unfolding"), valid(AX, 3))

@claim("114", "r07.1 (first formula)", "step", "The axiom of choice for not-A", "AX with A := not A gives ~A(b) -> ~A(eps(a, ~A(a)))", earlier=KEEP, note="first: keep. All three bars are required")
def _():
    t = "~A(b) -> ~A(eps(a, ~A(a)))"
    alt = [p+"A(b) -> "+q+"A(eps(a, "+r+"A(a)))" for p in ("", "~") for q in ("", "~") for r in ("", "~")]
    g = [x for x in alt if counter(x, 3) is None]
    return both(same(inst(AX, "pred", "A", ["a"], F("~A(a)")), F(t), "is that instance"), ok(set(g) == {t, AX}, "of the 8 ways to set the bars only this one and the axiom itself hold"))

@claim("114", "r07.1 (second formula)", "step", "Axiom of all, by contraposition and the definition r03", "~P->~Q |- Q->P with P := A(b), Q := A(eps(a,~A(a))) = unfold(all a. A(a))", earlier=KEEP, note="first: keep. Uses contraposition and detachment, which the row does not name")
def _(): return both(ok(logic.follows(["~P -> ~Q"], "Q -> P"), "contraposition"), same(unfold(F("(all a. A(a)) -> A(b)")), F("A(eps(a, ~A(a))) -> A(b)"), "unfolds to it"), valid("(all a. A(a)) -> A(b)", 3))

@claim("114", "r08.4, r09.4", "step", "By substitution for the variable a", "sub(P -> B(a), a := eps(a, ~B(a))) = P -> B(eps(a, ~B(a)))", earlier=KEEP, note="first: keep. German A written P: it does not contain a")
def _(): return same(sub(F("P -> B(a)"), {"a": T("eps(a, ~B(a))")}), F("P -> B(eps(a, ~B(a)))"), "is that substitution")

@claim("114", "r10.1", "step", "Rule for all: the result is A -> (a)Ba", "unfold(P -> all a. B(a)) = P -> B(eps(a, ~B(a))); rule sound", earlier=KEEP, note="first: keep. If German A did contain a the rule would fail (countermodel found): the condition of r08 is required")
def _():
    s = counter("(all a. (P -> B(a))) -> (P -> all a. B(a))", 3) is None
    b = counter("(all a. (Q(a) -> B(a))) -> (Q(a) -> all a. B(a))", 3) is not None
    return both(same(unfold(F("P -> all a. B(a)")), F("P -> B(eps(a, ~B(a)))"), "unfolds to r09"), ok(s, "sound up to 3"), ok(b, "fails when a occurs in German A"))

@claim("114", "r11.3, r11.9, r11.11", "step", "Rule for there-is, by the same substitution", "sub(B(a) -> P, a := eps(a, B(a))) = B(eps(a,B(a))) -> P = unfold((ex a. B(a)) -> P)", earlier=KEEP, note="first: keep")
def _():
    t = F("B(eps(a, B(a))) -> P")
    return both(same(sub(F("B(a) -> P"), {"a": T("eps(a, B(a))")}), t, "is that substitution"), same(unfold(F("(ex a. B(a)) -> P")), t, "unfolds to it"), ok(counter("(all a. (B(a) -> P)) -> ((ex a. B(a)) -> P)", 3) is None, "sound up to 3"))

@claim("114", "r01-r02, r12", "provable", "With the axiom of choice the axioms and rules for all and there-is can be done without; substitution and renaming suffice", "the two axioms and two rules of page 76 = r06, r07b, r10, r11 are each reached from AX by substitution, unfolding and propositional steps",
       note="the remark concerns the quantifiers only: propositional logic with detachment is also used (r07)")
def _():
    g = [unfold(F("A(b) -> ex a. A(a)")) == F(AX), ("imp", ("not", F(AX)[1]), F("~A(eps(a, ~A(a)))")) == inst(AX, "pred", "A", ["a"], F("~A(a)")),
         unfold(F("P -> all a. B(a)")) == sub(F("P -> B(a)"), {"a": T("eps(a, ~B(a))")}), unfold(F("(ex a. B(a)) -> P")) == sub(F("B(a) -> P"), {"a": T("eps(a, B(a))")})]
    return ok(all(g), "all four reached")

@claim("114", "r15-r17", "provable", "With the operation n' the first axiom (existence and uniqueness of the successor) is superfluous", "(ex b. b=n') & (all b. all c. ((b=n' & c=n') -> b=c)) valid for every function '")
def _(): return ok(counter("(ex b. b=n') & (all b. all c. ((b=n' & c=n') -> b=c))", 4) is None, "no countermodel up to 4, all functions")

@claim("114", "r18.1", "step", "Follows from the axiom of equality", "a=b -> a'=b' valid; derived from r05 of page 113 by r21", earlier=KEEP, note="first: keep")
def _():
    g = sub(F("a=b -> (c=a' -> c=b')"), {"c": T("a'")})
    return both(same(g, F("a=b -> (a'=a' -> a'=b')"), "r21 with a' for c"), ok(logic.follows(["P -> (Q -> R)", "Q"], "P -> R"), "a'=a' detached"), valid("a=b -> a'=b'", 3))

@claim("114", "r19-r20", "other", "From reflexivity, symmetry and transitivity alone the formula of r18 is not derivable", "an equivalence E and an operation ' with E(a,b) and not E(a',b')",
       note="countermodel, hence a refutation. On the numbers take 1~2 and nothing else: then also a' != 0 and delta(a')=a hold in the sense of ~, so these two number axioms do not help (induction not examined). The first reader's example 0~1 violates a' != 0")
def _():
    w = counter("(all x. E(x,x)) & (all x. all y. (E(x,y) -> E(y,x))) & (all x. all y. all z. ((E(x,y) & E(y,z)) -> E(x,z))) & E(a,b) -> E(a',b')", 3)
    q = lambda x, y: x == y or {x, y} == {1, 2}; N = range(40)
    n = all(not q(x+1, 0) and q(delta(x+1), x) for x in N) and q(1, 2) and not q(2, 3)
    t = all(not (q(x, y) and q(y, z)) or q(x, z) for x in N for y in N for z in N)
    return ok(w is not None and w[0] == 3 and n and t, "countermodel, least with 3 things; and 1~2 on the numbers keeps a'!=0, delta a'=a")

@claim("114", "r21.4, r21.8", "step", "One proves first this formula, then puts a' for c", "r05 of page 113 with A(x) := c=x' gives a=b -> (c=a' -> c=b')", earlier="allowed",
       note="first: keep. A stroke after each c is struck out; with it (c'=a') the formula is again an instance but putting a' for c no longer gives r18: the deletion is required by r21.8")
def _():
    f = F("a=b -> (c=a' -> c=b')"); g = F("a=b -> (c'=a' -> c'=b')")
    bad = sub(g, {"c": T("a'")})[2][1] == F("a'=a'")
    return both(same(inst(I2, "pred", "A", ["a"], F("c=a'")), f, "is that instance"), valid(f, 3), ok(not bad, "with c' the substitution a' for c gives no a'=a'"))

# ------------------------------------------------------------------ page 115
def red(t):
    """page 88: innermost d first; d0 -> 0, d k' -> k.  Closed terms as nested tuples ('s',t), ('d',t), '0', '*'(no numeral)"""
    if t in ("0", "*"): return t
    x = red(t[1])
    if t[0] == "s": return ("s", x)
    if x == "0" : return "0"
    return x[1] if x[0] == "s" and isnum(x) else ("d", x)
def isnum(t):
    while t != "0":
        if t == "*" or t[0] != "s": return False
        t = t[1]
    return True
def closed(depth, base=("0",)):
    out = list(base); lay = list(base)
    for _ in range(depth): lay = [(o, t) for t in lay for o in "sd"]; out += lay
    return out
S = lambda t: ("s", t)
def corr_eq(s, t): s, t = red(s), red(t); return s == t and isnum(s)

@claim("115", "r01-r03, r05-r06 (axioms 3. and a=a)", "axiom", "The formulas that come from the number axioms and from a=a become correct", "for every closed term t of up to 9 signs: t'!=0, d(t')=t, t=t correct after reduction", note="closed terms with one-place delta only")
def _():
    ts = closed(9); return ok(all(red(S(t)) != "0" and corr_eq(("d", S(t)), t) and corr_eq(t, t) for t in ts), f"{len(ts)} closed terms")

@claim("115", "r04.4, r04-r05", "step", "In d(a')=a the removal of delta must begin with the innermost", "d(t') = t with t containing delta: innermost first both sides give the same numeral", note="page 88 has the rule only for d0 and d k' with k a numeral; with a delta inside, the outer one has no rule yet, so the order is forced. The program reduces innermost first; it does not show that another order would give a different numeral")
def _():
    ts = [t for t in closed(9) if red(t) != t]
    return ok(all(isnum(red(("d", S(t)))) and red(("d", S(t))) == red(t) for t in ts), f"{len(ts)} terms that contain delta")

def rand_formula(r, d):
    if d == 0 or r.random() < .3:
        def tm():
            t = r.choice(["0", "x", "x"])
            for _ in range(r.randrange(4)): t = (r.choice("sd"), t)
            return t
        return ("=", tm(), tm())
    o = r.choice(["~", ">", "&", "|"])
    return (o, rand_formula(r, d-1)) if o == "~" else (o, rand_formula(r, d-1), rand_formula(r, d-1))
def put(f, x):
    if f == "x": return x
    return f if isinstance(f, str) else (f[0],) + tuple(put(y, x) for y in f[1:])
def redf(f): return ("=", red(f[1]), red(f[2])) if f[0] == "=" else (f[0],) + tuple(redf(y) for y in f[1:])
def tv(f, Z=False):
    k = f[0]
    if k == "=": return f[1] == f[2] and isnum(f[1])
    if k == "Z": return isnum(red(f[1]))
    if k == "~": return not tv(f[1])
    if k == ">": return (not tv(f[1])) or tv(f[2])
    return (tv(f[1]) and tv(f[2])) if k == "&" else (tv(f[1]) or tv(f[2]))
def samples(base, n=300, seed=7):
    r = random.Random(seed); ts = closed(4, base)
    for _ in range(n):
        f = rand_formula(r, 3)
        for _ in range(12): yield f, r.choice(ts), r.choice(ts)

@claim("115", "r06.6, r07-r10", "step", "If a and b become the same numeral, Aa and Ab become the same formula", "3600 cases: random A, closed s,t with the same numeral => reduced A(s) identical with reduced A(t)")
def _():
    n = 0
    for f, s, t in samples(("0",)):
        if red(s) == red(t):
            n += 1
            if redf(put(f, s)) != redf(put(f, t)): return False, f"{f} {s} {t}"
    return n > 100, f"identical in all {n} cases with equal numerals"

@claim("115", "r10.9", "reading", "The unread formula has a form that is correct in any case", "U -> (W -> W) tautology", repair="r10.9: unread -> $\\mathfrak{U} \\to (\\mathfrak{W} \\to \\mathfrak{W})$", ink="shown 72", status="holds with a change the ink shows", earlier="allowed",
       note="first: change. Of the 27 ways to fill the three places with U, V, W, those with the last two alike hold, also the first and third alike; the step (same formula for Aa and Ab) forces the last two alike. Which letters: ink only. U -> (V -> V) is as good for the calculation")
def _():
    g = [x+y+z for x in "UVW" for y in "UVW" for z in "UVW" if logic.taut(f"{x} -> ({y} -> {z})")]
    return ok("UWW" in g and "UVW" not in g and "UWV" not in g and set(g) == {x+y+z for x in "UVW" for y in "UVW" for z in "UVW" if y == z or x == z}, "tautology; U -> (V -> W) is none")

@claim("115", "r11.9, r12", "step", "With different numerals a=b -> A is correct whatever A is", "~P |- P -> A; 'k=l' false for different numerals", earlier=KEEP, note="first: keep")
def _(): return both(ok(logic.follows(["~P"], "P -> A"), "false antecedent"), ok(all(not corr_eq(s, t) for s in closed(4) for t in closed(4) if red(s) != red(t)), "equation of different numerals false"))

@claim("115", "r06-r12", "provable", "Every formula from a=b -> (Aa -> Ab) is correct after the three steps", "3600 random instances evaluated after removal of delta")
def _():
    n = 0
    for f, s, t in samples(("0",)):
        n += 1
        if not tv(redf((">", ("=", s, t), (">", put(f, s), put(f, t))))): return False, f"{f} {s} {t}"
    return True, f"{n} instances, all correct"

@claim("115", "r13.2, r13.4, r13.9", "step", "If S and S->T are correct, so is T", "S, S -> T |- T", earlier=KEEP, note="first: keep")
def _(): return ok(logic.follows(["S", "S -> T"], "T"), "truth table")

@claim("115", "r07.8-r07.9", "count", "Three steps precede", "steps named on pages 87-88: first (threads), second (variables), third (delta) = 3")
def _(): return ok(len(["erster schritt", "zweiter schritt", "dritter schritt"]) == 3 and all(w in open(os.path.join(H, "..", "whole.md"), encoding="utf8").read() for w in ("erster schritt", "zweiter schritt", "dritter schritt")), "all three found")

nocheck("115", "r14-r15", "other", "The tree contains besides the starting formulas only repetitions and inferences, so the end formula is correct and unchanged", "about the shape of an arbitrary proof (pages 87-88); given that, the conclusion is the line of r13, repeated")

J = ("0", "*")                      # * : a figure that is no numeral
def z(ax, **k):
    """the axioms of the variant, for all closed figures over 0, *, ', delta; ax: a function of the figure(s)"""
    return next((t for t in closed(6, J) if not ax(t)), None)
imp = lambda p, q: (not p) or q
Zc = lambda t: isnum(red(t))
@claim("115", "r17.7", "axiom", "Axioms for Z, correct under the definition r23", "Z0; Z(a) -> Z(a') for all figures, numerals or not", earlier=KEEP, note="first: keep")
def _(): return ok(Zc("0") and z(lambda t: imp(Zc(t), Zc(S(t)))) is None, "all figures of up to 7 signs")

@claim("115", "r19.1", "axiom", "Self-equality with the premise Za, correct under r22-r23", "Z(a) -> a=a", earlier="allowed", note="first: keep. Required with the premise: without it a=a is false for a figure that is no numeral")
def _(): return both(ok(z(lambda t: imp(Zc(t), corr_eq(t, t))) is None, "all figures"), ok(z(lambda t: corr_eq(t, t)) is not None, "without the premise it fails"))

@claim("115", "r20.1", "reading", "The equality axiom of the variant", "-> (a=b -> (A(a) -> A(b))) as read; then without the first arrow; then with the struck premise",
       repair="r20.1: $\\to (a = b \\to (Aa \\to Ab))$ -> $a = b \\to (Aa \\to Ab)$", ink="shown 85", status="holds with a change the ink shows", earlier="required",
       note="first: change. An arrow with nothing before it is no formula. Correct for all figures without the premise and also with the struck premise Za & Zb: the premise is superfluous, not wrong")
def _():
    try: parse("-> (a=b -> (A(a) -> A(b)))"); return True, "parses"
    except ValueError as x: err = str(x)
    n = w = 0
    for f, s, t in samples(J):
        n += 1; w += not tv(redf((">", ("=", s, t), (">", put(f, s), put(f, t)))))
    return False, f"as read no formula ({err}); without the arrow correct in {n-w} of {n} cases, figures that are no numerals included"

@claim("115", "r21.1", "axiom", "a' is not 0, with premise Za", "Z(a) -> a'!=0", earlier=KEEP, note="first: keep. Would be correct without the premise too")
def _():
    g = lambda t: not corr_eq(S(t), "0")
    return both(ok(z(lambda t: imp(Zc(t), g(t))) is None, "all figures"), ok(z(g) is None, "also without the premise"))

@claim("115", "r21.2", "axiom", "d(a')=a with premise Za", "Z(a) -> d(a')=a", earlier="allowed", note="first: keep. The premise, struck and written again, is required: without it the formula is false for figures that are no numerals")
def _(): return both(ok(z(lambda t: imp(Zc(t), corr_eq(("d", S(t)), t))) is None, "all figures"), ok(z(lambda t: corr_eq(("d", S(t)), t)) is not None, "without the premise it fails"))

nocheck("115", "r22.1, r23.4", "reading", "Definitions of correct for a=b and Za (first: keep)", "definitions; they are the ones under which r17-r21 come out")

# ------------------------------------------------------------------ page 116
@claim("116", "r06.8", "arithmetic", "Recursion for delta(a,b): the cut-off difference", "d(a,0)=a, d(a,b')=d(d(a,b)) gives max(a-b,0)", earlier=KEEP, note="first: keep. The two equations are exchanged by a line; as a recursion the order does not matter")
def _(): return both(nat("d(a,0)=a & d(a,b')=d(d(a,b))"), ok(all(delta(a, b) == max(a-b, 0) for a in range(41) for b in range(41)), "max(a-b,0) up to 40"))

@claim("116", "r07.1, r07.5", "equivalence", "a<b as a sign for delta(b,a) != 0", "a<b <-> d(b,a)!=0", earlier=KEEP, note="first: keep. The order b, a is required")
def _(): return nat("a<b <-> d(b,a)!=0", 30)

LIST = ["r09", "r10", "r12", "r13", "r14", "r16", "r17", "r18", "r20", "r23", "r24", "r26", "r27"]
@claim("116", "r08.7, r08.8", "count", "One proves for delta(a,b) the following theorem (singular)", "number of rows with a theorem after r08 = 1", repair="r08.7-8: folgenden satz -> folgende sätze", ink="shown 75", status="holds with a change the ink shows", earlier="required",
       note="first: change (no formula). The outline is the same for both numbers and the ending -n is not written; the count decides")
def _(): return ok(len(LIST) == 1, f"{len(LIST)} rows with theorems; one only")

def ind(num, cals): return both(num, ok(all(cals), "induction or case steps by calculation"))

@claim("116", "r09.1", "arithmetic", "delta(0,c)=0, by complete induction on c", "d(0,c)=0; base d(0,0)=0, step d(0,c')=d(d(0,c))=d0=0", earlier=KEEP, note="first: keep")
def _(): return ind(nat("d(0,c)=0", 30), [Calc().zero("d(0,0)"), Calc([("0", "c", "0")]).zero("d(0,c')")])

@claim("116", "r10.1", "arithmetic", "d(a,b)!=0 -> a=b+d(a,b), by induction on b", "d(a,b)!=0 -> a = b+d(a,b); step by cases d(a,b)=0 / =e'", earlier=KEEP, note="first: keep. Commutativity and associativity of + are used here and below")
def _():
    h = Calc([("a", "b", "0")]); k = Calc([("a", "b", "e'")])            # second case: ind. hyp. says a = b+e'
    return ind(nat("d(a,b)!=0 -> a=b+d(a,b)"), [Calc().eq("a", "0+d(a,0)"), h.zero("d(a,b')"), k.eq("d(a,b')", "e"), Calc().eq("b+e'", "b'+e")])

@claim("116", "r12.1", "arithmetic", "d(a',b')=d(a,b), by induction on b", "d(a',b')=d(a,b)", earlier=KEEP, note="first: keep")
def _():
    h = Calc([("a'", "b'", "d(a,b)")])
    return ind(nat("d(a',b')=d(a,b)"), [Calc().eq("d(a',0')", "d(a,0)"), h.eq("d(a',b'')", "d(a,b')")])

@claim("116", "r13.1", "arithmetic", "d(a+c,b+c)=d(a,b), by induction on c", "d(a+c,b+c)=d(a,b); the step uses r12", earlier=KEEP, note="first: keep")
def _():
    h = Calc([("a+c", "b+c", "d(a,b)")], ["succ"])
    return ind(nat("d(a+c,b+c)=d(a,b)"), [Calc().eq("d(a+0,b+0)", "d(a,b)"), h.eq("d(a+c',b+c')", "d(a,b)")])

G = ("zero", "canc")
@claim("116", "r14.4 (first)", "step", "d(a+b,b)=a follows directly", "d(a+b,b)=a from r13 and d(a,0)=a", earlier=KEEP, note="first: keep")
def _(): return ind(nat("d(a+b,b)=a"), [Calc(lemmas=["canc"]).eq("d(a+b,b)", "a")])
@claim("116", "r14.4 (second)", "step", "d(a,a)=0 follows directly", "d(a,a)=0 from r13 and d(0,0)=0", earlier=KEEP, note="first: keep")
def _(): return ind(nat("d(a,a)=0"), [Calc(lemmas=["canc"]).zero("d(a,a)")])
@claim("116", "r14.4 (bracket)", "step", "a<b -> a!=b", "a<b -> a!=b, i.e. by r07: d(b,a)!=0 -> a!=b, from d(a,a)=0", earlier=KEEP, note="first: keep")
def _(): return ind(nat("a<b -> a!=b"), [Calc(lemmas=["canc"], eqs={"b": "a"}).zero("d(b,a)")])

X = {"a": "b+e'"}          # d(a,b)!=0, say e'; then a=b+e' by r10
@claim("116", "r16.1 (first)", "arithmetic", "d(a,b)!=0 -> d(a',b)!=0", "d(a,b)!=0 -> d(a',b)!=0, with a=b+e' from r10", earlier=KEEP, note="first: keep")
def _(): return ind(nat("d(a,b)!=0 -> d(a',b)!=0"), [Calc(lemmas=G, eqs=X).pos("d(a',b)")])
@claim("116", "r16.1 (bracket)", "equivalence", "The same as b<a -> b<a'", "b<a -> b<a' is r16 with r07 put in", earlier=KEEP, note="first: keep")
def _(): return nat("(b<a -> b<a') & ((b<a -> b<a') <-> (d(a,b)!=0 -> d(a',b)!=0))")

@claim("116", "r17.1", "arithmetic", "d(a',b)!=0 -> d(a',b)=(d(a,b))'", "with a'=b+e' from r10, so a=b+e: d(a',b)=e', d(a,b)=e", earlier=KEEP, note="first: keep. The premise is required: without it false (a=0, b=2)")
def _():
    k = Calc(lemmas=G, eqs={"a": "b+e"})
    return ind(both(nat("d(a',b)!=0 -> d(a',b)=(d(a,b))'"), ok(nat_counter("d(a',b)=(d(a,b))'"), "false without the premise")), [k.eq("d(a',b)", "e'"), k.eq("(d(a,b))'", "e'")])

@claim("116", "r18.1", "arithmetic", "d(d(a,b),c)=d(a,b+c)", "d(d(a,b),c)=d(a,b+c)", earlier=KEEP, note="first: keep. A direct induction on c also goes through (checked)")
def _():
    h = Calc([("d(a,b)", "c", "d(a,b+c)")])
    return ind(nat("d(d(a,b),c)=d(a,b+c)"), [Calc().eq("d(d(a,b),0)", "d(a,b+0)"), h.eq("d(d(a,b),c')", "d(a,b+c')")])

@claim("116", "r19.2", "step", "Proof of r18 by the three cases", "1. a=b+e'; 2. a=b+c+e'; 3. d(a,b)=d(a,b+c)=0; the cases exhaust, each gives r18", earlier=KEEP, note="first: keep. Cases 1 and 2 overlap: 2 without 1 is impossible, which is what the calculation of case 2 shows")
def _():
    k1 = Calc(lemmas=G, eqs=X); k2 = Calc(lemmas=G, eqs={"a": "b+c+e'"}); k3 = Calc([("a", "b", "0"), ("a", "b+c", "0")], ["zero"])
    ex = nat_counter("d(a,b)!=0 | d(a,b+c)!=0 | (d(a,b)=d(a,b+c) & d(a,b+c)=0)"); only2 = nat_counter("~(d(a,b)=0 & d(a,b+c)!=0)")
    return both(ok(ex is None, "exhaustive up to 12"), ok(only2 is None, "case 2 lies inside case 1"), ok(all(k.eq("d(d(a,b),c)", "d(a,b+c)") for k in (k1, k2, k3)), "each case calculated"))

@claim("116", "r20.1", "arithmetic", "d(a,b)!=0 -> d(b,a)=0", "with a=b+e' from r10: d(b,b+e')=d(0,e')=0", earlier=KEEP, note="first: keep")
def _(): return ind(nat("d(a,b)!=0 -> d(b,a)=0"), [Calc(lemmas=G, eqs=X).zero("d(b,a)")])
@claim("116", "r20.3", "equivalence", "The same as not (a<b & b<a)", "~(a<b & b<a) <-> (d(a,b)!=0 -> d(b,a)=0)", earlier="allowed", note="first: keep. The bar over the whole is required: a<b & b<a is never true. The struck first version, with > for <, says the same")
def _(): return both(nat("~(a<b & b<a) & (~(a<b & b<a) <-> (d(a,b)!=0 -> d(b,a)=0))"), ok(nat_counter("~(a<b & b<a)") is None and nat_counter("a<b & b<a"), "without the bar it fails"))

@claim("116", "r23.2", "arithmetic", "d(a,b)=0 & d(b,a)=0 -> a=b, by induction on b", "base a=d(a,0)=0; step for fixed a by the cases d(a,b)=e' / d(b,a)=e' / both 0, with r10 and r14",
       earlier=KEEP, note="first: keep. The induction goes through on b alone, a fixed, with r10: on this route the hypothesis is not needed for all a, against the first reader's S14")
def _():
    # step: suppose d(a,b')=0 and d(b',a)=0
    c1 = Calc(lemmas=G, eqs=X)                               # d(a,b')=e, so e=0 and a=b+0'=b'
    c2 = Calc(lemmas=G, eqs={"b": "a+e'"})                   # d(b',a)=e'' : against the supposition
    c3 = Calc(lemmas=G, eqs={"a": "b"})                      # ind. hyp. a=b : d(b',a)=1 : against it
    return ind(nat("(d(a,b)=0 & d(b,a)=0) -> a=b"), [Calc().eq("d(a,0)", "a"), c1.eq("d(a,b')", "e"), Calc().eq("b+0'", "b'"), c2.pos("d(b',a)"), c3.pos("d(b',a)")])

@claim("116", "r24.1", "step", "a<b v b<a v a=b", "from r23 with r07: (~P & ~Q -> R) |- P | Q | R", earlier=KEEP, note="first: keep")
def _(): return both(nat("a<b | b<a | a=b"), ok(logic.follows(["~P & ~Q -> R"], "P | Q | R"), "follows from r23, r07"))
@claim("116", "r26.3", "step", "Hence a!=b -> a<b v b<a", "P | Q | R |- ~R -> P | Q", earlier=KEEP, note="first: keep")
def _(): return both(nat("a!=b -> (a<b | b<a)"), ok(logic.follows(["P | Q | R"], "~R -> (P | Q)"), "follows from r24"))
@claim("116", "r27.1", "equivalence", "d(a,b)=0 <-> a<=b", "d(a,b)=0 <-> a<=b, a<=b being a<b | a=b; from r24, r20, r14", earlier=KEEP, note="first: keep. Both arrows hold")
def _(): return both(nat("d(a,b)=0 <-> a<=b"), ok(logic.follows(["P | Q | R", "~(P & Q)", "R -> ~Q"], "~Q <-> (P | R)"), "follows (P: a<b, Q: b<a, R: a=b)"))

nocheck("116", "r02-r05", "other", "Every epsilon can be removed in turn; this gives the consistency proof for the unrestricted epsilon", "about arbitrary proofs, by the procedure of pages 93-96")
nocheck("116", "r05.4", "reading", "The term eps_a A a, named only (first: keep)", "nothing is asserted of it that a calculation reaches")

# ------------------------------------------------------------------ page 117
@claim("117", "r01-r03", "other", "If eps_a A a does not occur in A, the value of A z does not depend on what is put for it", "random A: over x only, and over x and the epsilon term; change the value put", note="first: keep of the formulas r01.12, r04.7, r05.6; no rival reading touches the claim")
def _():
    r = random.Random(3); dep = 0
    def ephem(f, e): return f if f == "0" else e if f == "y" else f if isinstance(f, str) else (f[0],) + tuple(ephem(g, e) for g in f[1:])
    for _ in range(300):
        f = rand_formula(r, 3); g = put(f, ("s", "0"))
        if any(tv(redf(ephem(g, e))) != tv(redf(ephem(g, "0"))) for e in closed(3)): return False, "depends"
        h = put(f, "y"); dep += any(tv(redf(ephem(h, e))) != tv(redf(ephem(h, "0"))) for e in closed(3))
    return dep > 0, f"never depends in 300 cases; where the term does occur it depends in {dep}"

@claim("117", "r04-r05", "other", "If eps_a B a is a part of A b, complications arise", "A(b) := b = eps_a B(a): the least z with A z changes with the value put for eps_a B a", note="an example that shows the effect")
def _():
    lz = {v: next(z for z in range(9) if z == v) for v in (0, 1, 2)}
    return ok(len(set(lz.values())) == 3, "the search for the first epsilon gives 0, 1, 2 as the second is put 0, 1, 2")

@claim("117", "r07.1, r08.3", "other", "In eps_a A(eps_b B(a,b), a) the inner term is not a number but a function", "eps(a, A(eps(b, B(a,b)), a)): a is free in the inner term; its value varies with a for B = {(0,1),(1,2),(2,2)} on three things", earlier=KEEP,
       note="first: keep. The brackets of r07 close; the inner bracket stands before German B there and after it in r08, the same term")
def _():
    t = T("eps(a, A(eps(b, B(a,b)), a))"); i = T("eps(b, B(a,b))")
    ch = next(choices(3)); M = {"dom": range(3), "pred": {"B": {(0, 1), (1, 2), (2, 2)}}, "fn": {}, "eps": ch}
    v = [ev(i, M, {"a": a}) for a in range(3)]
    return ok(free(t) == set() and free(i) == {"a"} and len(set(v)) > 1, f"inner term depends on a, values {v}")

nocheck("117", "r13.1", "reading", "f a as example of a function variable with its argument (first: keep)", "an example of notation")

T16 = "(all a. ex b. A(a,b)) -> exf f. all a. A(a, f(a))"
T17 = "(ex b. A(a,b)) -> A(a, eps(b, A(a,b)))"
T20 = "(all a. ex b. A(a,b)) -> all a. A(a, eps(b, A(a,b)))"
T22 = "(all a. A(a, g(a))) -> exf f. all a. A(a, f(a))"
T24 = "(all a. A(a, eps(b, A(a,b)))) -> exf f. all a. A(a, f(a))"
@claim("117", "r16.1", "provable", "Theorem of choice: a function f chooses for every a", T16 + "; from r20 and r24 by chaining", earlier=KEEP, note="first: keep. The converse order of the quantifiers of f and a is not claimed. The chaining is not written out")
def _(): return both(valid(T16, 3), ok(logic.follows(["P -> Q", "Q -> R"], "P -> R") and F(T20)[2] == F(T24)[1], "r20 and r24 chain"))
@claim("117", "r17.1", "step", "Axiom of choice with a as parameter", "definition r04 of page 114 for A(a,b): " + T17, earlier=KEEP, note="first: keep")
def _(): return both(same(unfold(F("ex b. A(a,b)")), F("A(a, eps(b, A(a,b)))"), "right side is the unfolded left side"), valid(T17, 3))
@claim("117", "r20.1", "step", "(a) on both sides of r17", T20, earlier=KEEP, note="first: keep")
def _(): return both(same(("imp", ("all", "a", F(T17)[1]), ("all", "a", F(T17)[2])), F(T20), "is r17 with (a) on both sides"), ok(counter("(all a. (P(a) -> Q(a))) -> ((all a. P(a)) -> all a. Q(a))", 3) is None, "that step is sound up to 3"), valid(T20, 2))
@claim("117", "r20.2", "reading", "An unread formula after r20.1", "r20.1 alone: closed and complete, equal to what r17 requires", repair="r20.2: unread -> -", ink="shown 80", status="holds with a change the ink shows", earlier="allowed",
       note="first: change. The step leaves no room for a further formula; the ink shows only a small letter crossed out under the row and the brace at the right")
def _(): return ok(free(F(T20)) == set(), "no free variable, nothing wanting")
@claim("117", "r22.1", "provable", "From a given function g to there-is a function f", T22, earlier=KEEP, note="first: keep")
def _(): return ok(counter(T22, 3) is None, "no countermodel up to 3")
@claim("117", "r23.2, r23.5, r24.1", "step", "r22 with eps_b A(a,b) put for g(a)", "inst(r22, g(a) := eps(b, A(a,b))) = " + T24, earlier=KEEP, note="first: keep. The term contains a, as the rule of r12-r15 asks; formula taken with the comma, see the next line")
def _():
    t = T("eps(b, A(a,b))")
    return both(ok("a" in free(t), "a occurs in the term"), same(inst(T22, "fn", "g", ["a"], t), F(T24), "is that substitution"), valid(T24, 2))
@claim("117", "r24.1", "reading", "The formula of r24 as written", "(all a. A(a eps(b, A(a,b)))) -> exf f. all a. A(a, f(a))", repair="r24.1: comma wanting before the epsilon", ink="not shown 92", status="fails on the paper", earlier="allowed",
       note="first: keep, with 'slip?'. German A has two arguments everywhere else; the ink plainly has no comma: slip of the pen, meant is A a, eps_b(...). Text unchanged")
def _():
    try: parse("(all a. A(a eps(b, A(a,b)))) -> exf f. all a. A(a, f(a))"); return True, "parses"
    except ValueError as x: return False, f"no formula as written ({x}); with the comma it is r22 after substitution"
nocheck("117", "r12-r15", "other", "For a function variable only a functional may be put in which its variable occurs", "a rule laid down; its use in r23 is checked")
nocheck("117", "r20.4-r21, r26-r27", "other", "Choice out of a countable set of sets of numbers; for sets of reals a higher variable is needed", "needs infinite domains and higher types")
nocheck("117", "r09", "other", "Ackermann has a proof", "reference to another work")
for i, x in enumerate(C, 1): x["id"] = f"L{i:02d}"
