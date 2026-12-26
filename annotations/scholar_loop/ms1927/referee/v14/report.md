# Referee: removal of the free variables with quantifier axioms (item 8, X48)

**Verdict: stands.** Certainty 93. No step fails. Two remarks on wording are below; neither is a gap.

## The statement

Page 88 r03-r08 removes all variables of a proof resolved into a tree. Page 91 r11-r19 takes this over for the calculus with (a), (Ea): from the end formula up to the lowest passages A -> Ba / A -> (a)Ba and Ba -> A / (Ea)Ba -> A. That is the theorem of `answer.md`: the same rules, the same stopping place, the same condition on a, and the form of the axioms of page 91 r21-r24 as point 4. It is somewhat more general.

Page 99 is only in `whole.md`. It says that the free variables are removed "nach dem früheren verfahren"; the eps axioms are formulas, so the theorem applies. Pages 93-96, where an eps may be introduced only after a uniqueness proof, are not covered. The answer does not claim them.

The change at 88 r08.12 (zahlersetzung to spezielle ersetzung) is needed: a numeral cannot stand for a formula variable. The sign, with its open loop at the foot, matches the gallery's "speziell", not its "zahl".

## The steps

* **Lemma, holes.** Correct. The only real case is a formula variable with an argument. It uses that the hole c does not occur in the value of that variable, which holds. The induction must run over terms and formulas together, since eps terms contain formulas.
* **Lemma, main induction.** Correct, also when the value of a formula variable has parameters.
* **Substitution.** rs is closed because s gives a value to every variable.
* **Quantifier rules.** Correct. As is closed, so the condition on a survives. Under s* only a stays free in the premise. The dual rule and detachment likewise.
* **Induction.** Correct. K0 and Ka -> Ka' under s and s* are the premises of the rule with conclusion Kt, t closed.
* **Point 4 and the next round** (a numeral for a, then again). Correct.

Remarks:

1. The end piece is defined as reached "without crossing an obstacle", and induction is an obstacle, yet K0 is "treated further". The proof of K0 should be counted in the end piece, or K0 be left as a premise.
2. Point 3 ("only detachments remain") is true only up to bound letters, as the answer lays down. With letters on paper, and the proposed lettering by depth, an axiom (a)Ka -> Kb with a binder inside b needs one renaming after its substitution (J04). Page 76 allows it.

## The first reader's programs

As delivered, 11 of 12 pass. K08 stops because `logic.py` is sought in `proof/tools`; with the right path it passes.

* K01 is a random selection from its grid.
* K02, K04, K05 are samples and are called so. In K04 and K05 the closed replacements vary only for individual variables; every formula variable left over gets 0=0. The theorem allows any closed formula. My J02 fills this.
* **K10** runs the example of n18 through the step. The second half of its line, that the gap lies in the list for the expansion, is not computed.
* **K11** uses only proofs without eps. Its line does not say so.

K10 and K11 thus test less than claimed; the proof rests on neither.

## My own programs

`checks/run_all.py`, 7 checks, all pass, about 8 seconds. The code is my own.

* J01: the lemma on 46563 triples of a fixed grid.
* J02: the theorem on 4566 proofs with different end formulas, built systematically from nine axioms in three rounds (size bounded; rounds 2 and 3 start from the first 900). Each was run with three closed replacements, two with proper formulas for the formula variables, and carried above the first obstacles with 0 and 1.
* J03: 180 runs with inductions, eps terms for the variable, and a quantifier rule below.
* J04, J05: bound letters.
* J06, J07: wrong figures are refused; a numeral for the rule's own variable makes both rules false.

No counterexample turned up. These are bounded searches; the verdict rests on reading the proof.
