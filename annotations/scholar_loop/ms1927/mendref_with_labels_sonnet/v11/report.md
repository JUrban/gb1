# Referee report

**Verdict: stands** (certainty 93).

## Statement
The page's statement: over axioms 1)-5) (page 9), do 6a), 6*) (page 10) and 6**) (page 11, inserted into page 12) give back the cut axiom 6)? The proof proves exactly this (part B). Converse, independence and the two splittings with 6b) go beyond the item; I checked them too and they hold. Readings were taken from the ledger text (the shorthand itself I cannot verify). Non-empty classes are a stated addition and are necessary.

## Steps (all in steps.tsv)
- A1-A3, B1-B3: correct, each from what it cites. B2 covers all three cases of 6**); B3 covers both positions of beta.
- C: the three models satisfy what is claimed. In the model without 6a), 6**) holds for every base magnitude (r*omega with r real).
- D, 6*): the text says m*eps <= delta. In the case m*beta > alpha, equality would give m*(beta-eps) = alpha, so that eps would not do. The step also cites "arbitrarily small" eps, so one with m*eps < delta can be chosen. Imprecise wording, not a gap.
- E, first point: uses that old and extended order agree on old magnitudes. This is immediate from agreement of addition and axiom 4) in the old system. A carried into the extension needs only what is named.
- E, second point: additivity bounds, embedding and transport to an extension are sound.
- "Table of results" is bookkeeping; the table is not available, so not decided.

No case left out that matters; no unproved non-standard appeal found.

## The first reader's programs
All 24 pass. K01-K11, K15-K18, K20, K22-K24 test what they say (several on samples or small order configurations, mostly declared). K16 tests the strict m*eps < delta, not the text's <=. Testing less than the text cites them for (4):
- K13: does not test 6**) in the model (nor 6*)); samples only.
- K14: does not test density or that the cut at 1/2 is not generated.
- K19: derives N(beta+gamma) < (p+q+2)alpha, but not the passage to f <= (p+q+2)/N; the lower bound is a sample with whole numbers.
- K21: its assertions hold by construction and cannot fail (the side remark itself is true).

The header of answer.md, "every calculation and order step checked by program", is therefore somewhat generous.

## My own program (checks/run_all.py, 7 of 7)
Lemma A on 3000 random exact triples in Q(sqrt2), with controls where it fails without 6a) or 6*); part B in contrapositive form on 2000 cuts; the D 6*) equality case; the E bounds including f <= (p+q+2)/N; the three independence models, including non-generation at 1/2 and 6**) at an irrational cut. These are samples. The systems are infinite, so the statement cannot be exhausted by small cases; the general argument was checked by hand.
