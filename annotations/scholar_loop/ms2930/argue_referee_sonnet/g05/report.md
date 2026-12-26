# Referee report: g05, p. 88 r03-r05

**Verdict: stands, with a gap (S12, which I close below). Certainty 85.**

## Statement
r03-r05 announce that the formula of pp. 86-87 cannot be derived in the predicate calculus, and that this can be shown without intuitive use of the number series as domain. The reader proves this for F = irreflexive & transitive -> (Ex)(y)not A(x,y). F matches pp. 86-87; p. 85 is held back. The page gives no argument, and the reader says so correctly. I saw r03 and r04 on the row photographs and r05-r06 on the page overview; nothing hints at a method. I did not check the reader's glyph comparisons.

## Steps
S1-S4 are on the rows named. S5-S15 are supplied, and I found them on no page.

- **S7-S11:** correct. The gap placing in S7 works, the quantifier case of S8 uses exactly S7, and the eigenvariable condition is used where needed.
- **S12:** the gap. "Substituting b for a is S9 with a at b's place" needs (A[b/a]) with formulas put in to equal (A with formulas put in)[b/a]. That fails when a put-in formula contains a. Example: A = X -> R(a,c) with X := R(a,c) is true at every arrangement, but R(a,c) -> R(b,c) is not. **Repair:** replace a in the put-in formulas by a fresh letter d. The induction hypothesis covers that replacement. Substitute b for a, then identify d with a by S9. The result still holds. S11 mentions renaming for its own case; S12 does not.
- **S13:** the calculus has a rule renaming bound variables (p. 59), not listed as a case. It is trivial, since a value does not depend on the bound letter's name. p. 64 is held back.
- **S5:** the negation-quantifier exchange is cited to p. 79. I find it on p. 76; the p. 79 transcription does not show it (I have no photograph).
- **S14, S15:** correct. In S15, R must be held fixed, unlike in "arrangement-identical". The p. 90 step, then S13, gives this.

## Principles
Induction over formulas and derivations is needed. No choice, compactness, completeness or infinite domain is used. S5 is not needed for the proof.

## The reader's programs
All 11 pass. Two test less than their wording:
- **K10** only checks that < on 13 integers is irreflexive and transitive with i < i+1. It cannot fail and does not test the Herbrand route.
- **K02** checks domains of 1-3, yet its message says "no finite domain can serve". That rests on pp. 86-87.

K04-K07 are random samples. K11 is finite validity only, which cannot show equivalence in the calculus (F itself is finitely valid and underivable); its label says "by hand in the calculus". Nothing tests S12, and K01 does not test S15's claim about derivable formulas.

## My own checks (`checks/run_all.py`, 7 pass)
- J01: values of the three premises and F.
- J02: arrangement value agrees with an independent quantifier elimination for dense order (random formulas, 1200 cases).
- J03: S7 exhaustively up to 5 letters.
- J04, J05: initial formulas, both schemas and detachment; dropping the eigenvariable condition breaks them.
- J06: the counterexample to S12's argument.
- J07: the repair.

My first version of J02 used a finite integer grid and failed. A finite grid has end points, so the fault was in my test, not in the proof; I replaced it.

## Reader's verdict
"stated without proof" is the right word for the page. The supplied proof holds once S12 has the extra line. Minor: besides pp. 120-124, p. 103 also uses these three formulas to define infinity.
