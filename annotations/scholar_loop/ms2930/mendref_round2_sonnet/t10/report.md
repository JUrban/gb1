# Referee report: R061 (II, III, IV add no formula in → alone)

**Verdict: stands.**

## The statement

Page 24, r05–r11: adding II, III, IV makes no further formula built with implication alone derivable than from I. `answer.md` proves exactly this, for substitution and detachment. Group III is in the page's form. I looked at the rows of page 22: the fourth formula of I is (B→C)→((A→B)→(A→C)), not the transcribed (A→C) in the middle, and the last formula of IV ends in B, not C. Both readings used by the proof are what the ink shows. They are needed: without that fourth formula the argument of step 0 has no composition law, and with A∼C the statement is false.

The addition on V 1 and V 2 goes beyond the page and is correct. It does not clash with r11–r12, since group V contains V 3.

## The steps (see `steps.tsv`)

Every step follows from what it cites. Points I tested in particular:

* Step 0: the deduction theorem needs A→A besides distribution and I 1. I 1 with I 2 gives it.
* Step 2: every member of every list ends in a variable of P, in each clause. Step 3(d) depends on this.
* Step 3(d): T(X)⇒z is a member of T(X→Z), and d_p is a member of T(X∨Y). The temporary premises T(X) can be removed while the premises of z stay.
* Step 4: all of I 1 to IV 3 are covered.
* The extension to ¬: f₀ must be in P for III 3, and the text puts it there. (c), (d), 4 and 5 are redone for barred formulas.

No gap found.

## The first reader's programs

All 14 pass (41 s). Their judge accepts only axiom instances, detachment and declared premises. The derivations are really built and checked, and controls can fail. One check tests slightly less than it says: K01 reports distribution "from I2, I3, I4" but allows all of I, including I 1. The claim itself is true (my J01). The lengths of lists and derivations are covered by induction in the text, not by the programs, as the answer says. `checks/build.py` is a leftover assembly script and proves nothing.

## My own programs (`checks/run_all.py`, 7 of 7 pass, 4 s)

They use none of the first reader's code.

* J01: distribution obtained by condensed detachment from I 2, I 3, I 4 only.
* J02, J03: the statement itself on 3238 pure formulas (2 variables, up to 5 arrows) and 3873 (3 variables, up to 4 arrows). Each is either provable in the implication calculus or refuted in a Kripke model in which I–IV hold. No mismatch. The provable side is decided by a proof search, which relies on the deduction theorem.
* J04: the key lemma on random instances of I–IV, V 1, V 2, bars included: 7070 translated members, all provable from implication alone.
* J05: the same for 737 random theorems of I–IV.
* J06, J07: controls (f₀ is needed in P; Peirce's formula and the translation of V 3 are not derivable).

These are samples. The general claim rests on the proof, which I checked by hand.
