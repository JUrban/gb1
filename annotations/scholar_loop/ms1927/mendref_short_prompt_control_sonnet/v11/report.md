# Referee report

**Verdict: stands** (certainty 92).

## The statement
It is the page's. Axioms 1)-5) (page 9, r11-r23), 6) (r27-r28), 6a) and 6b) (page 10, r08-r15), 6*) (r18-r20), the meaning of "commensurable" (page 11, r01-r04, inserted into page 12) and 6**) (page 11, r05-r10) are used as written. "Non-empty classes" is added and declared; it is needed, since an empty first class would falsify 6). The converse, independence and the equivalence with 6b) go beyond the item and are presented as such.

## Steps (steps.tsv)
All follow. Looked at hardest:
- **A, B1-B3:** complete. B2 covers all three cases of 6**); B3 covers both classes and needs only A.
- **C:** all three models satisfy what is claimed. Without 6*), "commensurable" has to be read for existing parts only; the common-measure reading gives the same class (J05). Density of the a+b√2 is used without argument (standard).
- **D, 6*):** the text says "mε≤δ". For the β-ε half that is not enough: equality puts β-ε in the lower class (J04). ε may be taken arbitrarily small, so mε<δ is available and the step holds. A wording point, not a gap. That the upper class of this cut is non-empty (m≥2) is not said; it is immediate.
- **E1:** the old parts are justified from D, and A is rightly run in the extension.
- **E2:** the inequalities check out. To use 6b) one adjoins the missing reals and carries the addition over; this is left implicit and is routine.

## The first reader's programs
`proof/checks/run_all.py`: 24 of 24 pass. The order checks K07-K11, K17, K18, K24 enumerate the small configurations they name. Weaker than their use:
- **K13:** samples of the lexicographic order; 6**) and most of 1)-5) in that model are not tested.
- **K14:** tests the multiples and the missing half; neither axiom 5), density, nor the ungenerated cut.
- **K19:** tests two linear inequalities and integer instances; the final bound with 2/N, the embedding and the use of 6b) are not tested.

K16 assumes mε<δ where the text says ≤. K21 contains assertions that could hardly fail (an illustration only). The item's opening claim that "every calculation and order step" was checked by program is somewhat too broad; the closing list of what rests on argument admits part of this.

## My own checks (checks/run_all.py, 7 of 7 pass)
- J01: lemma A on very close pairs in Q(√2).
- J02: the statement on positive Q(√2): only the threshold generates the rational cut; at √3 6**) fails together with 6) (sampled).
- J03: the order argument of B on 7-point chains.
- J04: the boundary case in D.
- J05: the model without 6*).
- J06: the bound in E2.
- J07: without 6a) the conclusion can fail.

These are samples; no finite model of the axioms exists, so the proof itself was judged by reading.
