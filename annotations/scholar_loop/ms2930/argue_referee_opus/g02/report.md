# Referee's report: the two definitions of infinity (R280)

**Verdict: stands.** One entry of the step table (S11) credits too weak a principle; `answer.md` has it right.

## The statement

It is the page's (read in the photographs). p121 r02 is a noun phrase, "Frage der Äquivalenz ...", with a full stop and no assertion. The clause of p120 r14-r15 is W in the ink (Y(x,u) & Y(y,u) & Y(v,x) → Y(v,y)), not the transitivity of `text.md`, and is the same as p124 r17. The circled cross stands behind r13, so the footnote belongs to D2. In r20 "zweiten" and "ersten" agree with the cuttings I compared, so the direction D2→D1 is read rightly. Neither page speaks of D1→D2. "Posed as a question" is the right word.

## The steps

**S1-S6**: where the reader says.

**S7-S10 (D2w→D1)**: correct. I redid the induction. Suppose x→x' and x'<x'. Then some v, equal to x' or later, has x' as successor, and v has a predecessor w that is x' or later (w = x' if v = x' or if v is the first thing on the way). x and v have the common successor x', so w→x, hence x<x. The outside things matter: a loop there spoils "<".

*Remark.* In the calculus this half substitutes formulas containing a bound formula variable (the chain) for formula variables. The reader says so in §3, but not in the table of §4 or in S8, S10. His support, "as p117 already needs", is not borne out: the visible rows of p117 follow by instantiating with a free A. The nearest support is (X)𝔄(X)→(X)𝔄(X) on p114.

**S11**: the claim is a function f with x<f(x) for *every* x. That follows from the principle (AC) in `answer.md`. It does not follow from dependent or countable choice, as the table entry suggests. Example: take a family of non-empty disjoint sets A_i without a choice function (reals modulo rationals in Solovay's model, where dependent choice holds). Let the things be all i and all (a,n) with a in some A_i; put i<(a,n) for a in A_i, and (a,n)<(b,m) for a, b in the same A_i and n<m. This satisfies D1, but f would choose from every A_i.
The result stands: dependent choice gives a₀<a₁<…; map aₙ to aₙ₊₁ and everything else to itself. He says this in parenthesis ("only the sequence … is used"). His argument for countable choice is right too, but belongs to set theory, not to the page's calculus.

**S12, S13**: correct. Comparability, only called "induction": {y : y in the chain of x, or x in the chain of y} contains a and is closed under f.

**S14**: correct. The allowed relations are closed under definition, singletons are allowed (so identity behaves), D1 holds. With W the layers are disjoint, non-empty and invariant, but there are only 2|E|+1 orbits.

**S15**: correct. Flips outside the exceptional pairs commute with f, so f keeps those pairs, and maps the finite rest one-one into itself.

*Remark.* The model of S15 alone refutes D1→D2 (the order by layers is allowed there); S14 is needed only for D1→D2w. So the aside that the independence argument was "hardly" to be had in 1929/30 is too strong for D1→D2: a model of pairs is of Fraenkel's kind (1922).

**Principles.** Some choice is needed for D1→D2, none is used silently in D2→D1. The correction of the item ("some choice", not "dependent choice") is justified.

## The reader's programs

All ten pass and test what they say. K08, cited for S12, tests that F is one-one and omits a, not that the things of the chain are comparable. K01, cited for S2 and S3, shows only the absence of small finite models.

## My own programs

`checks/run_all.py`, nine checks, all pass: the induction step by itself, the completed order and the disjoint layers (all W-relations of 1-3 things, random ones of 4-7); a control without W; comparability in chains (all partial functions, 1-5 things); a search for a counterexample to S14 with 0, 1 and 2 fixed rational numbers, none found (nor with 3, in a longer run), with controls; S15 with two exceptional pairs; D1 in the model of pairs.
