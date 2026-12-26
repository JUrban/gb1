# Referee report: page 16, completeness of the long formula and of Nicod's

**Verdict: stands, with a gap** (one unnamed choice in the Nicod derivation, step 2.5; closed below).

## Statement

The item asks that the long formula (r19, r22), and Nicod's (r17), each yield a full system. `answer.md` proves that every identical formula in the signs of the system is derivable from each alone, by substitution and detachment, for Nicod by his rule X, X/(Y/Z) gives Z. That is the page's matter (r01–r02: derivation of all identical formulas from a few). The formulas agree with R041 and the photograph. The page giving Nicod's rule (p. 17) is not in my folder; I rely on `lecture_v3.md`. The added results for Łukasiewicz and Whitehead–Russell go beyond the item and hold too. r15 (&, ∨) is rightly left out.

## Steps

`steps.tsv` has one line a step.

* **2.5, the gap.** It says (Σ₁/π(D₁))/π(D) "is a case of 3, since π(D) is of the form A/(B/C)", where step 4 introduced Σ₁ as *any* formula. For arbitrary Σ₁ the formula is equivalent to Σ₁, so it is not even identical (J10). Step 3 with P:=π(D) gives it only for Σ₁ := (E/D)/((D/E)/(D/E)). **Closure:** make that choice in step 4. Then the premise is step 3's formula and Nicod's rule gives π(D) (J11). The first reader's program does exactly this (`fix = {'G1': d}`); the text omits it.
* **2.4, notation.** In its result Σ is no longer the preamble's (E/B)/((A/E)/(A/E)) but (E/Σ₁)/((P/E)/(P/E)), P = A/(B/C). With the preamble's Σ the formula is not identical (J09).
* **1.6, wording.** A→t is not a case of K. It is K with A:=t, detached with t. Nothing is missing.
* **2.6, 2.8, 3.** These are summaries: X→Z from X/(Y/Z), the three stroke facts of 2.8, and the Łukasiewicz and Whitehead–Russell derivations are given only as program listings. The listings of K, S, N check.
* **4a.** The deduction theorem needs that no substitution is made into letters of hypotheses. This is standard, but not said. The program respects it.

Steps 1.1–1.5 follow as written.

## The first reader's programs

All of K01–K20 pass in my run. I read `run_all.py`, `kernel.py` and `derive.py`. Derivations are built by substitution and detachment and replayed by separate code. The completeness procedure asserts that the end formula is the one asked for, and enumerates all formulas of the stated sizes. Minor points, none counted as testing less than claimed: K02 compares only letters and strokes of r17, with the brackets typed into the program by hand; K03 does not compare F directly (S and N pin it); K20 accepts any assertion error. K13–K19 are finite instances; the general claim rests on 4a–4d, as `answer.md` says.

## My own checks (`checks/run_all.py`, 13 of 13 pass)

No code of the first reader is imported.

* J01: the axioms, as I typed them from the photograph, are identical formulas.
* J02–J05: every line of `proofs.txt` follows from those axioms, and K, S, N are reached in all four systems.
* J06–J08: section 1, steps 1–4 and 6.
* J09–J11: the Nicod steps 4–5, the failure as written and the closure.
* J12: my own Kalmár procedure from K, S, N built and rechecked proofs of all identical formulas in → and bar: two letters up to 4 signs (466), three letters up to 3 (216).
* J13: the same for pure stroke formulas (84 and 6), with my own two stroke lemmas from Nicod's axiom and rule. This tests the lemma that X/Y and X→¬Y are interderivable.

I found no counterexample.
