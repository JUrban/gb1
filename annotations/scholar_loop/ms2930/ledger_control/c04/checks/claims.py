"""One function per claim of pages 13-16.  Formulas are typed as text.md has them; a repair is a separate formula."""
import itertools, sys, random
from fractions import Fraction as Q
sys.path[:0] = ["tools", "checks"]
from logic import *
import hilbert as H
C = []
def claim(place, kind, says, given, repair="-", ink="-", status="holds as read", note="-"):
    def deco(f): C.append((place, kind, says, given, repair, ink, status, note, f)); return f
    return deco
def T(place, kind, says, s, **k):
    claim(place, kind, says, s, **k)(lambda: (taut(s), "truth table: " + ("identically true" if taut(s) else f"false for {counter(s)}")))
def E(place, kind, says, a, b, **k):
    def f():
        r = equiv(a, b); return r, "truth table: " + ("equivalent" if r else "not equivalent")
    claim(place, kind, says, f"{a}  <=>  {b}", **k)(f)
def nodes(f, path=()):
    yield path, f
    if f[0] != "var":
        for i, x in enumerate(f[1:], 1): yield from nodes(x, path + (i,))
def put(f, path, g):
    if not path: return g
    return f[:path[0]] + (put(f[path[0]], path[1:], g),) + f[path[0] + 1:]
def repairs(s):
    """All single changes (another letter, a bar more or less) that make s a tautology."""
    f = parse(s); out = set()
    for p, x in nodes(f):
        c = [x[1]] if x[0] == "not" else [("not", x)]
        if x[0] == "var": c += [("var", v) for v in sorted(atoms(f)) if v != x[1]]
        for g in c:
            h = put(f, p, g)
            if taut(h): out.add(show(h))
    return out
def bracket_repairs(s):
    """Every place for one more '(' that makes the row readable; those that give a tautology."""
    good = []; n = 0
    for i, ch in enumerate(s):
        if ch.isalpha() or ch in "~(":
            t = s[:i] + "(" + s[i:]
            try: ok = taut(t)
            except ValueError: continue
            n += 1; good += [t] if ok else []
    return n, good
def unreadable(s):
    try: parse(s); return False
    except ValueError: return True

# ---------------------------------------------------------------- page 13
@claim("p13 r02-r04", "arithmetic", "If there were only finitely many primes, the sum of the reciprocals of the whole numbers would converge.",
       "primes {2,3,5}: sum of 1/n over n built from them stays below prod p/(p-1) = 15/4 and approaches it", note="evidence on one finite set of primes; the general statement is the finite Euler product")
def _():
    lim = Q(15, 4); s = sum(Q(1, 2**a * 3**b * 5**c) for a in range(25) for b in range(16) for c in range(11))
    return s < lim and lim - s < Q(1, 10**6), f"partial sum {float(s):.7f}, bound 3.75"
@claim("p13 r05", "arithmetic", "The sum of the reciprocals of the whole numbers does not converge.", "H(2^k) >= 1 + k/2 for k = 0..14",
       note="checked to k = 14; the general step 2^(k-1) terms each >= 1/2^k is the known proof")
def _():
    s = 0.0; ok = True; k = 0
    for n in range(1, 2**14 + 1):
        s += 1 / n
        if n == 2**k: ok &= s >= 1 + k / 2 - 1e-9; k += 1
    return ok, f"H(16384) = {s:.3f} >= 8"
@claim("p13 r07-r11", "step", "From S -> T and not-T, not-S is concluded (hence infinitely many primes).", "S -> T, ~T  =>  ~S")
def _(): return follows(["S -> T", "~T"], "~S"), "follows"
T("p13 r12-r13", "provable", "The formula is an identical formula.", "(A -> B) & ~B -> ~A")
@claim("p13 r14.1", "equivalence", "Row 12 rewritten with the implication replaced by a disjunction; identically true.", "~A | B) & ~B -> ~A",
       "r14.1: opening bracket missing → bracket before the first negated letter", "shown 97", "holds with a change the ink shows",
       "one bracket short as transcribed; other place for the bracket also gives a tautology but is not row 12 rewritten and not in the ink")
def _():
    s = "~A | B) & ~B -> ~A"; n, g = bracket_repairs(s); r = "(~A | B) & ~B -> ~A"
    ok = not unreadable(s)
    return ok, f"not a formula; {len(g)} of {n} bracket places give a tautology; repaired: {taut(r) and equiv(r, '(A -> B) & ~B -> ~A')}"
E("p13 r14-r15", "step", "The premise simplifies: with not-B the disjunct B drops out.", "(~A | B) & ~B", "~A & ~B", note="uses L05 repaired")
T("p13 r15", "provable", "The simplified formula is identically true.", "~A & ~B -> ~A")
def tri(kind):
    rnd = random.Random(kind); n = 0
    while n < 300:
        a, b, c, d, e, f = [Q(rnd.randint(-9, 9)) for _ in range(6)]
        if (c - a) * (f - b) == (d - b) * (e - a): continue
        P = [(a, b), (c, d), (e, f)]
        if kind == 0:  # force a right angle
            P[2] = (a - (d - b), b + (c - a))
        ds = [(P[(i+1) % 3][0]-P[i][0])*(P[(i+2) % 3][0]-P[i][0]) + (P[(i+1) % 3][1]-P[i][1])*(P[(i+2) % 3][1]-P[i][1]) for i in range(3)]
        m = min(ds); k = 0 if m == 0 else (1 if m > 0 else -1)
        if k != kind: continue
        n += 1; yield P
def concurrent(P):
    L = []
    for i in range(3):
        (x, y), (u, v), (w, z) = P[i], P[(i+1) % 3], P[(i+2) % 3]
        L.append((w-u, z-v, (w-u)*x + (z-v)*y))
    det = L[0][0]*L[1][1] - L[0][1]*L[1][0]
    X = (L[0][2]*L[1][1]-L[0][1]*L[1][2]) / det; Y = (L[0][0]*L[1][2]-L[0][2]*L[1][0]) / det
    return L[2][0]*X + L[2][1]*Y == L[2][2]
for r, k, w in (("r16", 1, "acute"), ("r17", -1, "obtuse"), ("r18", 0, "right-angled")):
    claim("p13 " + r, "other", f"If the triangle is {w}, its altitudes meet in one point.", f"300 random rational {w} triangles, exact arithmetic",
          note="sample, not a proof")(lambda k=k: (all(map(concurrent, tri(k))), "altitudes concurrent in all 300"))
@claim("p13 r19", "other", "The triangle is either acute or right-angled (complete list of cases).", "a triangle that is neither acute nor right-angled does not exist",
       "r19.7: oder → oder stumpfwinklig oder", "shown 96", "holds with a change the ink shows",
       "two words are missing in the transcription; rows 17, 22 and 24 treat the obtuse case, so the case list needs three members")
def _():
    P = next(tri(-1)); return False, f"counterexample {[tuple(map(int, p)) for p in P]}; with the obtuse case added the list is complete"
@claim("p13 r16-r20", "step", "From the three conditionals and the disjunction of cases the conclusion follows.", "S1->T, S2->T, S3->T, S1|S2|S3 => T",
       note="disjunction taken with three members as in r24; the inference is also valid with two, so it is L11 that decides r19")
def _(): return follows(["S1 -> T", "S2 -> T", "S3 -> T", "S1 | S2 | S3"], "T"), "follows"
@claim("p13 r21-r24", "step", "The same in signs: S1->T, S2->T, S3->T, S1 v S2 v S3, therefore T.", "S1->T, S2->T, S3->T, S1|S2|S3 => T")
def _():
    p = ["S1 -> T", "S2 -> T", "S3 -> T", "S1 | S2 | S3"]
    return follows(p, "T") and not any(follows(p[:i] + p[i+1:], "T") for i in range(4)), "follows; no premise can be left out"

# ---------------------------------------------------------------- page 14
D3, AB3 = "(A -> D) & (B -> D) & (C -> D)", "(A | B | C)"
T("p14 r01-r03", "provable", "The identical formula for the disjunctive inference.", f"(({D3}) & {AB3}) -> D")
@claim("p14 r02-r03", "step", "It is the formula that belongs to the inference of p. 13 r21-r24.", "substitute S1,S2,S3,T for A,B,C,D")
def _():
    s = "((S1 -> T) & (S2 -> T) & (S3 -> T)) & (S1 | S2 | S3) -> T"
    return instance_of(s, f"({D3}) & {AB3} -> D") is not None, "instance"
E("p14 r04", "equivalence", "Each implication is replaced by a disjunction with negated first member.", "A -> D", "~A | D")
@claim("p14 r05", "equivalence", "The three disjunctions are drawn together; the whole is still identically true.",
       "((~A & ~B & ~C) | D) & (A | B | C) -> D",
       note="formalisation corrected once: with & binding closer than v it fails; the ink has no brackets round the three-membered disjunction, he lets v bind closer than & where he leaves brackets out (same on p. 15 r08); r06 has the brackets")
def _():
    return taut("((~A & ~B & ~C) | D) & (A | B | C) -> D"), "identically true; first bracketing: " + ("PASS" if taut("((~A & ~B & ~C) | D) & A | B | C -> D") else "FAIL")
E("p14 r04-r05", "step", "(not-A v D) & (not-B v D) & (not-C v D) becomes (not-A & not-B & not-C) v D (distribution).", "(~A | D) & (~B | D) & (~C | D)", "(~A & ~B & ~C) | D")
E("p14 r05-r06", "step", "The premise multiplied out, with the negated conjunction written as one bar over the disjunction.",
  "((~A & ~B & ~C) | D) & (A | B | C)", "(~(A | B | C) & (A | B | C)) | (D & (A | B | C))")
E("p14 r06-r08", "step", "The contradictory first member drops out.", "(~(A | B | C) & (A | B | C)) | (D & (A | B | C))", "D & (A | B | C)")
T("p14 r08-r09", "provable", "The last formula is indeed identically true.", "D & (A | B | C) -> D")
E("p14 r11", "equivalence", "Second verification: A->(B->C) means the same as A&B->C.", "A -> (B -> C)", "A & B -> C",
  note="these formulas stand in the ink of the row but in no token (the transcription stops after the colon)")
E("p14 r12", "equivalence", "Both are the same as not-A v not-B v C.", "A -> (B -> C)", "~A | ~B | C")
@claim("p14 r10-r11", "step", "Importation leads from left to right, exportation from right to left.", "(A->(B->C)) => (A&B->C) and back")
def _(): return follows(["A -> (B -> C)"], "A & B -> C") and follows(["A & B -> C"], "A -> (B -> C)"), "both directions follow"
T("p14 r13", "provable", "The form with the conjunction (= p. 13 r12).", "(A -> B) & ~B -> ~A")
@claim("p14 r14.2", "step", "By exportation the same as r13; identically true.", "(~A -> B) -> (~B -> ~A)",
       "r14.2: negation bar over the first letter → no bar", "shown 98", "holds with a change the ink shows")
def _():
    s = "(~A -> B) -> (~B -> ~A)"; r = "(A -> B) -> (~B -> ~A)"; R = repairs(s)
    return taut(s), f"false for {counter(s)}; {len(R)} single changes pass, the one without the bar among them: {show(parse(r)) in R}; exported form of r13: {equiv(r, '(A -> B) & ~B -> ~A')}"
T("p14 r15", "provable", "The disjunctive inference with the conjunction (= r02-r03).", f"{D3} & {AB3} -> D")
@claim("p14 r16.2", "step", "By exportation the same as r15; identically true.", "(A -> D) & (B -> D) & (C -> C) -> (A | B | C -> D)",
       "r16.2: C → C in the third member → C → D", "shown 98", "holds with a change the ink shows")
def _():
    s = "(A -> D) & (B -> D) & (C -> C) -> (A | B | C -> D)"; r = f"{D3} -> (A | B | C -> D)"; R = repairs(s)
    return taut(s), f"false for {counter(s)}; {len(R)} single changes pass, C -> D among them: {show(parse(r)) in R}; exported form of r15: {equiv(r, D3 + ' & ' + AB3 + ' -> D')}"
@claim("p14 r17", "provable", "In both cases the equivalence too is identically true.", "(A->B) <-> (~B->~A);  (A->D)&(B->D)&(C->D) <-> (A|B|C -> D)", ink="shown 93",
       note="r17.5 was bracketed as uncertain; the calculation allows it and the outline agrees with the cuttings of that word; the exported forms r14, r16 are meant: with r13, r15 it fails")
def _():
    a = equiv("A -> B", "~B -> ~A") and equiv(D3, "A | B | C -> D")
    b = equiv("(A -> B) & ~B", "~A") or equiv(f"{D3} & {AB3}", "D")
    return a and not b, "both equivalences identically true; not so for the forms with the conjunction"

# ---------------------------------------------------------------- page 15
B3 = list(itertools.product((False, True), repeat=3)); FUN = list(itertools.product((False, True), repeat=8))
def cnf(phi, x, keep=lambda c: True):
    """conjunction over the eight rows t of: coefficient phi(t) v (letter barred where t has w); value at x"""
    return all(phi[i] or any((not a) if t else a for a, t in zip(x, row)) for i, row in enumerate(B3) if keep(phi[i]))
@claim("p15 r01-r03", "equivalence", "Any function of A, B, C is the conjunction of the full disjunctions, each with a coefficient.", "all 256 functions, all 8 arguments",
       "r01.2: gap → the function sign with the three arguments", "shown 92", "holds with a change the ink shows",
       "the function named in the gap of r01 is the one evaluated in r04-r06 and split in r08; its sign is overwritten in the ink, the arguments are clear. The PASS is for the development itself")
def _(): return all(cnf(f, x) == f[i] for f in FUN for i, x in enumerate(B3)), "256 functions agree everywhere"
for r, x, lit, g in (("r04", (0, 0, 0), "A|B|C", "alpha"), ("r05", (0, 1, 0), "A|~B|C", "beta"), ("r06", (1, 1, 1), "~A|~B|~C", "zeta")):
    def f(x=x, lit=lit, g=g):
        v = dict(zip("ABC", map(bool, x))); others = [w for w in B3 if w != tuple(map(bool, x))]
        ok = not value(lit, v) and all(value(lit, dict(zip("ABC", w))) for w in others)
        return ok, f"the member of {g} is the only one not made true by its letters"
    claim("p15 " + r, "table", f"The value at ({','.join('fw'[i] for i in x)}) is the coefficient {g}.", f"{lit} is false there and only there", )(f)
@claim("p15 r02-r06", "count", "The coefficients are named by successive Greek letters, alpha to zeta.", "number of coefficients = position of zeta in the alphabet",
       ink="not shown 90", status="fails on the paper", note="three letters give eight members, zeta is only the sixth letter; the ink has zeta in r03 and r06; loose naming with dashes and dots between, nothing depends on it")
def _(): return len(B3) == "alpha beta gamma delta epsilon zeta eta theta".split().index("zeta") + 1, "8 members, zeta is letter 6"
@claim("p15 r05-r07", "equivalence", "In the conjunctive normal form only the members with coefficient f remain.", "drop all members with coefficient w: same function (256 cases)")
def _(): return all(cnf(f, x, lambda c: not c) == f[i] for f in FUN for i, x in enumerate(B3)), "256 functions agree; members left = number of values f"
@claim("p15 r08", "equivalence", "phi(A,B,C) splits into (psi1 v A) & (psi2 v not-A).", "(P | A) & (Q | ~A) with P = phi(f,B,C), Q = phi(w,B,C), all 256 functions",
       note="formalisation corrected once: read with & closer than v (P | (A & Q) | ~A) it fails; same convention as p. 14 r05")
def _():
    ph = lambda f, a, b, c: f[B3.index((a, b, c))]
    good = all(ph(f, a, b, c) == ((ph(f, False, b, c) or a) and (ph(f, True, b, c) or not a)) for f in FUN for a, b, c in B3)
    first = all(ph(f, a, b, c) == (ph(f, False, b, c) or (a and ph(f, True, b, c)) or not a) for f in FUN for a, b, c in B3)
    return good, f"holds for all 256; first bracketing: {'PASS' if first else 'FAIL'}"
for r, a, p, n in (("r09", "f", "P", 1), ("r10", "w", "Q", 2)):
    s = f"(P | A) & (Q | ~A)"; t = "(Z & ~Z)" if a == "f" else "(Z | ~Z)"
    claim("p15 " + r, "step", f"Putting {a} for A gives psi{n}.", f"(P|{a}) & (Q|~{a}) <=> {p}")(lambda s=s, t=t, p=p: (equiv(subst(s, {"A": t}), p), "equivalent"))
@claim("p15 r11", "equivalence", "The dual holds for the disjunctive normal form.", "phi = V (value & full conjunction); members with value w remain (256 cases)")
def _():
    d = lambda f, x: any(f[i] and x == r for i, r in enumerate(B3))
    s = equiv("(P & ~A) | (Q & A)", "(P | A) & (Q | ~A)")
    return s and all(d(f, x) == f[i] for f in FUN for i, x in enumerate(B3)), "256 functions agree; split form dual too"
T("p15 r15", "provable", "Starting formula: an identical formula.", "(A -> B) -> (~B -> ~A)")
@claim("p15 r16", "step", "Obtained from r15 by substitution.", "instance of r15")
def _(): r = instance_of("(S -> T) -> (~T -> ~S)", "(A -> B) -> (~B -> ~A)"); return r is not None, f"substitution {r}"
@claim("p15 r17", "step", "With S -> T, detachment gives not-T -> not-S.", "mp(S->T, r16, ~T->~S)")
def _(): return mp("S -> T", "(S -> T) -> (~T -> ~S)", "~T -> ~S"), "detachment"
@claim("p15 r18", "step", "With not-T, detachment gives not-S.", "mp(~T, r17, ~S)")
def _(): return mp("~T", "~T -> ~S", "~S"), "detachment"

# ---------------------------------------------------------------- page 16
T("p16 r05", "axiom", "Frege, first formula: identical.", "A -> (B -> A)")
@claim("p16 r06.3", "axiom", "Frege, second formula: identical, and Frege's distribution law.", "(A -> (C -> C)) -> ((A -> B) -> (A -> C))",
       "r06.3: C → C in the first member → B → C", "shown 98", "holds with a change the ink shows")
def _():
    s = "(A -> (C -> C)) -> ((A -> B) -> (A -> C))"; r = H.KS["S"]; R = repairs(s)
    return taut(s), f"false for {counter(s)}; {len(R)} single changes pass, B -> C among them: {show(parse(r)) in R}"
T("p16 r07", "axiom", "Frege, third formula: identical.", H.COMM)
T("p16 r08", "axiom", "Frege, fourth formula: identical.", H.CON)
T("p16 r09", "axiom", "Frege, fifth and sixth formula: identical.", "(A -> ~~A) & (~~A -> A)")
@claim("p16 r10.1", "provable", "The third formula is necessary, i.e. not derivable from the others.", "commutation has no derivation from A->(B->A) and (repaired) distribution",
       "r10.1: notwendigkeit → entbehrlichkeit", "shown 94", "holds with a change the ink shows",
       "already on record as a doubt at the head of the page, not repeated in changes.tsv; the derivation is a proof, checked step by step; uses L45 repaired")
def _(): ok, bad, n = H.comm(); return not ok, f"derived from the first two in {n} detachments"
@claim("p16 r10-r11", "provable", "The three formulas with negation can be replaced by the one formula of r11.", "from r05, r06 repaired and r11: contraposition, both double negations; and back",
       ink="unclear 55", note="r10.8 (bracketed by the transcriber) may be another word saying which three; the claim holds for the last three, r08-r09, given the first two; see page016/changes.tsv")
def _():
    a, b = H.three_from_one(), H.one_from_three(); return a[0] and b[0], f"three from one: {a[2]} detachments; one from three: {b[2]}"
T("p16 r11.1", "axiom", "The replacing formula: identical.", H.TR)
T("p16 r12.5", "axiom", "Lukasiewicz, first formula: identical.", H.LUK["L1"])
@claim("p16 r13.1", "axiom", "Lukasiewicz, second formula: identical.", "A -> ~A -> B)",
       "r13.1: opening bracket missing → bracket before the negated letter", "shown 97", "holds with a change the ink shows")
def _():
    s = "A -> ~A -> B)"; n, g = bracket_repairs(s); return not unreadable(s), f"not a formula; repaired A -> (~A -> B): {taut('A -> (~A -> B)')}"
T("p16 r14", "axiom", "Lukasiewicz, third formula: identical.", H.LUK["L2"])
@claim("p16 r12-r14", "provable", "Lukasiewicz's three formulas are another system for the same formulas.", "each system derives the other by substitution and detachment",
       note="uses r06 and r13 repaired and the replacement of r11")
def _():
    a, b = H.luk_from_frege(), H.frege_from_luk(); return a[0] and b[0], f"from Frege's: {a[2]} detachments; Frege's from it: {b[2]}"
def nand(t, v): return bool(v[t]) if isinstance(t, str) else not (nand(t[0], v) and nand(t[1], v))
def ntaut(t): return all(nand(t, dict(zip("ABCDE", b))) for b in itertools.product((0, 1), repeat=5))
def group(xs):
    if len(xs) == 1: return [xs[0]]
    return [(a, b) for i in range(1, len(xs)) for a in group(xs[:i]) for b in group(xs[i:])]
@claim("p16 r17", "axiom", "Nicod's single formula in the stroke of incompatibility: identical.", "(A|(B|C)) | {(D|(D|D)) | ((E|B) | ((A|E)|(A|E)))}",
       note="chains without brackets: first version grouped to the left fails; corrected by p. 17 (A|B|C means A -> B&C, so A|(B|C)) and by the longer strokes, which mark the main sign")
def _():
    ok = lambda abc, last: ntaut((abc, (("D", ("D", "D")), last)))
    L = group(["A", "B", "C"]); R = [x for m in group(["A", "E", "A", "E"]) for x in group(["E", "B", m])]
    left = ok((("A", "B"), "C"), (("E", "B"), ((("A", "E"), "A"), "E")))
    good = [(a, b) for a in L for b in R if ok(a, b)]
    m = (("A", ("B", "C")), (("E", "B"), (("A", "E"), ("A", "E"))))
    return m in good, f"identical; left grouping: {'PASS' if left else 'FAIL'}; {len(good)} of {len(L)*len(R)} groupings are identical"
for r, s, w, i in (("r18", "~(A | A) | A", "tautology", "A | A -> A"), ("r20.1", "~A | (B | A)", "addition", "A -> B | A"),
                ("r20.2", "~(A | B) | (B | A)", "permutation", "A | B -> B | A"),
                ("r21", "~(~A | B) | (~(C | A) | (C | B))", "summation", "(A -> B) -> (C | A -> C | B)")):
    claim("p16 " + r, "axiom", f"Whitehead and Russell, principle of {w}: identical.", s,
          note="four of the five primitive propositions stand on the page; the associative one is not there" if r == "r18" else "-")(
        lambda s=s, i=i: (taut(s) and equiv(s, i), f"identical; same as {i}"))
@claim("p16 r19, r22", "axiom", "Single formula in implication and negation: identical.",
       "((A->(B->A)) -> (((~C->(Q->~P)) -> ((C->(Q->R)) -> ((P->Q)->(P->R)))) -> T)) -> (U -> T)",
       note="the arrow is repeated at the line break (end of r19, start of r22) and counted once; the third part is Frege's distribution mixed with the converse contraposition; that the formula alone suffices was not computed")
def _():
    s = "((A->(B->A)) -> (((~C->(Q->~P)) -> ((C->(Q->R)) -> ((P->Q)->(P->R)))) -> T)) -> (U -> T)"
    return taut(s), "identical (8 letters, 256 rows)"
@claim("p16 r01-r02", "other", "All identical formulas are to be derived from a few.", "completeness: infinitely many formulas", status="not checkable",
       note="a general theorem; only the mutual derivability of the two systems is computed")
def _(): return None, "needs a proof about all formulas"
