# Referee report: page 16, the long formula and Nicod's formula

**Verdict: stands.** Certainty 95.

## The statement

It is the page's. I compared r17 and r19/r22 with the photographs. The page poses the derivation of all identical formulas from a few, with substitution and detachment. Nicod's rule (from X and X/(Y/Z) infer Z) is on page 17, which is not in my folder; I rely on `lecture_v3.md` for it. The answer proves completeness of each system in its own signs. It adds the Łukasiewicz and Whitehead-Russell systems, which is more than asked and weakens nothing.

## The steps

Section 1 follows exactly as written. Section 4 (deduction theorem, table lemmas, Kalmár induction) is sound; nothing is substituted in a hypothesis. Its lemmas are supplied by program, as stated. Section 3 gives only the order of derivation; the lines are in `checks/proofs.txt`.

Two places in section 2 are badly written but are not gaps:

* **Step 4.** The formula is written with "Σ", defined at the head of the section as (E/B)/((A/E)/(A/E)). Read that way it is not identical. What step 3 and rule (ii) give has the Σ of the *new* P: (E/Σ₁)/((P/E)/(P/E)), where P = A/(B/C). Step 5 uses that one correctly. The text should say Σ′.
* **Step 8.** ¬A→(A/B), ¬B→(A/B) and A→¬¬A are asserted without any reason. They follow from identity, exchange and "X/(Y/Z) gives X→Z" of steps 5 and 6. I derived them myself (J06). The first reader's line-by-line derivations contain them too.

## The programs

`proof/checks/run_all.py` printed PASS on all 24 lines. The derivations are replayed by a separate checker, and the small-formula runs are complete for the stated bounds.

One check tests less than it says. K23 says that substitution in a hypothesis is refused. Its control is instead a "detachment" of A from A and A, which tests no substitution. The list format has no substitution line at all, so the claim is true by construction, and nothing in the proof depends on the control. The rest of K23 is real: I counted 1200 hypotheses removed and none abandoned by its length cut-off.

K02 compares only letters and strokes with the page. The bracketing by stroke length is the reader's reading, supported by the photograph, not a test.

## My own checks (`checks/run_all.py`, 11 lines, all PASS)

* The page's axioms are identical formulas.
* All 505 lines of `proofs.txt`, replayed by my code from those axioms, reach K, S, N in all four systems.
* Section 1 and section 2 steps 1-5 and 6-8, rebuilt in my own code.
* The step 4 countercheck.
* My own deduction theorem and Kalmár procedure, on the replayed K, S, N:
  * long formula, Łukasiewicz and Whitehead-Russell: all 76 identical →,¬ formulas in A, B with at most 3 connectives;
  * Nicod, in the stroke: all 84 identical formulas with at most 4 strokes.
* The three ∨-lemmas for Whitehead-Russell from the four formulas.

These runs test instances. The general claim rests on the induction of section 4, which I checked by hand.

The remark that the long formula is Łukasiewicz's single axiom is marked "unchecked" by the reader; I did not check it, and nothing uses it.
