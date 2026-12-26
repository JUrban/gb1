# Referee: item 12, page 118, r15–r18 (R270)

**Verdict: stands.** Certainty 95.

## The statement

Page 118 says: instead of "𝔄(A,B,a) is deductively equal to 𝔅(A,B,C,a,b)" we now have the equivalence (X)(Y)(x)𝔄 ~ (X)(Y)(Z)(x)(y)𝔅. "Deductively equal" is mutual derivability with substitution allowed (pages 71, 72, 74). The answer proves "if and only if", for any free variables. "Instead of" needs both directions, so this is the page's statement. The calculus is the page's: pages 63–64 (identical formulas, the two formulas and schemata, substitution) with page 114. The page 114 rules are partly uncertain readings; the answer says so.

## The steps

* **Cases 1–3.** Follow. Any further axiom, such as one on Sq, falls under case 1.
* **Case 4 (substitution).** Follows. 𝔓 has no free variable, so the same substitution leaves it unchanged. A substituted formula may bind a variable that 𝔓 also binds; nothing is put into 𝔓, so there is no capture.
* **Cases 5, 6 (binding).** Follow. The proviso concerns 𝔓 & 𝔘, or 𝔓 → 𝔘, and holds because 𝔓 is closed.
* **Case 7 (page 114 backwards).** The text says only "the same importation or exchange, then the rule". I carried it out for both signs; it goes through, and no proviso arises.
* **Case 8 (renaming).** Follows. The precaution of renaming in 𝔓 beforehand is not needed: 𝔓 and 𝔊 stand side by side, never one inside the other.
* **Exhaustiveness.** The cases match the rules on pages 63–64 and 114. The rules of pages 65–67 are derived ones.
* **(⇒).** Follows. Dropping (x) uses (x)A(x) → A(a) with 𝔄 put for A. If 𝔄 itself has bound formula variables, this needs substitution of such formulas. The answer uses that silently; for first-stage 𝔄, 𝔅, as on the page, it does not arise.
* **(⇐).** Follows. It takes "derivable" on the second stage on both sides, and the answer says so.
* **The remark on the limit.** Correct as an appeal to known theorems, given that formulas with bound formula variables may be put for A in the induction formula. That condition should be stated. The remark is not part of the proof.
* **r17.1, b for e.** The photographs support b; the proof does not depend on it.

I found no step that does not follow.

## The programs

`run_all.py` does not start in this folder as it stands: it looks for `so.py` under `proof/units/`. With `units/c28/checks` put on the path, 17 of 17 pass.

* `kernel.py` accepts lines only by the rules, with the provisos tested. "Identical" is a truth table with quantified parts as atoms, which is right for basic formulas.
* K02–K10 are real derivations, re-checked, in both directions. K12 concerns one pair of the shape, as stated.
* K14 uses every rule, but only 52 of the 400 last lines depend on the premise. The check is still sound, since every line is lifted.
* **K17 tests less than claimed.** It shows only that the closures of A and A ∨ ¬A are not equivalent. That the pair is not deductively equal is asserted (trivially true), not computed.
* Case 8 is untested there, and the answer says so.

## My own checks (`checks/run_all.py`, 8 of 8 pass)

They share no code with the first reader's. Bound variables have names, so renaming is a real step.

* J01: the statement itself, for all 256 pairs of truth functions of A, B; derivability is computed from all substitutions.
* J02: cases 4–7 for every one-line step on 554 formulas and six closed 𝔓, 79,392 steps, no failure.
* J03: with an open 𝔓 exactly substitution and the two binding schemata break, and each then yields a false formula from a true one. So "closed" is needed just where the answer says.
* J04: the lemma's step by truth in 1 and 2 things.
* J05: cases 1–3.
* J06: case 8, 6534 renamings, 548 to a name bound in 𝔓.
* J07: binding and dropping back, for every order of the prefix.
* J08: derivation steps keep the closures' implication true in 1–3 things; three deductively equal pairs are equivalent only when closed.
