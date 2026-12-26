# Referee's report: the letters a and x are not special (R154; pages 66 and 62)

**Verdict: stands.** One step (2) names only half of its reason; the other half is the hypothesis of the theorem itself. One program (K03) tests slightly less than it says. Neither touches the result.

## The statement
It is the page's. Page 66 r15 (photograph seen: 𝔄→𝔅(b), then a single b among outlines) gives the condition on b; r17 gives y not in 𝔅(b); 62 r17 gives 𝔄→(y)𝔅(y); 62 r20 the being-sign; 62 r18–r19 the other letters. The rules are those of 63 r08–r10, r13, r21, and renaming from page 59. For the words of r15 I rely, as the first reader did, on the ledger. The encircled insertion at r24 does show 𝔅, star, (a).

## The steps
* **Lemma 1.** Sound. The formula concept directly gives G(a) for some letter; passing to a new e (new also against s and t) is the induction hypothesis for the shorter formula.
* **Lemma 2.** Sound in all four cases. The remark on enclosing quantifiers is right: only an enclosing quantifier over y (collision) or x (letter changed twice) could disturb.
* **Step 1.** Follows. "New" must include: different from b.
* **Step 2.** True, but its stated reason, "a stood nowhere before", does not give it alone. Take 𝔄 = P(b), 𝔅(b) = P(b): a stands nowhere, yet after b is replaced by a, 𝔄* contains a (J05). What is needed besides is that b stands only at the argument place (66 r15). This is the hypothesis of the theorem, stated in the item and in force throughout. So I count this as a reason to be written out, not as a gap. The sentence should read: "As a stood nowhere before **and b stood only at the argument place**, a now stands only there; 𝔄* does not contain a, **because 𝔄 does not contain b**."
* **Step 3.** Follows: y is not in 𝔅(b), steps 1–2 change free letters only, no quantifier encloses 𝔅*(a).
* **Step 4.** Follows from 2 and 3; renaming moves no free letter, so what 2 says of a still holds.
* **Step 5.** Follows: after the schema no a is left in the line, and c stands exactly where a stood.
* **Step 6.** Follows. After the first renaming, (z)𝔅′(z) is a formula without x, so Lemma 2 applies to it with x and y exchanged. That 𝔅′ goes back exactly to 𝔅 uses y not in 𝔅(b), already named in step 3.
* **Being-sign, other letters.** Really similar. For b with x, the condition "y not in 𝔅(b)" becomes "x not in 𝔅(b)", so step 3 is empty; for a with y, steps 1, 2 and 5 are empty.

## The first reader's programs
All twelve pass when run. K01, K02, K04–K11 test what the answer says of them.
* **K03** tests less than claimed. It says "every B(b)" within its bounds, but its generator allows only (Ex) as an inner quantifier, and of the binary connectives only "or"; the printed line and the answer mention neither. Its 6336 pairs are 6 × 1056 formulas; with inner (x) there are 1088 (J08). My J01 closes this.
* **K12** checks by samples that the reading "(y)F false" commutes with the schemata and with one substitution of free letters. Substitution for formula variables is not tested, but commutes likewise.

## My own program
`checks/run_all.py`, own code, 8 of 8 pass.
* J01: steps 1–6 with each assertion of the text tested, both schemata, all 𝔅(b) within K03's bounds with both quantifiers at every depth and with or, and, implication, not, against four 𝔄: 23808 runs, no failure.
* J02: Lemma 2, 3824 formulas, every order of legal renamings: always F[x→y]. J03: Lemma 1, 4350 cases.
* J04: the statement by truth values, 4000 pairs from a random sample, all structures with one and two things: no counterexample.
* J05–J07: step 2 with its cited reason only; the theorem without the hypothesis on b (false); y in 𝔅(b) beside the argument place (no formula).
