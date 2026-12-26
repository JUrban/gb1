# Referee's report: replacement of parts (R150, R168)

**Verdict: stands, with a gap.** The gap is in step 7 (carried into step 8). The theorem's own hypothesis closes it.

## The statement

Page 71, r05-r08: if 𝔄 occurs in 𝔖 at one or more places as a part in the sense of the propositional calculus, and 𝔗 comes from 𝔖 by putting 𝔅 for 𝔄 everywhere, then 𝔖 is transformable into 𝔗. r09-r11 give &, ∨, ¬; r13-r14 give (x). "Transformable" means that 𝔄 ~ 𝔅 is provable (r02).

The theorem is this statement, in the calculus of p. 63, for contexts of any depth and with (Ex) as well. It adds two conditions which answer.md itself names as absent from the page: 𝔄 ~ 𝔅 derivable, and K[𝔄], K[𝔅] formulas by p. 63 r17-r21. Both are needed (K13; my J04). In the photograph of page 71 I see no condition in r05-r09, apart from the struck passage, which I cannot read either. So the statement is the page's, with its unwritten conditions supplied.

## The steps

**0-6: in order.** I tested every link of 2-6 from only the lines it cites (J02).

* Step 1 puts in several letters at once, while p. 63 r13 speaks of single variables. Single insertions through new letters give the same (J08).
* Step 6 passes through (K₁→K₂)&(K₂→K₁), which has more signs than K. Harmless: cases 5 and 3 are applied to F₁~G₁, F₂~G₂, not as an induction hypothesis.

**7: true, but it does not follow from the reason given.** The schema (p. 63 r08-r09) leads from (x)F₁(x)→G₁(a) to (x)F₁(x)→(x)G₁(x) only if x is not in G₁(a). The answer says: "x is not in G₁(a), because a was put for x throughout K₁(x)". That removes x from the *context* K₁(a). It says nothing about the 𝔅 put in for H, which may contain x as a bound letter.

Counterexample to the reason (J05, J06): K₁(x) = H(x), 𝔄(a) = ¬(z)¬R(z,a), 𝔅(a) = (Ex)R(x,a).

* a is put for x throughout, F₁(a) and G₁(a) are formulas, and F₁(a) ~ G₁(a) is derivable.
* Yet x stands in G₁(a) = (Ex)R(x,a).
* The step would yield (x)F₁(x)→(x)(Ex)R(x,x), false in a domain of two things, although (x)F₁(x)→G₁(a) is valid.

*Closing it.* Replace the clause by: "a is not in the front member, since it is new; x is not in G₁(a), since (x)G₁(x) = K[𝔅] is a formula (p. 63 r21); for the converse, x is not in F₁(a), since (x)F₁(x) = K[𝔄] is one." Both are hypotheses of the theorem, and they pass down to K₁(a) by the same r21. The answer discusses the condition later ("The conditions", 2), but does not use it at the place where the proof depends on it. With this sentence the step is complete (J07).

**8:** "the same" takes over the same reason; the same sentence closes it.

**Remaining paragraphs.** The propositional remark is right, for any depth (J01). Conditions 1-3 and their page references are right.

## The first reader's programs

`run_all.py` prints 16 PASS (K01-K16). The programs test what the answer says of them: K04 does cover all contexts in H, C up to depth 2, and the samples are called random. One conjunct of K03 cannot fail (f[x] = f[y] when x = y). I count no check that tests less than claimed.

They do not show the gap. The checker enforces the condition on x and refuses the clashing case (J10), but no K-check runs the builder on that case.

## My own checks

`checks/run_all.py`: 10 of 10 pass. Only J10 uses the first reader's code.

* J01: propositional contexts of every depth, by closure.
* J03: 5,080 contexts up to depth 3, with a 𝔅 that contains a bound x. Where the results are formulas, 𝔖 and 𝔗 agree in all structures of two things. (A test, not a derivation.)
* J04: of 2,232 contexts where 𝔗 is not a formula, 1,126 give different values.
* J07: with the hypothesis, x is absent at all 6,088 places examined.
* J09: behind a quantifier the theorem is a rule, not an implication.

I found no counterexample to the theorem.
