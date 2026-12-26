# Referee report: note for S. 46 (055 r28-r32 with 108 r00-r01)

**Verdict: stands, with a gap.** Certainty 82.

## The statement
The page states no theorem. The note is a definition: which relations are admitted, with operations given by elementary recursion. answer.md says so itself and then proves results it chose as tests of the definition: (A) the recursions define functions, and own and earlier values are both needed; (B) without the added operations no relation satisfies S(R); (C) how far the definition reaches. These bear on the note but are not its assertion: **in part**. B and C are the reader's own questions. The reading of the note rests on whole.md and the brackets on the photographs; I did not check the shorthand words independently.

## Steps
All are listed in steps.tsv. I found no false mathematical claim.

1. **A: From b to b'** (first gap). The step removes (b',z) and cites only axiom 3 and leastness. A pair can also belong to F as the starting pair (1,g(a)). With successor injective but 1 itself a successor (axiom 3 true, axiom 2 false), b'=1, z=g(a), h elsewhere: the pair cannot be removed and two partners remain (J01). Closed in one line: by axiom 2, b' is not 1, so (b',z) is not the starting pair. Then the step holds.
2. **B: step, witness near a_i** (second gap). "For j the base point this gives d at least 1": what it gives is that d is more than T/2 from 1, which allows d below 1. Closed: if |a_i-1| is at most T, then d-1=c-1, so d=c. Otherwise b_i-1 exceeds T in absolute value and b_i is a number, so b_i>T+1, and d is at least b_i-T/2>1.
3. **Remains** (not a proof step): text.md lacks the rows of 055, but it does have 108 r01; only the body of r00 is missing there.

Smaller points: the induction of the Lemma uses that "alike" is symmetric, which is not said. C1 for irrationals rests on Presburger's elimination, cited and declared as cited; the use made of it is sound. The product paragraph shows the need of an earlier function for the product's own recursion, which is what it claims.

## The first reader's programs
All of K01-K15 pass. Three test less than their line says (none affects a proof step):

* K05 asserts that the tuples are alike and that k<2k; it does not assert that + and product differ (this is plain arithmetic).
* K08 cannot fail: at its two points every condition it can draw agrees by construction (J12). answer.md calls it an illustration only.
* K10 rejects the next number only with the same u, v; the existential over u, v is not tested for a wrong value except in one small filtered search (my J11 finds that search space non-empty and clean for doubling).

The others test finite samples or bounded ranges of what is said; K04 tries only the first nearby witness.

## My own checks
checks/run_all.py, J01-J13, all pass: the counterexample to the step as cited; A on 1..5; the Lemma by comparing rank-1 and rank-2 types inside classes (witness range bounded); the inference on d; random formulas on far pairs; bounded closure for the sum; no term x+c for the product; the rational and root-2 cuts; coprime moduli; the identity of C4; the wording of "Remains". These are bounded tests and support, not replace, the reading of the arguments.
