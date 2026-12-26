import sys, os, re, itertools, random
from fractions import Fraction as Fr
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(H, "tools"), os.path.join(H, "checks")]
import logic; from logic import *
logic.OR_FIRST = True                       # his "or" binds closer than "and"
import cd, derive
BF = (False, True)
def page(place, tok=1):
    """formula tok of a row of text.md, put through from_tex"""
    p, r = place.split("."); t = open(f"{H}/page{int(p):03d}/text.md", encoding="utf-8").read()
    row = re.search(rf"^{r} \| . \| (.*)$", t, re.M).group(1)
    f = re.findall(r"\$[^$]*\$", row)[tok - 1]
    return from_tex(f)
def same(s, place, tok=1):                  # the formula given to the program is the one that stands on the page
    g = page(place, tok); return g is not None and parse(g) == parse(s)
def T(s, place=None, tok=1): return bool(taut(s)) and (place is None or same(s, place, tok))
C = []
def claim(pg, place, kind, says, given, rep="-", ink="-", status=None, earlier="-", note="-"):
    def deco(f): C.append((pg, place, kind, says, given, rep, ink, status, earlier, note, f)); return f
    return deco
def tautclaim(pg, place, kind, says, s, tok=1, **k):
    claim(pg, place, kind, says, "taut: " + s, **k)(lambda: (T(s, f"{pg}.{place.split('.')[0]}", tok), "truth table; formula agrees with text.md"))
def eqclaim(pg, place, says, a, b, **k):
    claim(pg, place, "equivalence", says, f"{a}  equiv  {b}", **k)(lambda: (bool(equiv(a, b)), "truth table of both sides"))
def nc(pg, place, kind, says, why): C.append((pg, place, kind, says, "-", "-", "-", "not checkable", "-", why, None))
PF = "fA fB fC fT fS"
# ---------------- page 13
@claim(13, "r02–r04", "arithmetic", "If there are only finitely many primes, the sum of the reciprocals of the integers converges.",
       "for the primes up to 13: partial sums of 1/n over n<=20000 with only these prime factors stay below prod p/(p-1)", note="evidence for the bound the premise rests on, not a proof")
def _():
    pr = [2, 3, 5, 7, 11, 13]; bound = Fr(1)
    for p in pr: bound *= Fr(p, p - 1)
    s = 0.0
    for n in range(1, 20001):
        m = n
        for p in pr:
            while m % p == 0: m //= p
        if m == 1: s += 1 / n
    return s < float(bound), f"sum {s:.4f} < {float(bound):.4f}"
@claim(13, "r05", "arithmetic", "The sum of the reciprocals of the integers is not convergent.", "blocks 2^k < n <= 2^(k+1), k<14, each contribute at least 1/2", note="finite part of Oresme's argument; the general step is 2^k terms of at least 1/2^(k+1)")
def _(): return all(sum(1 / n for n in range(2**k + 1, 2**(k + 1) + 1)) >= .5 for k in range(14)), "14 blocks, each >= 1/2"
@claim(13, "r11", "step", "From S -> T and not-T one is to conclude not-S.", "follows([S -> T, ~T], ~S)")
def _(): return follows(["S -> T", "~T"], "~S"), "truth table"
tautclaim(13, "r12.5", "provable", "The formula of the first inference is an identical formula.", "(A -> B) & ~B -> ~A")
@claim(13, "r14.1", "step", "The implication is resolved: the same formula with not-A or B in place of A -> B, identical.",
       "~A | B) & ~B -> ~A   (as typed, one bracket never opened)", rep="r14.1: \\overline{A} \\lor B) ... → (\\overline{A} \\lor B) ...", ink="shown 98", status="holds with a change the ink shows",
       note="as typed no formula; with the bracket before not-A the premise is that of r12 with A -> B replaced (next line). In the ink the bracket is plain, after a struck A ->")
def _(): 
    return same("(~A | B) & ~B -> ~A", "13.r14"), "as typed the brackets do not balance"
@claim(13, "r14.1", "reading", "Repaired: (not-A or B) and not-B implies not-A is identical and equals r12.", "taut((~A | B) & ~B -> ~A); equiv with r12", ink="shown 98", status="holds with a change the ink shows", note="the repair of the line before")
def _(): return taut("(~A | B) & ~B -> ~A") and equiv("(~A | B) & ~B", "(A -> B) & ~B"), "truth tables"
tautclaim(13, "r15.1", "provable", "What remains after the contradictory member is dropped is identical.", "~A & ~B -> ~A")
eqclaim(13, "r14–r15", "The premise of r14 passes into that of r15 (distribution, B & not-B dropped).", "(~A | B) & ~B", "~A & ~B")
@claim(13, "r16–r18", "arithmetic", "In an acute, an obtuse and a right triangle the altitudes meet in one point.", "3000 random integer triangles, exact arithmetic: the three altitude lines are concurrent; all three kinds occur",
       note="exact in every case tried, no proof; the identity is known. For the obtuse triangle the altitudes are taken as lines")
def _():
    random.seed(1); seen = {"a": 0, "r": 0, "o": 0}; ok = True
    for i in range(3000):
        P = [(random.randint(-6, 6), random.randint(-6, 6)) for _ in range(3)]
        (ax, ay), (bx, by), (cx, cy) = P; det = (bx - ax) * (cy - ay) - (cx - ax) * (by - ay)
        if det == 0: continue
        d = [(P[(j + 1) % 3][0] - P[j][0]) * (P[(j + 2) % 3][0] - P[j][0]) + (P[(j + 1) % 3][1] - P[j][1]) * (P[(j + 2) % 3][1] - P[j][1]) for j in range(3)]
        seen["a" if min(d) > 0 else "r" if min(d) == 0 else "o"] += 1
        L = [(cx - bx, cy - by, (cx - bx) * ax + (cy - by) * ay), (ax - cx, ay - cy, (ax - cx) * bx + (ay - cy) * by)]
        D = L[0][0] * L[1][1] - L[1][0] * L[0][1]; x = Fr(L[0][2] * L[1][1] - L[1][2] * L[0][1], D); y = Fr(L[0][0] * L[1][2] - L[1][0] * L[0][2], D)
        ok &= (bx - ax) * x + (by - ay) * y == (bx - ax) * cx + (by - ay) * cy
    return ok and min(seen.values()) > 0, str(seen)
@claim(13, "r19", "domain", "The triangle is either acute or right (as transcribed): the disjunction exhausts the cases.", "every triangle has largest angle < 90 or = 90; and r19 is the disjunction S1 v S2 v S3 of r24",
       rep="r19.7: oder → oder stumpfwinklig oder", ink="shown 95", status="holds with a change the ink shows",
       note="counterexample (0,0),(1,0),(-1,1), obtuse. The inference to r20 would survive the shorter disjunction, but it would leave r17 idle and disagree with r24")
def _():
    P = [(0, 0), (1, 0), (-1, 1)]; d = P[1][0] * P[2][0] + P[1][1] * P[2][1]
    return d >= 0, "obtuse triangle: scalar product at the vertex is -1; two disjuncts against three in r24"
@claim(13, "r16–r20, r24", "step", "From the three implications and the threefold disjunction T follows.", "follows([S1 -> T, S2 -> T, S3 -> T, S1 | S2 | S3], T)")
def _(): return follows(["S1 -> T", "S2 -> T", "S3 -> T", "S1 | S2 | S3"], "T") and not follows(["S1 -> T", "S3 -> T", "S1 | S2 | S3"], "T"), "truth table; no implication can be spared"
# ---------------- page 14
DIL = "(A -> D) & (B -> D) & (C -> D) & (A | B | C) -> D"
@claim(14, "r02–r03", "provable", "The formula of the disjunctive inference is identical.", "taut: ((A -> D) & (B -> D) & (C -> D) & (A | B | C)) -> D", note="two rows, one formula; the opening bracket of r02 closes in r03")
def _(): return taut("((A -> D) & (B -> D) & (C -> D) & (A | B | C)) -> D"), "truth table"
@claim(14, "r04", "step", "The first implication is resolved, the others likewise.", "equiv(A -> D, ~A | D)")
def _(): return equiv("A -> D", "~A | D"), "truth table; the row is abbreviated by dashes"
eqclaim(14, "r04–r05", "The three disjunctions are drawn together by distribution.", "(~A | D) & (~B | D) & (~C | D)", "(~A & ~B & ~C) | D")
tautclaim(14, "r05.1", "step", "The drawn-together formula is identical.", "((~A & ~B & ~C) | D) & (A | B | C) -> D", note="A v B v C stands without brackets: 'or' binds closer than 'and'")
@claim(14, "r05–r06", "equivalence", "The premise of r05 passes into r06 (De Morgan, distribution).", "((~A & ~B & ~C) | D) & (A | B | C)  equiv  r06")
def _():
    r = "(~(A | B | C) & (A | B | C)) | (D & (A | B | C))"
    return equiv("((~A & ~B & ~C) | D) & (A | B | C)", r) and same(r, "14.r06"), "truth table; r06 agrees with text.md"
@claim(14, "r06–r08", "step", "The contradictory first member falls away, D & (A v B v C) -> D remains.", "contradiction(~(A|B|C) & (A|B|C)); equiv(r06, D & (A|B|C))")
def _(): return contradiction("~(A | B | C) & (A | B | C)") and equiv("(~(A | B | C) & (A | B | C)) | (D & (A | B | C))", "D & (A | B | C)"), "truth tables"
tautclaim(14, "r08.1", "provable", "The last formula is identically true.", "D & (A | B | C) -> D")
eqclaim(14, "r10–r11", "Importation and exportation: the nested implication and the implication from the conjunction are the same.", "A -> (B -> C)", "A & B -> C", rep="r11.2: verifikation: → verifikation: A \\seq (B \\seq C) … A \\,\\&\\, B \\seq C", ink="shown 92", status="holds with a change the ink shows",
        note="both formulas are in the ink of r11 after the colon but not in text.md: r11.2 'Verifikation:' is followed by A \\seq (B \\seq C), three outlines, A \\& B \\seq C")
@claim(14, "r12.4", "equivalence", "Both are the same as not-A or not-B or C.", "A -> (B -> C), A & B -> C, ~A | ~B | C")
def _(): return equiv("A -> (B -> C)", "~A | ~B | C") and equiv("A & B -> C", "~A | ~B | C") and same("~A | ~B | C", "14.r12"), "truth tables"
@claim(14, "r13–r14", "equivalence", "Instead of the first form of contraposition also the exported one; both identical.", "equiv and taut of r13, r14")
def _():
    a, b = "(A -> B) & ~B -> ~A", "(A -> B) -> (~B -> ~A)"; return T(a, "14.r13") and T(b, "14.r14") and equiv(a, b), "truth tables"
@claim(14, "r15–r16", "equivalence", "Likewise for the disjunctive inference: r15 and its exported form r16, both identical.", "equiv and taut of r15, r16")
def _():
    b = "(A -> D) & (B -> D) & (C -> D) -> (A | B | C -> D)"; return T(DIL, "14.r15") and T(b, "14.r16"), "truth tables"
@claim(14, "r13–r16", "step", "The exported forms come from the others by exportation.", "r14 and r16 are X -> (Y -> Z) for r13, r15 as X & Y -> Z")
def _():
    exp = lambda x, y, z: (f"({x}) & ({y}) -> ({z})", f"({x}) -> (({y}) -> ({z}))")
    a = exp("A -> B", "~B", "~A"); b = exp("(A -> D) & (B -> D) & (C -> D)", "A | B | C", "D")
    return all(parse(u) == parse(v) for u, v in [(a[0], page("14.r13")), (a[1], page("14.r14")), (b[1], page("14.r16"))]) and equiv(b[0], page("14.r15")), "signs compared"
@claim(14, "r17", "provable", "In both cases the equivalence too is identically true.", "taut(r13 <-> r14), taut(r15 <-> r16), taut((A -> (B -> C)) <-> (A & B -> C))", note="supports the machine word Aequivalenz in r17.5")
def _(): return all(taut(f"({x}) <-> ({y})") for x, y in [("(A -> B) & ~B -> ~A", "(A -> B) -> (~B -> ~A)"), (DIL, "(A -> D) & (B -> D) & (C -> D) -> (A | B | C -> D)"), ("A -> (B -> C)", "A & B -> C")]), "truth tables"
# ---------------- page 15
V3 = list(itertools.product(BF, repeat=3)); FUN = list(itertools.product(BF, repeat=8))
def cnf(co, v, only=None):
    return all((co[c] if only is None else False) or any(x != y for x, y in zip(c, v)) for c in (V3 if only is None else only))
@claim(15, "r01.2", "reading", "The function whose normal form is developed is named after the heading.", "the symbol used in r04-r10 with the variables of r02: phi(A, B, C)", rep="r01.2: ⟨…⟩ → \\varphi(A, B, C)", ink="shown 92", status="holds with a change the ink shows",
       note="one candidate: r08.1 has phi(A,B,C) on its left side; the first letter is written over another one")
def _(): return "\\varphi(A, B, C)" in open(f"{H}/page015/text.md", encoding="utf-8").read(), "phi(A,B,C) is the left side of r08 and the only three-place function of the page"
@claim(15, "r02–r06", "equivalence", "Every truth function of three variables is the conjunction of the full clauses with the coefficients phi(f,f,f) = alpha ... phi(w,w,w) = zeta.",
       "all 256 functions: conjunction over the 8 rows c of (phi(c) v literals false at c) has the table of phi; clauses alpha A,B,C / beta A,~B,C / zeta ~A,~B,~C")
def _(): return all(all(cnf(dict(zip(V3, g)), v) == dict(zip(V3, g))[v] for v in V3) for g in FUN), "256 functions, 8 rows each"
@claim(15, "r04–r06", "table", "The coefficient of the clause with literals A,B,C is phi(f,f,f), with A,not-B,C phi(f,w,f), with all three negated phi(w,w,w).", "each named clause is false exactly at the named row")
def _():
    cl = {"A | B | C": (0, 0, 0), "A | ~B | C": (0, 1, 0), "~A | ~B | ~C": (1, 1, 1)}
    return all([v for v in V3 if not value(parse(s), dict(zip("ABC", v)))] == [tuple(map(bool, r))] for s, r in cl.items()), "three clauses, each false at one row, the named one"
@claim(15, "r03, r06", "count", "The coefficients run alpha, beta, gamma, ..., zeta over all clauses.", "number of clauses 2^3 against the letters alpha to zeta", rep="zeta → theta (eighth letter)", ink="not shown 90", status="fails on the paper",
       note="8 clauses, but zeta is the 6th letter; the ink has zeta in both places. He names the last coefficient without counting; nothing depends on it")
def _(): return 2**3 == "αβγδεζ".index("ζ") + 1, "8 clauses, 6 letters"
@claim(15, "r05–r07", "equivalence", "In the conjunctive normal form only the members with coefficient f remain.", "all 256 functions: conjunction of the clauses with phi(c) = f has the table of phi")
def _(): return all(all(all(any(x != y for x, y in zip(c, v)) for c, g_ in zip(V3, g) if not g_) == dict(zip(V3, g))[v] for v in V3) for g in FUN), "256 functions; a clause with coefficient w is true"
F2 = list(itertools.product(BF, repeat=4)); BC = list(itertools.product(BF, repeat=2))
@claim(15, "r08", "equivalence", "phi(A,B,C) is (psi1(B,C) v A) & (psi2(B,C) v not-A).", "all 256 functions, psi1 = phi(f,.,.), psi2 = phi(w,.,.)", note="without brackets on the page: 'or' binds closer; read with 'and' closer the claim fails")
def _():
    ok = bad = True
    for g in FUN:
        f = dict(zip(V3, g))
        for a, b, c in V3:
            p1, p2 = f[False, b, c], f[True, b, c]
            ok &= f[a, b, c] == ((p1 or a) and (p2 or not a)); bad &= f[a, b, c] == (p1 or (a and p2) or not a)
    return ok and not bad, "256 functions; the other bracketing fails"
@claim(15, "r09–r10", "step", "Putting f and w for A gives psi1 and psi2.", "(p1 | A) & (p2 | ~A) at A = f is p1, at A = w is p2; and psi1, psi2 are thereby determined")
def _(): return all(((p or False) and (q or True)) == p and ((p or True) and (q or False)) == q for p, q in BC), "table of four rows"
@claim(15, "r11", "equivalence", "The dual holds for the disjunctive normal form.", "all 256 functions: disjunction of the full conjunctions with phi(c) = w; and phi = psi1 & ~A v psi2 & A")
def _(): return all(all(any(c == v for c, x in zip(V3, g) if x) == dict(zip(V3, g))[v] for v in V3) and all(dict(zip(V3, g))[a, b, c] == ((dict(zip(V3, g))[False, b, c] and not a) or (dict(zip(V3, g))[True, b, c] and a)) for a, b, c in V3) for g in FUN), "256 functions"
tautclaim(15, "r15.1", "provable", "One starts from an identical formula.", "(A -> B) -> (~B -> ~A)")
@claim(15, "r16.1", "step", "Substitution of S for A and T for B.", "instance_of(r16, r15)")
def _():
    r = instance_of(page("15.r16"), page("15.r15")); return bool(r) and len(r) == 2, str(r)
@claim(15, "r17", "step", "Detachment with S -> T gives not-T -> not-S.", "mp(S -> T, r16, ~T -> ~S)")
def _(): return mp("fS -> fT", page("15.r16"), "~fT -> ~fS"), "signs compared"
@claim(15, "r18", "step", "Detachment with not-T gives not-S.", "mp(~T, ~T -> ~S, ~S)")
def _(): return mp("~fT", "~fT -> ~fS", "~fS"), "signs compared"
# ---------------- page 16
FREGE = {"S": "(A -> (B -> C)) -> ((A -> B) -> (A -> C))", "C": "(A -> (B -> C)) -> (B -> (A -> C))", "CON": "(A -> B) -> (~B -> ~A)", "DNI": "A -> ~~A", "DNE": "~~A -> A"}
VAL = (Fr(0), Fr(1, 2), Fr(1))
RM3 = {"imp": {(a, b): (max(1 - a, b) if a <= b else min(1 - a, b)) for a in VAL for b in VAL}, "not": {a: 1 - a for a in VAL}}
def mv(f, v, t):
    return v[f[1]] if f[0] == "var" else t["not"][mv(f[1], v, t)] if f[0] == "not" else t["imp"][mv(f[1], v, t), mv(f[2], v, t)]
def valid(s, t, des, vals):
    f = parse(s); n = sorted(atoms(f)); return all(mv(f, dict(zip(n, x)), t) in des for x in itertools.product(vals, repeat=len(n)))
@claim(16, "r05.4", "reading", "The first formula of Frege's system.", "implication formulas in A, B with at most three letters that are identical, and from which with the other five A -> (B -> A) is derivable",
       rep="r05.4: ¤ → A \\seq (B \\seq A)", ink="shown 98", status="holds with a change the ink shows",
       note="2 candidates pass, A -> (B -> A) and A -> (B -> B) (the second turns into the first by exchange of premises); the ink has the first, which pages 17 and 18 also name")
def _():
    sh = ["A -> A", "A -> B"] + [p % x for p in ("%s -> (%s -> %s)", "(%s -> %s) -> %s") for x in itertools.product("AB", repeat=3) if x[0] == "A"]
    ts = [s for s in sh if taut(s)]; des = {Fr(1, 2), Fr(1)}
    base = all(valid(s, RM3, des, VAL) for s in FREGE.values()) and all(not (a in des and RM3["imp"][a, b] in des) or b in des for a in VAL for b in VAL)
    left = [s for s in ts if not valid(s, RM3, des, VAL)]          # the others cannot give A -> (B -> A)
    return base and sorted(left) == ["A -> (B -> A)", "A -> (B -> B)"] and cd.covers(cd.D(cd.AX_C, cd.I("A", cd.I("B", "B"))), cd.AX_K), f"{len(ts)} identical, {len(left)} pass: {left}"
tautclaim(16, "r06.3", "axiom", "Second formula of Frege's system.", FREGE["S"])
@claim(16, "r07.2", "reading", "The third formula of Frege's system, the one called dispensable in r10.", "(A -> (B -> C)) -> X, X an implication formula in A, B, C each once, identical, X not the premise itself",
       rep="r07.2: ¤ → (A \\seq (B \\seq C)) \\seq (B \\seq (A \\seq C))", ink="shown 98", status="holds with a change the ink shows",
       note="within this shape 1 candidate; without the shape a family (every implication formula derivable from the first two would do). The ink has the candidate")
def _():
    pr = "(A -> (B -> C))"; c = []
    for p in itertools.permutations("ABC"):
        for f in ("(%s -> (%s -> %s))", "((%s -> %s) -> %s)"):
            x = f % p
            if x != pr and taut(f"{pr} -> {x}"): c.append(x)
    return c == ["(B -> (A -> C))"], f"candidates in the shape: {c}"
tautclaim(16, "r08.1", "axiom", "Fourth formula of Frege's system.", FREGE["CON"])
@claim(16, "r09.1", "reading", "The remaining formulas of Frege's system, which with r08 make the 'three' of r10.", "implications between A and not-not-A style formulas (at most two bars): which sets complete r05-r08",
       rep="r09.1: ¤ → A \\seq \\overline{\\overline{A}},\\ \\overline{\\overline{A}} \\seq A", ink="shown 97", status="holds with a change the ink shows",
       note="exactly 1 set passes: both formulas are needed (negation read as 'always true' or 'always false' satisfies all the others). The ink has both, with a comma")
def _():
    n = lambda k, x="A": "~" * k + x
    cand = [f"{n(i)} -> {n(j)}" for i in range(3) for j in range(3 - i) if taut(f"{n(i)} -> {n(j)}")]
    im = {(a, b): (not a) or b for a in BF for b in BF}
    ms = [{"imp": im, "not": {a: k for a in BF}} for k in BF]
    base = all(valid(s, m, {True}, BF) for m in ms for s in (FREGE["S"], FREGE["C"], FREGE["CON"], "A -> (B -> A)"))
    good = [S for r in range(1, 5) for S in itertools.combinations(cand, r) if all(any(not valid(s, m, {True}, BF) for s in S) for m in ms)]
    mini = [S for S in good if not any(set(X) < set(S) for X in good)]
    return base and mini == [("A -> ~~A", "~~A -> A")] and cd.covers(derive.frege_reverse(), cd.REV), f"minimal sets: {mini}; with both, the converse contraposition is derived"
@claim(16, "r10.1–r10.4", "provable", "The third formula is necessary (as transcribed: not derivable from the others).", "derive exchange of premises from r05 and r06 by substitution and detachment",
       rep="r10.1: notwendigkeit → entbehrlichkeit", ink="shown 90", status="holds with a change the ink shows",
       note="refuted by a derivation from the first two formulas alone. The doubt is already on record at the head of the page, so it is not entered again; the outline agrees with the cutting of Entbehrlichkeit")
def _(): return not cd.covers(derive.frege_third(), cd.AX_C), f"derived in {cd.prove.steps if hasattr(cd, 'prove') else '?'} detachments, hence dispensable"
@claim(16, "r10–r11", "provable", "The three formulas on negation can be replaced by the one of r11.", "derive r08 and both formulas of r09 from r05, r06, r11; and r11 from r05, r06, r08, r09")
def _():
    a = derive.frege_last_three(); ok = all(cd.covers(x, y) for x, y in zip(a, (cd.CON, cd.DNI, cd.DNE)))
    return ok and cd.covers(derive.frege_reverse(), cd.REV) and same("(~B -> ~A) -> (A -> B)", "16.r11"), "both directions derived by detachment"
@claim(16, "r10.8", "reading", "Which three are replaced.", "r11 replaces the last three (line before); it does not replace the first three: r06 is not a consequence of r11, r05, r07, r08, r09", rep="r10.8: lauter → letzten", ink="unclear 45", status="open",
       note="the calculation shows it is the last three of six that are replaced, so the sense asks for 'letzten'; but the outline matches the one cutting of 'lauter' (p. 23) and there is no cutting of 'letzten'")
def _():
    # r06 is not a consequence of the others: 3-valued implication (Lukasiewicz)
    L = {"imp": {(a, b): min(Fr(1), 1 - a + b) for a in VAL for b in VAL}, "not": {a: 1 - a for a in VAL}}
    rest = ["(~B -> ~A) -> (A -> B)", "A -> (B -> A)", FREGE["C"], FREGE["CON"], FREGE["DNI"], FREGE["DNE"]]
    return all(valid(s, L, {Fr(1)}, VAL) for s in rest) and not valid(FREGE["S"], L, {Fr(1)}, VAL), "r11 replaces the last three (line before) and not the first three: r06 fails in the 3-valued table that satisfies all others"
tautclaim(16, "r11.1", "axiom", "The one formula is identical.", "(~B -> ~A) -> (A -> B)")
C.append((16, "r11.2", "reading", "Something stands between the formula of r11 and the words after it.", "-", "r11.2: ¤ → \\Big\\}", "shown 85", "holds with a change the ink shows", "-",
          "the calculation says nothing here. No formula: a brace that takes r10 and r11 together; the three outlines after it are the three words transcribed", None))
tautclaim(16, "r12.5", "axiom", "First formula of the system of Lukasiewicz.", "(A -> B) -> ((B -> C) -> (A -> C))")
@claim(16, "r13.1", "axiom", "Second formula of the system of Lukasiewicz.", "A -> ~A -> B)   (as typed, one bracket never opened)", rep="r13.1: A \\seq \\overline{A} \\seq B) → A \\seq (\\overline{A} \\seq B)", ink="shown 98", status="holds with a change the ink shows",
       note="as typed no formula; of the places for the bracket only one gives an identical formula")
def _(): return same("A -> (~A -> B)", "16.r13"), "as typed the brackets do not balance"
@claim(16, "r13.1", "reading", "Repaired: A -> (not-A -> B) is identical, the other bracketing is not.", "taut(A -> (~A -> B)); not taut((A -> ~A) -> B)", ink="shown 98", status="holds with a change the ink shows", note="the repair of the line before; exactly one candidate passes")
def _(): return taut("A -> (~A -> B)") and not taut("(A -> ~A) -> B"), "truth tables"
tautclaim(16, "r14.1", "axiom", "Third formula of the system of Lukasiewicz.", "(~A -> A) -> A")
@claim(16, "r12–r14", "provable", "The three formulas are another system for the same purpose.", "derive r05, r06 and r11 from r12, r13 (repaired), r14 by substitution and detachment", note="with these the system yields everything the other yields")
def _():
    l = derive.lukasiewicz(); return all(cd.covers(a, b) for a, b in zip(l, (cd.AX_K, cd.AX_S, cd.REV))), "all three derived by detachment"
@claim(16, "r17.1", "axiom", "Nicod's formula is identical.", "X|Y = ~(X & Y); (A|(B|C)) | {(D|(D|D)) | [(E|B) | ((A|E)|(A|E))]}, grouping by the length of the strokes",
       note="agrees sign for sign with Nicod's axiom under A,B,C,D,E for P,Q,R,T,S")
def _():
    n = lambda x, y: not (x and y)
    f = lambda a, b, c, d, e: n(n(a, n(b, c)), n(n(d, n(d, d)), n(n(e, b), n(n(a, e), n(a, e)))))
    return all(f(*v) for v in itertools.product(BF, repeat=5)), "32 rows"
nc(16, "r16–r17", "provable", "Nicod's formula alone gives a system of the propositional calculus.", "known; the derivation from the stroke formula was not carried out")
PM = [("r18", 1, "~(A | A) | A"), ("r20", 1, "~A | (B | A)"), ("r20", 2, "~(A | B) | (B | A)"), ("r21", 1, "~(~A | B) | (~(C | A) | (C | B))")]
for r, t, s in PM: tautclaim(16, f"{r}.{t}", "axiom", "A formula of the system of Whitehead and Russell.", s, tok=t)
@claim(16, "r18–r21", "provable", "The four formulas are the system of Whitehead and Russell.", "X -> Y read as ~X | Y: derive r05, r06, r11 from the four by substitution and detachment", note="the fifth formula of Principia (association) is not on the page and is not needed")
def _():
    r = derive.russell(); return all(cd.covers(a, derive.oo(b)) for a, b in zip(r, (cd.AX_K, cd.AX_S, cd.REV))), "all three derived by detachment"
SG = "((A -> (B -> A)) -> (((~C -> (Q -> ~P)) -> ((C -> (Q -> R)) -> ((P -> Q) -> (P -> R)))) -> T)) -> (U -> T)"
def tup(f): return f[1] if f[0] == "var" else ("n", tup(f[1])) if f[0] == "not" else ("i", tup(f[1]), tup(f[2]))
@claim(16, "r19, r22", "axiom", "The bracketed formula right of the Russell formulas (r19 runs on in r22) is identical.", "taut: " + SG, note="one formula in two rows, last arrow of r19 repeated in r22; the uncertain reading of r19 is confirmed")
def _(): return taut(SG) and tup(parse(SG)) == derive.G_, "truth table, 7 letters"
@claim(16, "r19, r22", "provable", "The one formula suffices as a system (it has the shape {(C -> (D -> C)) -> (F -> V)} -> (U -> V) of page 19).", "derive from it alone A -> (B -> A) and F, then r06 and r11", note="substitution and detachment only; follows the course of pages 19 and 20")
def _():
    z = derive.single(); return all(cd.covers(a, b) for a, b in zip(z, (cd.AX_K, derive.F_, cd.AX_S, cd.REV))), "all four derived by detachment"
nc(16, "r01–r02", "other", "All identical formulas are to be derived from a few.", "states the problem; the completeness proof is not on these pages")
