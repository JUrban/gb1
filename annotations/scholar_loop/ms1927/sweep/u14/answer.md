# Item 14: R139, the struck list of permitted inferences (unit n11, page 062)

**Item.** Prove, refute, or set aside as a convention the three inferences of R139.

**Outcome: proved.** All three are derivable, and a program checks every step (`checks/run_all.py`). No excluded middle, no double negation, no decidability of E and no non-empty or finite domain is used. Nothing is assumed about absurdity either, so the derivations hold in minimal logic.

## What is to be shown (rows r16–r20, all struck)

1. (r16–r18) From the existence of a thing with E to the invalidity of the impossibility of E, "that is, to the possibility of E".
2. (r18) From the impossibility of E to the non-existence of a thing with E.
3. (r19–r20) From general validity to the non-existence of a thing with the property not-E.

¬A stands for A → ⊥. "Impossibility of E" can be written in two ways, ¬∃x E(x) or ∀x ¬E(x). The page gives no formula, so both are proved.

## Derivations

1a. ∃x E → ¬¬∃x E. Assume h: ∃x E and n: ¬∃x E. Applying n to h gives ⊥. Discharge n, then h. (K01)

1b. ∃x E → ¬∀x ¬E. Assume h: ∃x E and n: ∀x ¬E. From h take a new a with E(a). Then n at a, applied to E(a), gives ⊥. (K02)

2a. ¬∃x E → ¬∃x E. Identity: under this writing the step says nothing. (K03)

2b. ∀x ¬E → ¬∃x E. Assume n: ∀x ¬E and h: ∃x E. From h take a new a with E(a). Then n at a gives ⊥. (K04)

3. ∀x E → ¬∃x ¬E. Assume u: ∀x E and h: ∃x ¬E. From h take a new a with ¬E(a). Apply this to E(a), which is u at a, giving ⊥. (K05)

K06–K08 show that the checker refuses a witness that escapes, a witness that is not new, and a wrong detachment. K09 confirms that rows r16–r20 are struck throughout in the page text.

## Remarks

* The "statement for the checker" of R139 has only items 1 and 3. Item 2 is missing there, and the ledger's formula for it (L07) is an identity. 2b gives it content under the other writing.
* The status should become *stated, proof supplied by a reader*. The list is struck, and the page states the inferences without proof.
* No reading is at stake. I looked at the overview and at rows r18–r20 and found nothing to change that bears on the three inferences. I did not re-read the rows word by word.

## What remains open

Nothing for these three inferences. That minimal natural deduction stands for what may be inferred on the finite standpoint is the readers' stand-in, not something the page says. The converses are not claimed by the list and were not examined.
