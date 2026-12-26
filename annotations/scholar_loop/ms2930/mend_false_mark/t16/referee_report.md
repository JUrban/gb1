# Referee's report: replacement of parts, contexts of any depth (R150, R168)

**Verdict: stands.** I found no step that fails to follow.

## The statement

Page 71 r05-r08 says: if 𝔄 occurs in 𝔖 "als Bestandteil im Sinne des Aussagenkalküls" and 𝔗 comes from 𝔖 by putting 𝔅 for 𝔄 everywhere, then 𝔖 is überführbar in 𝔗. r13-r14 add the step from 𝔄(a), 𝔅(a) to (x)𝔄(x), (x)𝔅(x). "Überführbar" is defined in r02 as: 𝔄 ~ 𝔅 provable. The theorem has this conclusion in this sense, for the calculus of p. 63.

* The premise "𝔄 ~ 𝔅 derivable" is not written in r05-r09, and the answer says so. Without it the sentence is false (J10). r13 has the corresponding premise for (x).
* The theorem goes beyond the page: → and ~, (Ex), any nesting, replacement at some places only. The page's sentence is the special case. So it is the statement of the page, with the omitted premise supplied.

## The steps

* **Cases 0-6.** I tested every link of the chains against only the equivalence it cites (J03). In case 3 the page's one-sided r09 is used twice with commutativity between, and the four links join. Case 5 uses cases 2 and 4 on ¬F₁ ∨ F₂, which has more signs than K. This is harmless, because they are used as lemmas on F₁~G₁ and F₂~G₂, not as induction hypothesis. The same holds of case 6.
* **Case 1.** The insertion is into a derived formula, as p. 63 r13 allows. Proper names at a place of H are not mentioned; r13 covers them.
* **Case 7.** The hypothesis of induction is applied to K₁(a), which has one sign fewer, and its two results are formulas. Both conditions of the schema are named and hold: a is new, so not in (x)F₁(x); x is not in G₁(a) by p. 63 r21. The converse needs x not in F₁(a), which holds since (x)F₁(x) is a formula. With a letter that K already holds, the schema is refused (J08), so the word "nowhere" is needed.
* **Case 8.** "The same" is justified; the conditions change sides, and both hold.
* **The propositional calculus alone; conditions 1-3.** Correct (J01, J10-J12).

**Case 3, the premise F₂ ~ G₂.** The hypothesis of induction gives F₂ ~ G₂ only where H stands in K₂. If H stands in one member only (as in H & C, or with replacement at some places only), the second use of r09 has no premise, and this case is left out.

**A remark, not a gap.** Case 7 uses the formulas and schemata of p. 63 for a new letter a and for every bound letter x. Read as schematic letters, that is what p. 63 gives. If x and a are taken as those two letters only, then r21 forms only formulas with (x), and for (y) p. 66 r09-r25 must be cited; Bernays removes there the special role of a and x. For the free letter, insertion alone suffices (J09). I advise adding "p. 66 r09-r25" to case 7.

## The first reader's programs

All 16 checks pass when run. The checker of derivations tests each line for itself, and it does not use the builder. K04 is complete, as it says: my own count of the contexts is also 1471. Two checks test less than their wording suggests:

* **K02** compares a table entry with itself (x = y, u = v), so it cannot fail.
* **K03** asks whether a function of one truth value is among all four such functions, so it cannot fail either.

Both facts are true and trivial. K12 is a weak control (it only negates formulas and misuses one rule). The checker admits every bound letter in the schemata (see the remark).

## My own program

`checks/run_all.py` uses none of the first reader's code. It prints 12 checks, all PASS.

* The implication (𝔄~𝔅)→(K[𝔄]~K[𝔅]) is identical for all 24,652 propositional contexts with at most three signs (J01).
* A small kernel of my own, in which only the rules make theorems, carries out cases 0-8 for all 12,436 contexts with quantifiers and at most three signs over H(a), H(b), Q(a,b) (J04), and for 200 random deeper ones with a two-place H (J05).
* The statement itself, tested by models: ¬(z)¬R(z,a) for (Ez)R(z,a) in 1,140 contexts, no countermodel in domains of one and two things (J06).
* The kernel refuses violations of the conditions (J07, J08).

No counterexample was found.
