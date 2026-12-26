# Referee's report: page 16, do the long formula and Nicod's yield a full system?

**Verdict: stands, with a gap; the gap is small and closed below.** The result is right. What is missing is a restriction on lemma 4(a).

## The statement

I compared r12–r14 and r17–r22 with the photographs. The formulas are the page's, with r13's bracket after the arrow and the arrow at the line break taken once. The brackets of r17 follow the stroke lengths. The rules are substitution and detachment, and for Nicod "from A and A|(B|C) infer C", as the lecture account gives it (R043).

What is proved is exactly the item. The page itself writes no sentence "these suffice"; it calls the lists "systems" under the heading "Problem der Ableitung aller identischen Formeln aus einigen" (r01–r02). So completeness is what the lists are for, and `answer.md` says correctly that the page does not assert it. For Whitehead and Russell it is proved from the four formulas on the page.

## The steps

* **§1, 1–6.** Followed by hand; all correct. F contains neither T nor U, so the substitutions do not interfere.
* **§2, 1–5.** Recomputed with my own code as worded (J06). In step 4 the Σ of the result belongs to the new P, not to A/(B/C).
* **§2, 6–9.** Step 6 is terse (chain rule, X→Z, X→Y); the program supplies the derivations. The three formulas in 7–8 are Łukasiewicz's.
* **§3.** Only a list of stations, but the full derivations are in `proofs.txt`, which I checked line by line (J02–J05).
* **§4(a): the gap.** The deduction theorem is stated for "the derivation", by induction from K and S, after the rules were fixed as substitution and Nicod's detachment. Read so, it fails or is not proved:
  * Substitution into a premise: from A comes B, but A→B is not identical.
  * Nicod's rule with Y ≠ Z: S covers only X/(Z/Z). The case X/(Y/Z) would need (H→(X/(Y/Z)))→((H→X)→(H→Z)), which is not mentioned.
* **Closing it.** Restrict (a) to derivations whose lines are premises, theorems already proved, or results of detaching X→Y from X. No substitution is made after a premise has entered. K and S (with H→H) then give the induction in all systems, since X/(Y/Y) is X→Y. The restriction costs nothing: (b) supplies theorems of the form X→(Y→Z), (c) uses only their instances and such detachments, and (d) adds only instances of (X→φ)→((¬X→φ)→φ).
* **§4(b)–(d).** Correct. The table lemmas for the stroke and for ∨ are in the original signs, so the result is not only for translated formulas.

## The first reader's programs

`run_all.py` does not start in the folder as delivered: it looks for `tools/` and `units/` inside `proof/`. Started with the paths set right, and unchanged, it gives 20 PASS in 12 seconds. The kernel makes theorems only by axiom, substitution and detachment, and a second routine replays each proof. K13–K17 are complete within the stated bounds. I found no check that tests less than it says. K02 compares letters and strokes only; its brackets are typed in by the reader, as the message says, and they agree with the photograph.

## My own programs

`checks/run_all.py`, 14 checks, all PASS, none using the first reader's code:

* J01: the nine axioms, typed from the photograph, are identical.
* J02–J05: all 505 lines of `proofs.txt`, parsed as text, follow by the page's rule and end in K, S, N.
* J06: Nicod's formula gives D/(D/D) as worded.
* J07–J09: my own Kalmár procedure from K, S, N proves all 216 identical formulas in three letters with at most three connectives, the long formula, and Łukasiewicz's three. It yields nothing for the non-identical ones tried.
* J10–J11: A/B and A→¬B imply each other from Nicod's formula alone, and A∨B and ¬A→B from the four of Whitehead and Russell. With J07 this gives a second route to completeness in the original signs.
* J12–J13: attempts at refutation. Of all three-valued tables (one or two designated values, closed under the rule), 34 satisfy Nicod's formula and 264 the long one; none refutes K, S or N.
* J14: the two facts behind the gap in 4(a).
