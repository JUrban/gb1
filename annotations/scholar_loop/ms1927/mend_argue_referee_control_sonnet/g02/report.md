# Referee report: R023, R119, R120, R121

**Verdict: stands, with a gap** (certainty 70). I found no false conclusion and no wrong idea. The gaps are short and can be closed.

## The statement

A (p10 r01–r20, p11 r04–r10), B and C (p108 r15–r22) and D (p56 r01–r02) are the page's claims. "Zerlegen" read as equivalence is fair. C is proved only if the set axioms can be satisfied, with separation taken fully. The page itself says (p108 r09–r11) that this is no easier to see than for the number axioms. No argument of the page's own is misreported.

The reader did not notice that p108 is the notebook's page 52 and p56 its page 53. So p56 r01 ("andererseits") follows directly on the Skolem sentence. This supports the reading of X17.

## Steps

- **S10, first gap.** Axiom 6\*\*) applies only to a cut with two non-empty classes, and the restricted cut is not shown to have them. Without 6a) one class can be empty (J04). Closure: take a in the first and b in the second class. By 6a) some α/n is below a and some nα is above b.
- **S12.** Only 4), 5), 6) are argued for normal sets. 1), 2), 6a) are immediate. For 3), which S13 uses for one-to-oneness: by Archimedes for fractions there is r in M with r+s outside M, where s is in N (J02).
- **S11, S15, B: unnamed premise.** There must be at least one magnitude. Axioms 1)–6) hold vacuously in the empty system, which can be extended, so 6b) fails there (J03), and it corresponds to no other system. The lecture surely presupposes a magnitude; the account should say so.
- **S13.** Only the inclusion of φ(β+γ) in the sum is shown. The converse is one line: nmβ+mnγ exceeds (pn+qm)α.
- **S17.** p12 r24–r25 only defines M+N. That the sum does not depend on the unit is p13 r01–r03, proved by S13.
- **S5.** Cancellation is not written on p9. It follows from 3) and 4).

The other steps follow. S6–S9, S11 (with a magnitude), S14, S19, S22, S24 and S25 I checked by hand. The principles named (totality of normal sets, choice in S22, induction, least number) are used where stated. p26–p27 carry the postulate S12 cites; p25 is in no folder. A smaller point: p108 says "no easier" to see, not "not easy".

## The reader's programs

All of K01–K11 pass; they are samples. Five test less than the account takes from them:

- K01: its last assertion cannot fail (J09), and 6\*\*) is not tested (it does hold, J05).
- K05: one inclusion only.
- K06: axiom 4) only, though cited for S12.
- K07: neither 4), 5) nor properness.
- K08: a product inequality that S19's argument does not use.

K09 is a logical truth on small sets. "Steps computed" in `verdict.tsv` should be read as "sampled".

## My checks (`checks/run_all.py`, all pass)

J01 both inclusions of S13; J02 axiom 3) for normal sets; J03 the empty system; J04 the need for 6a) in S10; J05 independence of 6\*\*) in the first countermodel; J06 density; J07 the product of pair sets against M·N (p13); J08 witness closure on random relations and formulas; J09 the vacuous assertion; J10 the iterates of S24.

## Statuses

"Stated without proof" is the right verdict. R023, R119 and R121: "stated, proof supplied by a reader" is right, once the lines above are added. R120: the status in `verdict.tsv` drops the condition that `answer.md` states. It should read "proof supplied by a reader on condition that the axioms can be satisfied, separation taken fully".
