# Referee: replacement of parts, contexts of any depth (R150, R168)

**Verdict: stands.** Certainty 94.

## The statement

Page 71 r05-r08: if 𝔄 occurs in 𝔖 at one or more places "als Bestandteil im Sinne des Aussagenkalküls", and 𝔗 comes from 𝔖 by putting 𝔅 for 𝔄 everywhere, then 𝔖 is transformable into 𝔗. r13-r14 add the step from 𝔄(a), 𝔅(a) to (x)𝔄(x), (x)𝔅(x). Transformable means: 𝔄 ~ 𝔅 provable (r02).

The theorem of `answer.md` contains both clauses: a context without quantifiers gives r05-r08, the context (x)H(x) gives r13-r14. It is stronger (mixed contexts, (Ex), only some of the places). The calculus is that of p. 63. The two added conditions are necessary (J02, J11) and are named openly as additions. The statement is the page's.

## The steps

* **0, 2, 3, 4.** Follow.
* **1.** Two things are passed over; both are harmless.
  * The letters t₁,…,tₙ may exchange places, as in H(b,a), while p. 63 r13 inserts for one variable. *Closed:* insert new letters one by one first, then the tᵢ for these.
  * The places may hold proper names. *Closed:* r13 allows a proper name in the insertion. The page's own statement never needs this case, since a name may stay inside 𝔄.
* **5, 6.** ¬K₁∨K₂ and (K₁→K₂)&(K₂→K₁) have more signs than K, so the induction hypothesis could not be applied to them. It is not: "cases 2 and 4" are used as derived rules on F₁~G₁, F₂~G₂. No circle.
* **7.** The delicate step; it follows.
  * r21 read backwards gives that F₁(a), G₁(a) are formulas and that x is in neither.
  * The new letter a is not in (x)F₁(x), so the condition of p. 63 r10 holds.
  * The converse needs x not in F₁(a), which holds because K[𝔄] is a formula.
* **8.** Dual, and really similar.
* **Cases exhaust the formulas.** Yes, by p. 63 r17-r21.
* **Conditions 1-3.** Correct.

One correction to the *Status* paragraph, not to the proof. It lists (Ex) among what is supplied. On p. 71 it is missing, but p. 69 r24-r25 has the (Ex) step for →, and p. 70 r11-r14 prefixes (x)(Ey)(z) to an equivalence. Supplied are the induction, the second member, → and ~, and condition 1. Also, p. 70 r18 (Ersetzbarkeit is agreement of the truth functions) is Bernays's own ground for the p. 65 half and should be cited with R150.

## The first reader's programs

As it lies here, `proof/checks/run_all.py` stops with `No module named 'logic'`: it looks for `proof/tools`. With the given `tools/` on the path, all 16 checks pass.

* **K02 and K03 cannot fail.** K02 compares a table entry with itself, once x=y and u=v are assumed. K03 asks whether a pair of bits is among all four pairs of bits. The facts are true and trivial; the programs do not test them.
* **K04-K11** are real: complete derivations go line by line through a checker separate from the builder. The checker is sound as I read it, with both side conditions of the schemata. K07 is a selection of the contexts up to depth 3; `answer.md` does not call it complete.
* **K12** spoils a line only by negating it, which is mild; J08 is stricter.

## My own programs (12 checks, all pass, 14 seconds)

* J01: the propositional statement by truth tables for all 5,479 contexts in H, C, D up to depth 2.
* J03, J04: search for a counterexample with quantifiers. 260 sampled contexts, 6 equivalent pairs with signs of their own, sampled structures of 2 and 3 things. None.
* J05-J07: my own builder and checker (single insertions only) derive the result for 2,233 contexts with a two-place H, for 200 of them with each of the 6 pairs, and with proper names.
* J08: my checker refuses the three forbidden inferences and exchanged lines.
* J09, J10: the first reader's builder, run on my 2,233 contexts, passes *my* checker; his 13 identical formulas are tautologies.
* J02, J11, J12: the conditions are needed.

These are finite tests; the general theorem rests on the induction, which I read and find complete.
