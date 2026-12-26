# Referee report: R101, R103 (n08, pages 50-51)

**Verdict: stands, with a gap** (certainty 75).

## The statement

The page says that V does not belong to the relations formed before, however the boundary is drawn, and argues it from the quantifier (ER) (050 r22 - 051 r04). On the axiom: with definite basic relations it is not to be expected, "(countability)"; as a demand on them it puts the manifold into their domain (051 r11-r15). The reader proves something narrower in scope and stronger in kind: for K from finitely many basic relations with + and times, and number quantifiers only, (1) reducibility fails and (2) for one constructed P, V is outside K. It is the page's **in part**.

## Steps

- S1, S4, S6 are on the named rows. S5's bracket about "every boundary" is the reader's gloss, true for the sense of form.
- S2, S3, S7, S19 are assertions of the page, not inferences; the two new readings do not change the argument.
- **S8**, as worded in proof/steps.tsv, is false: "for every P and every K the claim is false" contradicts S17. answer.md says it correctly ("not for every P and K"). Its "V is always in K" for the countable K also needs P to be written in the language: with an arbitrary P a countable K can miss the union. Mend: say "there are K such that V is in K for every P so written".
- **S16** does not follow as written. Tr reads X only at pair codes. If the pairing is not onto, X_R may hold a junk number p0, and the cut of c_n + 3^-p0 satisfies P and S and is no R_n (J02). Mend: take Cantor's pairing shifted to 1, 2, ... (onto, J03), or require that X_R hold pair codes only. With that, S17 goes through.
- S9-S15 follow. The recovery (f) is right: I rechecked the two cases by hand and exhaustively (J01). S12 needs the unstated convention that the sequence has a place for every variable of e.
- S18 follows once binary relations are read off the unary D by pairing.
- S19's "uses" column says that no finite list satisfies the axiom. Unqualified this is false: with = alone the axiom holds (J04). answer.md has the needed restriction.

## Principles

Arithmetization, induction on formulas, excluded middle, the diagonal, and Loewenheim-Skolem (for the side remark only) are named and needed. Completeness of the reals for c is used unnamed, harmlessly.

## The reader's programs

All 10 pass. Four test less than claimed:
- K01 is a string test on one row of the page as read.
- K04 compares two copies of the same recursion on numbers mod 3; it codes no formula and exhibits no Sat formula.
- K07's conditions 3 and 4 cannot fail (the midpoint test is true by construction), and only finite chains are used; it says nothing on whether R_n is admitted, which S14 cites it for.
- K09 has one relation variable, two number variables and only "=", not "every expressible A".

K02, K03, K05, K06, K10 are fair instances.

## My checks (checks/run_all.py, 7 pass)

J01 recovery lemma; J02 counterexample to S16 as worded; J03 the repair; J04 "=" alone; J05 finite analogue for S8; J06 uniqueness of Tr needs its "only" clause; J07 union of cuts (finite chains).

## Verdict word and table

"Sound with a supplement" is acceptable: the page's own argument (form) holds, and the rest is supplied with its restriction stated.

The proposed statuses are **not** right.
- R101's line reads "however the boundary is drawn". The supplied proof covers one family of K and a chosen P, and the reader says the extent claim is false for arbitrary K. Keep "stated, tested only", and note the restricted proof (or restate the line).
- R103 has two horns. Only the first is proved (arithmetic basic relations). For the second, the diagonal shows only that the stock is not such a finite list; the reader's own countable K satisfies the axiom without containing all relations. Keep "stated, tested only", with a note on the first horn.

All steps reached.
