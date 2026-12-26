# Referee's report: replacement of parts, contexts of any depth (R150, R168)

**Verdict: stands, with a gap.** The theorem is right. In case 7 the reason given for a proviso of the schema does not give it; case 8 inherits this. The theorem's own hypothesis closes the gap.

## The statement

Page 71 r05-r08: if 𝔄 occurs in 𝔖 "als Bestandteil im Sinne des Aussagenkalküls" and 𝔗 arises by putting 𝔅 for 𝔄 everywhere, then 𝔖 is transformable into 𝔗. Rows r13-r14 add the case (x). Transformable means 𝔄 ~ 𝔅 provable (r02).

The theorem is this statement, in the calculus of p. 63. It covers more contexts (quantifiers at any depth, replacement at some places only). It adds two conditions which p. 71 does not write: 𝔄 ~ 𝔅 derivable, and K[𝔄], K[𝔅] formulas. Both are needed and `answer.md` declares both. So it is the page's statement, properly completed.

## The doubtful step: case 7

The schema 𝔄→𝔅(a) / 𝔄→(x)𝔅(x) is applied to (x)F₁(x)→G₁(a). The proof must know that x is not in G₁(a). It says: "because a was put for x throughout K₁(x)".

That does not suffice. The substitution removes x from the context K₁, but G₁(a) also contains 𝔅, and 𝔅 may have x as a bound letter of its own. Take K₁(x) = H(x) and 𝔅(a) = (Ex)R(x,a). Then a new letter a is put for x throughout K₁, and still G₁(a) = (Ex)R(x,a) contains x (J07). If the schema were applied there, it would give (x)F₁(x)→(x)(Ex)R(x,x), which two things refute (J08). `answer.md` describes this trap under condition 2, but case 7 does not call on it.

**Closing it.** By hypothesis K[𝔅] = (x)G₁(x) is a formula. By p. 63 r21 it is one only if G₁(a) does not contain x. For the converse half, F₁(a) does not contain x because K[𝔄] is a formula. In case 8 the second schema needs the same: x not in F₁(a) for the first half, x not in G₁(a) for the converse. The hypothesis passes down the induction, since K₁(a)[𝔄] and K₁(a)[𝔅] are again formulas.

## The other steps

* Cases 0, 1, 2, 5, 6 follow from what they cite. In case 5 the auxiliary formula ¬K₁∨K₂ has more signs than K, but only the calculations of cases 2 and 4 are used, applied to F₁~G₁ and F₂~G₂.
* Case 3 names only F₁~G₁. Its third link, F₂&G₁ ~ G₂&G₁, needs F₂~G₂ (J10). That is the induction hypothesis for K₂, which the induction supplies. I count this as brevity, not as a gap. Case 4 likewise.
* In case 7 the letter a is not in (x)F₁(x), because it was chosen new for K, 𝔄 and 𝔅.
* The propositional supplement and conditions 1 to 3 are correct. The result does not rest on them; condition 2 counts only as a hypothesis of the theorem.

## The first reader's programs

All 16 checks pass. The checker tests each line against the rules, including "x not in the body", and does not call the builder. K04 is complete for its stated range, K06 and K08 are called random and are random, and K02 and K03 are complete. I found no check that tests less than claimed. But the programs do not show the gap: the checker tests the proviso directly and never tests the reason that case 7 gives for it. The control K12 has no violation of the proviso on x.

## My own program

`checks/run_all.py` uses none of the given code. It has 11 checks, and the last run printed 11 PASS.

* J01: the propositional statement as an implication, all 1,471 contexts up to depth 2.
* J02-J04: literal replacement in quantified contexts, tested in domains of 1 and 2 things on samples. Valid wherever K[𝔅] is a formula; often refuted where it is not.
* J05, J06: my own builder and checker derive K[𝔄] ~ K[𝔅] for all 11,470 contexts of my list up to depth 2 and for 390 random ones of depth 4 to 6.
* J07-J09: the counterexample to the reason in case 7, and the repair.
* J10, J11: case 3's second hypothesis; conditions 1 and 3.
