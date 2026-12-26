"""Claims of pages 89, 90, 92, 93. Each entry: ledger metadata and a function returning (ok, what was computed)."""
import os, sys, itertools
from fractions import Fraction as Q
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
from logic import *

C = []
# First version of these lines: a quantified antecedent stood without brackets, e.g. "ex x. A(x) -> all x. A(x)".  In logic.py the
# scope of a quantifier runs to the end, while on the page (Ex) binds only the prime formula after it.  Corrected once.
SCOPE = {"L09", "L10", "L11", "L12", "L18", "L22", "L25", "L33", "L40", "L41", "L44", "L49", "L50", "L54", "L55"}
FAILED_FIRST = {"L11", "L18", "L22", "L40", "L41", "L44", "L49", "L50", "L55"}


def claim(page, place, kind, says, given, status="holds as read", repair="-", ink="-", earlier="-", note="-"):
    def deco(f):
        C.append(dict(id=f"L{len(C)+1:02d}", page=page, place=place, kind=kind, says=says, given=given, repair=repair,
                      ink=ink, status=status, earlier=earlier, note=note, fn=f))
        return f
    return deco


def nocheck(page, place, kind, says, note, earlier="-"):
    claim(page, place, kind, says, "-", status="not checkable", earlier=earlier, note=note)(None)


def subsets(s):
    s = list(s)
    return [frozenset(c) for r in range(len(s) + 1) for c in itertools.combinations(s, r)]


def sets_agree(formula, meaning, nmax, arity=(1, 1)):
    """formula (closed, in P and Q) is true iff meaning(D, P, Q), for all P, Q on domains of 1..nmax elements"""
    f = parse(formula); cnt = 0
    for n in range(1, nmax + 1):
        D = list(range(n)); pa = subsets(itertools.product(D, repeat=arity[0]))
        qa = subsets(itertools.product(D, repeat=arity[1])) if arity[1] else [frozenset()]
        for P in pa:
            for Qs in qa:
                cnt += 1
                if holds(f, D, {"P": P, "Q": Qs}, {}) != meaning(D, P, Qs):
                    return False, f"differs on {n} elements"
    return True, f"{cnt} interpretations on 1..{nmax} elements agree"


def valid(s, n):
    m = valid_upto(s, n)
    return m is None, f"no countermodel up to {n}" if m is None else f"countermodel on {m[0]} elements"


def expand(f, k, env=None):
    """k-fold expansion: all -> conjunction, ex -> disjunction over 1..k; P(1,2) -> variable P_1_2"""
    f = parse(f) if isinstance(f, str) else f; env = env or {}
    if f[0] == "pred":
        return ("var", f[1] + "".join("_" + str(env[a]) for a in f[2]))
    if f[0] in ("all", "ex"):
        g = None
        for d in range(1, k + 1):
            h = expand(f[2], k, {**env, f[1]: d}); g = h if g is None else ("and" if f[0] == "all" else "or", g, h)
        return g
    return (f[0],) + tuple(expand(x, k, env) for x in f[1:])


# ---- page 89
@claim("089", "r00-r02", "equivalence", "Negation, conjunction, disjunction correspond to complement, intersection, union of the sets of things for which the functions are true",
       "{a: ~P(a)} = D-P, {a: P(a)&Q(a)} = P meet Q, {a: P(a)|Q(a)} = P join Q")
def _():
    n = 0
    for k in range(1, 5):
        D = list(range(k)); S = subsets((d,) for d in D); full = frozenset((d,) for d in D)
        for P in S:
            for R in S:
                n += 1
                ext = lambda s: frozenset((d,) for d in D if holds(s, D, {"P": P, "Q": R}, {"a": d}))
                if (ext("~P(a)"), ext("P(a) & Q(a)"), ext("P(a) | Q(a)")) != (full - P, P & R, P | R):
                    return False, "differs"
    return True, f"{n} pairs of sets on 1..4 elements agree; pointwise by truth table, so general"


@claim("089", "r03-r04", "equivalence", "(x)(Phi(x)->Psi(x)) is true if and only if phi is a subset of psi", "all x. (P(x) -> Q(x))  iff  P subset Q")
def _(): return sets_agree("all x. (P(x) -> Q(x))", lambda D, P, R: P <= R, 4)


@claim("089", "r04.6+", "reading", "Formula at the right margin, missing in the transcription; the page says nothing of it", "ex x. (P(x) & Q(x))  iff  P meet Q not empty", earlier="allowed",
       note="first: no claim depends on it; as read it is the third relation between two sets (they meet) and fits between subset and equality; not required by any calculation")
def _(): return sets_agree("ex x. (P(x) & Q(x))", lambda D, P, R: bool(P & R), 4)


@claim("089", "r05-r06", "equivalence", "(x)(Phi(x)~Psi(x)) is true if and only if phi is identical with psi", "all x. (P(x) <-> Q(x))  iff  P = Q")
def _(): return sets_agree("all x. (P(x) <-> Q(x))", lambda D, P, R: P == R, 4)


@claim("089", "r07", "count", "To a logical function of two arguments corresponds a set of (ordered) pairs", "number of truth-valued functions on D x D = number of subsets of D x D, the correspondence one to one", note="ordered pairs are needed: with unordered pairs the counts differ from two elements on")
def _():
    for n in (1, 2, 3):
        pairs = list(itertools.product(range(n), repeat=2))
        im = {frozenset(p for p, b in zip(pairs, bits) if b) for bits in itertools.product((0, 1), repeat=n * n)}
        if im != set(subsets(pairs)) or len(im) != 2 ** (n * n):
            return False, f"n={n}"
    return True, "one to one for 1..3 elements (2, 16, 512); unordered pairs would give 2, 8, 64"


@claim("089", "r08-r10", "equivalence", "To the function <(a,b) on 1,2,3,... corresponds the set of the pairs (m,n) in which m is smaller than n", "{(a,b): a<b} = {(m,n): m<n} on 1..60; order of the places kept",
       note="infinite domain: compared on an initial segment, where the definition is the same term by term")
def _():
    R = range(1, 61); lt = {(a, b) for a in R for b in R if b - a in R}
    want = {(m, n) for n in R for m in range(1, n)}
    return lt == want and lt != {(n, m) for m, n in want}, f"{len(lt)} pairs agree on 1..60; the converse relation is different"


@claim("089", "r11-r13", "equivalence", "(x)(Ey)Phi(x,y) is true if and only if every thing occurs at least once as first element in the set of pairs", "all x. ex y. P(x,y)  iff  {first elements} = D")
def _():
    ok, t = sets_agree("all x. ex y. P(x,y)", lambda D, P, R: {p[0] for p in P} == set(D), 3, (2, 0))
    sec, _t = sets_agree("all x. ex y. P(x,y)", lambda D, P, R: {p[1] for p in P} == set(D), 3, (2, 0))
    return ok and not sec, t + "; with 'second element' it would fail"


nocheck("089", "r16-r17", "other", "Validity is not decidable without further ado here; from case to case it is a problem", "a remark on the state of the question; the undecidability theorem is later and not a computation")


def dual(cond):
    fs = ["(all x. P(x)) -> ex x. P(x)", "(ex x. P(x)) -> all x. P(x)", "all x. all y. (R(x,y) & P(x) -> R(x,y))", "ex x. P(x)", "ex x. (P(x) & ~P(x))", "all x. ex y. R(x,y)", "ex x. ex y. (~P(x) | P(y))"]
    for i in range(256):
        T = [bool(i >> j & 1) for j in range(8)]; N = [not t for t in T]
        if not cond(all(T), any(T), all(N), any(N)):
            return False, f"truth function {i}"
    for s in fs:
        for k in (1, 2):
            v = [[], []]
            for j, g in enumerate((s, f"~({s})")):
                f = parse(g)
                v[j] = [holds(f, d, i, e) for d, i, e in __import__("logic")._structures(f, k, 10 ** 6)]
            if not cond(all(v[0]), any(v[0]), all(v[1]), any(v[1])):
                return False, s
    return True, "all 256 truth functions of 3 letters and 7 predicate formulas on 1 and 2 elements"


@claim("089", "r18", "step", "If a formula is valid, its negation is not satisfiable", "valid(F) -> not satisfiable(~F)")
def _(): return dual(lambda v, s, nv, ns: (not v) or not ns)


@claim("089", "r18-r19", "step", "If a formula is satisfiable, its opposite (negation) is not valid", "satisfiable(F) -> not valid(~F)", note="'Gegenteil' has to be the contradictory; both statements hold also conversely (see the line for page 92, r20)")
def _(): return dual(lambda v, s, nv, ns: (not s) or not nv)


# ---- page 90
@claim("090", "r02", "domain", "Validity depends on the domain of individuals", "(ex x. P(x)) -> all x. P(x) holds on 1 element, fails on 2", note="example taken from page 93, r08; the page gives none")
def _():
    s = "(ex x. P(x)) -> all x. P(x)"
    return valid_upto(s, 1) is None and valid_upto(s, 2) is not None, "valid on 1 element, countermodel on 2"


@claim("090", "r02-r03", "equivalence", "For finite domains validity comes back to 'k-zaehlig identisch'", "valid on k elements iff the expansion over 1..k is a tautology, k = 1,2,3")
def _():
    fs = ["(all x. P(x)) -> ex x. P(x)", "(ex x. P(x)) -> all x. P(x)", "all x. all y. (~P(x) | P(y))", "ex x. ex y. (~P(x) | P(y))", "all x. all y. (R(x,y) & P(x) -> R(x,y))",
          "(ex x. all y. R(x,y)) -> all y. ex x. R(x,y)", "(all y. ex x. R(x,y)) -> ex x. all y. R(x,y)"]
    n = 0
    for s in fs:
        f = parse(s)
        for k in (1, 2, 3):
            sem = all(holds(f, d, i, e) for d, i, e in __import__("logic")._structures(f, k, 10 ** 6))
            if sem != taut(expand(s, k)):
                return False, f"{s} k={k}"
            n += 1
    return True, f"{n} cases (7 formulas, k=1,2,3) agree"


@claim("090", "r06", "axiom", "Axiom x = x", "x = x")
def _(): return valid("x = x", 4)


def eq(cons, n):
    ok, t = valid(f"x = y -> ({cons})", n)
    bad, u = valid(cons, 2)
    return ok and not bad, f"{t}; without the antecedent: {u}"


N8 = "with = as identity; on the paper only the part from the first arrow on is written, under the arrow of r07; the first reader kept the antecedent: computed both ways, the consequent alone has a countermodel"


@claim("090", "r07", "axiom", "Equality axiom for Pu", "x = y -> (Pu(x) -> Pu(y))")
def _(): return eq("Pu(x) -> Pu(y)", 3)


@claim("090", "r08", "axiom", "Equality axiom for Gr", "x = y -> (Gr(x) -> Gr(y))", earlier="required", note="first: " + N8)
def _(): return eq("Gr(x) -> Gr(y)", 3)


@claim("090", "r09", "axiom", "Equality axiom for Inc, first place", "x = y -> (Inc(x,z) -> Inc(y,z))", earlier="required", note="first: " + N8)
def _(): return eq("Inc(x,z) -> Inc(y,z)", 3)


@claim("090", "r10", "axiom", "Equality axiom for Inc, second place", "x = y -> (Inc(z,x) -> Inc(z,y))", earlier="required", note="first: " + N8)
def _(): return eq("Inc(z,x) -> Inc(z,y)", 3)


AX = ["all x. D(x,x)", "all x. all y. (D(x,y) -> (A(x) -> A(y)))", "all x. all y. (D(x,y) -> (B(x) -> B(y)))",
      "all x. all y. all z. (D(x,y) -> (C(x,z) -> C(y,z)))", "all x. all y. all z. (D(x,y) -> (C(z,x) -> C(z,y)))"]


@claim("090", "r06-r10 with r23", "other", "Not on the page (first reader and lecture account): with = replaced by a variable the five axioms do not give the symmetry of =; adding x=y -> (x=z -> y=z) does",
       "five axioms in A,B,C,D without D(x,y) -> D(y,x): model on 2 elements; with the sixth axiom none on 1..3",
       note="confirms the remark; the page does not call the list complete, so this is an incompleteness of the example, not an error; the program finds the model by itself")
def _():
    D = [0, 1]; sym = "all x. all y. (D(x,y) -> D(y,x))"; model = None
    P1 = subsets((d,) for d in D); P2 = subsets(itertools.product(D, repeat=2))
    for A, B, Cc, E in itertools.product(P1, P1, P2, P2):
        I = {"A": A, "B": B, "C": Cc, "D": E}
        if all(holds(a, D, I, {}) for a in AX) and not holds(sym, D, I, {}):
            model = I; break
    six = "((all x. D(x,x)) & (all x. all y. all z. (D(x,y) -> (D(x,z) -> D(y,z))))) -> all x. all y. (D(x,y) -> D(y,x))"
    return model is not None and valid_upto(six, 3) is None, "model without symmetry on 2 elements found; with the sixth axiom no countermodel up to 3 (put z = x)"


@claim("090", "r12-r13", "arithmetic", "Not on the page (first reader): the drawing is the figure of Pappus, the three marked crossings lie on a line", "x,y,z on one line, u,v,w on another; xv.yu, xw.zu, yw.zv collinear, exact fractions",
       note="the page names nothing; the drawing joins x-v, x-w, y-u, y-w, z-u, z-v and marks one crossing for each of the three pairs, as the theorem has them; collinearity is a theorem of the ordinary plane, not a consequence of the axioms listed")
def _():
    cr = lambda a, b: (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]); n = 0
    for x, y, z in itertools.combinations(range(1, 7), 3):
        for u, v, w in itertools.combinations(range(1, 7), 3):
            X, Y, Z = [(Q(t), Q(10) + Q(t, 4), Q(1)) for t in (x, y, z)]; U, V, W = [(Q(t), Q(t, 9), Q(1)) for t in (u, v, w)]
            p, q, r = [cr(cr(*a), cr(*b)) for a, b in (((X, V), (Y, U)), ((X, W), (Z, U)), ((Y, W), (Z, V)))]
            c = cr(p, q)
            if sum(i * j for i, j in zip(c, r)) != 0:
                return False, "not collinear"
            n += 1
    return True, f"{n} rational configurations, all collinear"


nocheck("090", "r15-r17", "equivalence", "S derivable from A1..Ak by the predicate calculus is equivalent to derivability of A1 & ... & Ak -> S", "a statement about all derivations (deduction theorem); its semantic counterpart is the next line, the need for the condition the one after")


@claim("090", "r17", "equivalence", "Counterpart for truth values: S follows from A1, A2 if and only if A1 & A2 -> S is identical", "all truth functions A1,A2,S of 2 letters: consequence iff tautology of the implication")
def _():
    n = 0
    for a, b, s in itertools.product(range(16), repeat=3):
        cons = all(s >> i & 1 for i in range(4) if a >> i & 1 and b >> i & 1)
        im = all(value("A & B -> S", {"A": a >> i & 1, "B": b >> i & 1, "S": s >> i & 1}) for i in range(4)) if n < 4096 else None
        n += 1
        if cons != im:
            return False, "differs"
    return True, f"{n} triples agree"


@claim("090", "r18", "step", "Condition: the axioms must contain no free variables", "A(a) valid on D implies all x. A(x), but A(a) -> all x. A(x) has a countermodel; for closed all x. A(x) the implication is valid")
def _():
    m = valid_upto("A(a) -> all x. A(x)", 2)
    return m is not None and valid_upto("(all x. A(x)) -> all x. A(x)", 3) is None, f"countermodel on {m[0]} elements for the free variable: the condition is needed"


@claim("090", "r20-r23 with r05", "count", "The basic relations are replaced by variables with the same number of places", "Pu 1, Gr 1, Inc 2, = 2  against  A 1, B 1, C 2, D 2; four different letters")
def _():
    from_ = {"Pu": "Pu(x)", "Gr": "Gr(x)", "Inc": "Inc(x,y)", "=": "x,y"}; to = {"Pu": "A(x)", "Gr": "B(x)", "Inc": "C(x,y)", "=": "D(x,y)"}
    ar = lambda s: s.count(",") + 1
    return all(ar(from_[k]) == ar(to[k]) for k in to) and len({v[0] for v in to.values()}) == 4, "places agree, letters different"


nocheck("090", "r25-r26", "other", "Completeness of the rules is only tried out empirically", "a question the page leaves open; no finite computation decides it")


# ---- page 92
def patterns(nvar, sig, n):
    """for each structure of n elements: the set of value patterns of all prime formulas P(xi..) over all choices of x1..xnvar; and the pattern index of each choice"""
    prim = [(p, a) for p, k in sig for a in itertools.product(range(nvar), repeat=k)]
    rels = [(p, t) for p, k in sig for t in itertools.product(range(n), repeat=k)]
    for bits in itertools.product((0, 1), repeat=len(rels)):
        I = dict(zip(rels, bits))
        yield {c: tuple(I[p, tuple(c[i] for i in a)] for p, a in prim) for c in itertools.product(range(n), repeat=nvar)}, len(prim)


@claim("092", "r01-r02", "equivalence", "One may always assume that the formula contains no free variables", "F(a) valid iff all x. F(x) valid (same domain), F over the prime formulas P(a), R(a,a) and with one bound variable",
       note="checked as validity, in each domain separately; that the two are also derivable from one another is the rule for the all-sign (page 72)")
def _():
    n = 0
    ms = ["P(a)", "P(a) | ~P(a)", "R(a,a) -> P(a)", "(all y. R(a,y)) -> R(a,a)", "(ex y. R(a,y)) -> R(a,a)", "R(a,a) -> ex y. R(y,a)", "P(a) -> all y. P(y)"]
    for s in ms:
        g = "all x. (" + s.replace("a,", "x,").replace(",a", ",x").replace("(a)", "(x)").replace("ax", "ax") + ")"
        for k in (1, 2, 3):
            v = [all(holds(parse(t), d, i, e) for d, i, e in __import__("logic")._structures(parse(t), k, 10 ** 6)) for t in (s, g)]
            n += 1
            if v[0] != v[1]:
                return False, s
    return True, f"{n} cases agree (7 formulas, 1..3 elements)"


@claim("092", "r03-r05", "equivalence", "(x)(y)(z)A(x,y,z) without quantifiers in A is settled by A(1,2,3): valid iff A(1,2,3) is an identity", "every value pattern of the prime formulas of A(1,2,3) occurs on the domain {1,2,3}; signature P/1, R/2",
       note="the page sets the two formulas side by side; the criterion is understood from page 93. The check covers every quantifier-free A over the signature at once; = must not occur as a fixed identity in A")
def _():
    seen = set(); L = 0
    for pat, L in patterns(3, [("P", 1), ("R", 2)], 3):
        seen.add(pat[0, 1, 2])
    small = set()
    for n in (1, 2):
        for pat, L in patterns(3, [("P", 1), ("R", 2)], n):
            small.update(pat.values())
    return len(seen) == 2 ** L and len(small) < 2 ** L, f"all 2^{L}={len(seen)} patterns occur with 1,2,3 in a 3-element domain; with fewer elements only {len(small)}, so three things are needed"


@claim("092", "r06, r07, r15", "count", "Two ways to the decision problem, numbered 1 and 2", "headings numbered: r07 '1', r15 '2'")
def _():
    t = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "page092", "text.md"), encoding="utf-8").read()
    nums = [int(l.split("1:", 1)[1][0]) for l in t.splitlines() if l.startswith("r") and "1:" in l and l.split("1:", 1)[1][:1].isdigit()]
    return nums == [1, 2] and "2:Zwei" in t, f"numbered headings read from text.md: {nums}, announced: two"


nocheck("092", "r09-r11", "other", "Validity of formulas is an elementary theory of sets, also of sets of pairs, triples and so on", "a description; its exact parts are the lines for page 89")


@claim("092", "r12-r13", "equivalence", "Set empty, not empty, complement empty, complement not empty correspond in this order to the four formulas", "~ex x. P(x); ex x. P(x); all x. P(x); ~all x. P(x)")
def _():
    M = [lambda D, P, R: not P, lambda D, P, R: bool(P), lambda D, P, R: len(P) == len(D), lambda D, P, R: len(P) < len(D)]
    F = ["~ex x. P(x)", "ex x. P(x)", "all x. P(x)", "~all x. P(x)"]
    ok = [[sets_agree(f, m, 4, (1, 0))[0] for m in M] for f in F]
    return all(ok[i][j] == (i == j) for i in range(4) for j in range(4)), "each formula fits its own statement and none of the other three (1..4 elements)"


@claim("092", "r17", "equivalence", "In place of the axioms such without free variables can be (or: only such are) put", "consequences of A(a) taken as axiom = consequences of all x. A(x): same models", note="first: the doubt 'koennen' for 'nur' (r17.5) is a word no calculation decides: closed axioms do the same work under either reading", earlier="allowed")
def _():
    for s, g in (("P(a)", "all x. P(x)"), ("R(a,b) -> R(b,a)", "all x. all y. (R(x,y) -> R(y,x))"), ("P(a) -> ex y. R(a,y)", "all x. (P(x) -> ex y. R(x,y))")):
        f = parse(s)
        for k in (1, 2, 3):
            D = list(range(k))
            for P in subsets((d,) for d in D):
                for R in subsets(itertools.product(D, repeat=2)):
                    I = {"P": P, "R": R}
                    if all(holds(f, D, I, {"a": a, "b": b}) for a in D for b in D) != holds(parse(g), D, I, {}):
                        return False, s
    return True, "three axioms with free variables and their closures have the same models on 1..3 elements"


@claim("092", "r18.4-r18.10", "reading", "The mark over the A is a tilde (closed axioms), not a negation bar", "from premises A,B the formula S follows iff A & B -> S is identical; with ~A & ~B -> S this fails", earlier="required",
       note="first (keep): with bars the implication would no longer express the derivability of S from the axioms; the row photograph shows a wavy stroke over both letters, the plain A of r15 has none. Bracket and question mark round the formula in the text have no counterpart on the paper")
def _():
    good = bad = 0
    for a, b, s in itertools.product(range(16), repeat=3):
        cons = all(s >> i & 1 for i in range(4) if a >> i & 1 and b >> i & 1)
        good += cons == all(not (a >> i & 1 and b >> i & 1) or s >> i & 1 for i in range(4))
        bad += cons == all((a >> i & 1 or b >> i & 1) or s >> i & 1 for i in range(4))
    return good == 4096 and bad < 4096, f"without bars 4096 of 4096 agree, with bars {bad}"


nocheck("092", "r19", "equivalence", "Instead of derivability one may ask whether the formula is identically true", "derivable = valid is the completeness question that page 90, r25 leaves open; only 'derivable implies valid' was available")


@claim("092", "r20", "equivalence", "Validity and satisfiability are dual", "valid(F) iff not satisfiable(~F); satisfiable(F) iff not valid(~F)", note="first: the doubt 'Beziehung' for 'Bezeichnung' (r20.2) is a word; the duality holds under both")
def _(): return dual(lambda v, s, nv, ns: v == (not ns) and s == (not nv))


@claim("092", "r20", "equivalence", "Problem of dependence = problem of validity", "S follows from A (true wherever A is) iff A -> S is valid", note="holds for dependence in the wider sense of page 90, r19-r23; for derivability it needs completeness")
def _():
    ok = all(all(s >> i & 1 for i in range(8) if a >> i & 1) == all(value("A -> S", {"A": a >> i & 1, "S": s >> i & 1}) for i in range(8)) for a in range(256) for s in range(0, 256, 5))
    return ok, "256 x 52 truth functions of 3 letters agree"


@claim("092", "r21", "equivalence", "Problem of independence = problem of satisfiability", "S does not follow from A iff A & ~S is satisfiable",
       note="the page does not say which formula has to be satisfiable: A & ~S does it, A -> S does not (computed too). The second line under 'Unabhaengigkeit' is cut off at the page edge; the first reader's 'freedom from contradiction' is the case S = a contradiction")
def _():
    ok = True; other = True
    for a in range(256):
        for s in range(0, 256, 5):
            ind = any(a >> i & 1 and not s >> i & 1 for i in range(8))
            ok &= ind == any(value("A & ~S", {"A": a >> i & 1, "S": s >> i & 1}) for i in range(8))
            other &= ind == any(value("A -> S", {"A": a >> i & 1, "S": s >> i & 1}) for i in range(8))
    return ok and not other, "A & ~S agrees in all 256 x 52 cases; satisfiability of A -> S does not"


# ---- page 93
@claim("093", "r03", "provable", "Example: (x)(y)(A(x,y) & B(x) -> A(x,y)) is valid", "all x. all y. (A(x,y) & B(x) -> A(x,y))", note="valid outright: r05 is a tautology and r06 an instance of it")
def _(): return valid("all x. all y. (A(x,y) & B(x) -> A(x,y))", 3)


@claim("093", "r04", "step", "Row 4 is the matrix of row 3 with 1, 2 for x, y", "matrix of r03 with x:=1, y:=2, sign for sign", earlier="required",
       note="first (keep): the second argument of B in r03 is blotted out on the paper; with B(x,y) the instance would be B(1,2), not the B(1) of r04-r06")
def _():
    sub = lambda m: m.replace("x", "1").replace("y", "2")
    return sub("A(x,y) & B(x) -> A(x,y)") == "A(1,2) & B(1) -> A(1,2)" != sub("A(x,y) & B(x,y) -> A(x,y)"), "agrees; with B(x,y) it would not"


@claim("093", "r05", "provable", "A12 & B1 -> A12 is identically true", "A12 & B1 -> A12")
def _(): return taut("A12 & B1 -> A12"), "tautology (4 rows)"


@claim("093", "r06", "step", "Back from the identity: A(a,b) & B(a) -> A(a,b), and so on", "r06 = r05 with A(a,b), B(a) for A12, B1; binding a, b gives r03")
def _():
    r6 = "A(a,b) & B(a) -> A(a,b)"
    s = subst("A12 & B1 -> A12", {"A12": "A(a,b)", "B1": "B(a)"}) == parse(r6)
    b = parse("all x. all y. (" + "A(x,y) & B(x) -> A(x,y)" + ")")[2][2] == parse(r6.replace("a", "x").replace("b", "y"))
    return s and b and instance_of(r6, "p & q -> p") is not None, "substitution instance sign for sign; closure is r03"


@claim("093", "r07-r08", "domain", "Against this (Ex)A(x) -> (x)A(x), which is not valid", "(ex x. A(x)) -> all x. A(x)", note="PASS means: refuted, as the page says")
def _():
    m = valid_upto("(ex x. A(x)) -> all x. A(x)", 3)
    return m is not None and m[0] == 2, f"countermodel on {m[0]} elements, none on 1"


@claim("093", "r08-r09", "equivalence", "r09 is a transformation of r08", "((ex x. A(x)) -> all x. A(x)) <-> ((all x. ~A(x)) | (all y. A(y)))", note="one one-place predicate, no equality: 2 elements decide, so this is a proof")
def _(): return valid("((ex x. A(x)) -> all x. A(x)) <-> ((all x. ~A(x)) | (all y. A(y)))", 4)


@claim("093", "r09-r10", "equivalence", "r10 is the prenex form of r09", "((all x. ~A(x)) | (all y. A(y))) <-> all x. all y. (~A(x) | A(y))", note="decided by 2 elements as before; a bar over the whole disjunction or over (x) in r09 would not pass")
def _():
    ok, t = valid("((all x. ~A(x)) | (all y. A(y))) <-> all x. all y. (~A(x) | A(y))", 4)
    alt = valid_upto("((~all x. A(x)) | (all y. A(y))) <-> all x. all y. (~A(x) | A(y))", 2)
    return ok and alt is not None, t + "; with the bar over (x) in r09 it fails"


@claim("093", "r11", "provable", "~A1 v A2 is not identically true", "~A1 | A2 (matrix of r10 with 1, 2)", note="PASS means: not a tautology, as the page says")
def _(): return counter("~A1 | A2") is not None and "~A(x) | A(y)".replace("(x)", "1").replace("(y)", "2") == "~A1 | A2", f"counter {counter('~A1 | A2')}"


@claim("093", "r12", "table", "Phi(1) true, Phi(2) false is the refuting valuation", "~A1 | A2 false exactly at A1=T, A2=F; on {1,2} this function refutes r08, r09, r10")
def _():
    bad = [(a, b) for a in (True, False) for b in (True, False) if not value("~A1 | A2", {"A1": a, "A2": b})]
    r = [holds(s, [1, 2], {"A": {(1,)}}, {}) for s in ("(ex x. A(x)) -> all x. A(x)", "(all x. ~A(x)) | (all y. A(y))", "all x. all y. (~A(x) | A(y))")]
    return bad == [(True, False)] and not any(r), "the only refuting row; all three formulas false on {1,2}"


@claim("093", "r13-r16", "step", "Case (Ex)(Ey)A(x,y): functions with the same value for all arguments show that A(1,1) must be identically true", "for constant P, R every pair (x,y) gives the pattern of A(1,1), and every constant pattern occurs, on 1..4 elements",
       note="covers every quantifier-free A(x,y) over P/1, R/2")
def _():
    prim = 2 + 4
    for n in range(1, 5):
        seen = set()
        for p, r in itertools.product((0, 1), repeat=2):
            pats = {(p, p, r, r, r, r) for x in range(n) for y in range(n)}
            if len(pats) != 1:
                return False, "not constant"
            seen |= pats
        one = {next(iter(pat.values())) for pat, L in patterns(2, [("P", 1), ("R", 2)], 1)}
        if seen != one:
            return False, "patterns differ"
    return True, "each constant valuation gives one pattern, that of A(1,1): if A(1,1) can be false, the formula is false in every domain"


@claim("093", "r14.6", "reading", "The functions must take the SAME value for all systems of arguments", "A(x,y) = P(x) & ~P(y): A(1,1) never true, yet (Ex)(Ey)A(x,y) true for a function that is not constant", earlier="required",
       note="first (keep, 68): the sense 'the same value' is required by the step; the outline itself is a word and stays with the first reader's judgement")
def _():
    nonc = holds("ex x. ex y. (P(x) & ~P(y))", [1, 2], {"P": {(1,)}}, {})
    con = [holds("ex x. ex y. (P(x) & ~P(y))", [1, 2], {"P": p}, {}) for p in (set(), {(1,), (2,)})]
    return contradiction("P1 & ~P1") and nonc and not any(con), "a non-constant function would hide the failure, both constant ones show it"


@claim("093", "r16-r18", "equivalence", "Criterion: (Ex)(Ey)A(x,y) is valid iff A(1,1) is identically true", "on 1..3 elements every structure has a choice (d,d) whose pattern is a pattern of A(1,1); all 65536 matrices over R/2 on 1..3 elements",
       note="the page gives necessity in r14-r16, sufficiency in r17-r18; together the check decides every A over the signature")
def _():
    one = {next(iter(p.values())) for p, L in patterns(2, [("P", 1), ("R", 2)], 1)}
    for n in (1, 2, 3):
        for pat, L in patterns(2, [("P", 1), ("R", 2)], n):
            if not all(pat[d, d] in one for d in range(n)):
                return False, "diagonal pattern outside"
    S = set()
    for n in (1, 2, 3):
        for pat, L in patterns(2, [("R", 2)], n):
            S.add(sum({1 << int("".join(map(str, v)), 2) for v in pat.values()}))
    diag = (1 << 0) | (1 << 15)
    ok = all(all(f & s for s in S) == (f & diag == diag) for f in range(65536))
    return ok, f"all 65536 matrices over R agree ({len(S)} different pattern sets)"


@claim("093", "r16-r17", "step", "Then (x)A(x,x) is identically true", "A(1,1) tautology -> all x. A(x,x) valid: patterns of (d,d) on 1..3 elements are those of A(1,1)")
def _():
    one = {next(iter(p.values())) for p, L in patterns(2, [("P", 1), ("R", 2)], 1)}
    allp = {pat[d, d] for n in (1, 2, 3) for pat, L in patterns(2, [("P", 1), ("R", 2)], n) for d in range(n)}
    return allp == one, f"the same {len(one)} patterns, so the two are equivalent"


@claim("093", "r17-r18", "step", "hence also (Ex)A(x,x)", "(all x. F(x,x)) -> ex x. F(x,x)", note="needs a thing in the domain (page 68): fails in the empty domain")
def _():
    f = "(all x. F(x,x)) -> ex x. F(x,x)"; ok, t = valid(f, 4)
    return ok and not holds(f, [], {"F": set()}, {}), t + "; false in the empty domain"


@claim("093", "r18", "step", "and all the more (Ex)(Ey)A(x,y)", "(ex x. F(x,x)) -> ex x. ex y. F(x,y); the converse fails")
def _():
    ok, t = valid("(ex x. F(x,x)) -> ex x. ex y. F(x,y)", 4)
    m = valid_upto("(ex x. ex y. F(x,y)) -> ex x. F(x,x)", 2)
    return ok and m is not None, t + f"; converse has a countermodel on {m[0]} elements, so 'erst recht' is in order"


@claim("093", "r19", "provable", "Example (Ex)(Ey)(~A(x) v A(y)) is valid", "ex x. ex y. (~A(x) | A(y)); instance ~A1 | A1", note="the instance is not written on the page; one one-place predicate: 2 elements decide")
def _():
    ok, t = valid("ex x. ex y. (~A(x) | A(y))", 4)
    return ok and taut("~A1 | A1"), t + "; instance is a tautology"


@claim("093", "r19-r20", "equivalence", "r19 can be transformed into r20", "ex x. ex y. (~A(x) | A(y)) <-> (ex x. ~A(x)) | (ex y. A(y))", note="both sides are valid, so the equivalence as such says little; the rule behind it was therefore checked with two different predicates")
def _():
    ok, t = valid("(ex x. ex y. (~A(x) | A(y))) <-> ((ex x. ~A(x)) | (ex y. A(y)))", 4)
    g, u = valid("(ex x. ex y. (~A(x) | B(y))) <-> ((ex x. ~A(x)) | (ex y. B(y)))", 4)
    return ok and g, t + "; same with A, B different"


@claim("093", "r20-r21", "equivalence", "r20 can be transformed into r21", "(ex x. ~A(x)) | (ex y. A(y)) <-> (~all x. A(x)) | (ex x. A(x))", note="with two different predicates the bar has to stand over (x): over A(x) it fails")
def _():
    ok, t = valid("((ex x. ~A(x)) | (ex y. A(y))) <-> ((~all x. A(x)) | (ex x. A(x)))", 4)
    g, u = valid("((ex x. ~A(x)) | (ex y. B(y))) <-> ((~all x. A(x)) | (ex x. B(x)))", 4)
    b = valid_upto("((ex x. ~A(x)) | (ex y. B(y))) <-> ((all x. ~A(x)) | (ex x. B(x)))", 2)
    return ok and g and b is not None, t + "; same with A, B different; bar over A(x) fails"


@claim("093", "r21-r23", "equivalence", "r21, or r23: (x)A(x) -> (Ex)A(x)", "(~all x. A(x)) | (ex x. A(x)) <-> ((all x. A(x)) -> ex x. A(x)); r23 valid", note="r23 follows from the two starting formulas (x)A(x)->A(a), A(a)->(Ex)A(x)")
def _():
    a = equiv("~P | Q", "P -> Q"); ok, t = valid("(all x. A(x)) -> ex x. A(x)", 4)
    return a and ok and follows(["P -> A", "A -> Q"], "P -> Q"), "propositional rewriting; r23: " + t


@claim("093", "r08 against lecture.md", "other", "Not on the page: the table in lecture/lecture.md files r07-r18 under the case of existence signs only, criterion '1-zaehlig identisch'", "(ex x. A(x)) -> all x. A(x): 1-fold expansion a tautology, formula not valid; its prenex form r10 has all-signs only",
       note="PASS means: the example r08-r12 cannot belong to that case; it is the second example of the case of all-signs, and the existence case begins at r13. r19-r23 is the example of the existence case, not of the mixed one")
def _():
    s = "(ex x. A(x)) -> all x. A(x)"
    return taut(expand(s, 1)) and not taut(expand(s, 2)), "1-fold expansion identical, 2-fold not"


for c in C:
    if c["id"] in SCOPE:
        t = ("formalisation corrected once: first version left the quantified antecedent unbracketed (scope to the end of the formula) and "
             + ("failed for that reason" if c["id"] in FAILED_FIRST else "passed all the same, but tested the wrong formula in part"))
        c["note"] = t if c["note"] == "-" else c["note"] + "; " + t
