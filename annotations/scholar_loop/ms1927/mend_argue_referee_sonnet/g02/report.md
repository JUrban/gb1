# Referee report

**Verdict: stands, with a gap** (certainty 72). The gap is small and closed below.

## The statement

The four claims are on the rows named (p10 r01-r20, p11 r04-r10, p108 r17-r22, p56 r01-r02). The pages give no argument for A, B or D, and C cites Skolem. So "stated without proof" is right.

What is proved is the page's statement in part:
- A and B carry an added premise, that a magnitude exists. It is needed: the empty system makes them false. The reader says it is his step.
- B needs "every division" read in full. The reader says so.
- C is proved only on a condition the page does not state. No unconditional proof can be expected.
- D is the page's.

## The gap (S13)

The proof that phi keeps sums shows only that phi(beta+gamma) lies in phi(beta)+phi(gamma). The other inclusion is not argued, and S14, S17 and S18 use the equality. It closes in one line: from a*alpha<n*beta and b*alpha<k*gamma follows (a*k+b*n)*alpha<n*k*(beta+gamma). K05 tests only the direction that was argued.

## Other steps

- S5-S12, S14, S15, S18, S19, S22, S24, S25 follow. In S10, non-emptiness of the restricted classes is not said (immediate from 6a and 6*). In S19, the last "hence everywhere" uses density and Archimedes without saying so (immediate).
- The principles named are the ones used. I found no other silent one of weight.

## Where "supplied" or "on the page" is off (none breaks the proof)

- S13: p12 r15-r17 already states, with parts alpha/m, that the set is normal and that different magnitudes give different sets.
- S6 is asserted on p10 r01-r02. S24's infinite set is named on p54 r05-r07.
- answer.md says that p108 r09-r11 calls satisfiability "not easy to see". The page says it is at least not easier to see than for the axioms of number theory or of the reals.
- "p53 fixes what a property is" is too strong. p53 says which predicates can be formed, and p56 r02 says the axioms do not exclude all concept formations. The restricted reading is a reading.

## The condition on C (R120)

"Also with full separation" is more than is needed. If the restricted axioms have a model, it is infinite (S24), and compactness (upward Loewenheim-Skolem) gives an uncountable model beside the countable one. This uses a principle the page does not name. The reader's conditional statement is still true, and it follows the page's contrast with p56.

## Table of results

The proposed statuses for R023, R119, R120 and R121 are right as words. The restriction "systems containing a magnitude" concerns magnitudes only: for the reals, axiom 4 gives a unit.

## The first reader's programs

All sixteen pass. All are samples or small cases. Four test less than their line or the text says:
- K01: the "no half" assertion holds by construction.
- K05: one inclusion only.
- K07: axiom 4 in the extension is not tested.
- K14: the axiom 5 assertion, (s/2)*2=s, cannot fail.

K15 builds beta as a root, so it is no test of "onto" in S17 (its line does not claim one outright).

## My checks (checks/run_all.py, seven, all pass)

- J01: the missing inclusion.
- J02: lexicographic pairs satisfy 6** at an irrational cut.
- J03: there is no smallest magnitude above that cut, so 6** without 6a does not give p12's "onto".
- J04: a+b*sqrt2 with whole a, b satisfies 6**.
- J05: the diagonal step on four things.
- J06: the S6 cut has no generator in the lexicographic pairs.
- J07: axiom 4 for lower classes with irrational bounds.

I found no counterexample. p14 and p53-p55 I read only as rows, without photographs.
