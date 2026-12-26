# Referee's report on R249 (page 107, fractions and cuts)

**Verdict: stands, with a gap.** Every claim is true as far as I can tell. The reason given for C1 does not give C1; C3 omits a premise; C5 is derived for fewer families than it claims. I close all three below.

## The statement

The definitions are those of the page: r12, r13 (order), r15 (pairs of numbers ≠ 0), r16, r17 (q·m < p·n), r18 (q·m = p·n) (compared with the photograph). The page states no law, and r19 says only that a cut is a set of fractions with four properties. The laws, the sum and product of fractions and the four properties are therefore the reader's, as he says. So: the page's statement **in part**.

## The steps

**Step 1** is right. Uniqueness, needed for a+Sn = S(a+n), is in the cited proof (proofs.md, 2, step 5). Induction (page 104) is a further premise beside the nine equations. It is a rule of the program.

**C1: the reason does not suffice.** Cited are F5 (equivalent fractions lie below the same fractions) and property (3). Take the fractions below (1,1) together with (1,1) itself. This set has (1), (2), (3), and F5 holds, yet (2,2) ~ (1,1) is missing (J07). What fails there is (4), which the step does not name. See also J08.
*Closed:* let x be in C and y ~ x. By (4) there is z in C with x < z. By F5 y < z. By (3) y is in C. The program's derivation uses (4), so only the written argument is deficient.

**C2** follows: x < y with y in D would put x in D by (3), and x ~ y by C1. Both are at hand (J09).

**C3** cites F4, F8, F10. These give (3), (4), (1). Property (2) needs that the fraction is not below itself, which is F7; without it the claim can fail (J10). The program uses the fact.

**C5: the program proves less than the sentence.** The sentence speaks of any non-empty family of cuts. In the derivation the family is K_i, with i bound by the only quantifier the kernel has, the one over numbers. (J12.) So only families indexed by numbers are covered, while the least upper bound property concerns every set of cuts.
*Closed, for any set 𝔉 of cuts, not empty, all part of the cut D:* let U be the union.
(1) Some K in 𝔉 has a member; it is in U.
(2) A fraction not in D is in no K, so not in U.
(3) If y is in U, it is in some K; every x < y is in K, so in U.
(4) If x is in U, it is in some K; K has a member above x, and that is in U.
Each K is part of U, and a set that includes every K includes U. (J11.)

**F13–F16** are derived for a change in the first place only. The second follows from commutativity (J05). F1–F12, F17, C4 and C6 are right.

## The first reader's programs

All 31 checks pass. I read the kernel and found no unsound rule in the way it is used. Exactly nine axioms enter; the derivations are real ones, not samples.

* K27 (C5) tests less than answer.md claims, as shown.
* K06–K31 compare only ten statements with a second writing-out; for the others one must read the source, which I did.

## My own program

13 checks, all pass, under a second. They cover: the numbers up to x as a literal intersection; the recursion for the sum with uniqueness (not for the product); F1–F17 by calculation for small members; C1, C2, C3, C5 as entailments over all relations on three points; the example sets of C6. I found no counterexample to any statement, only to the reason given for C1 and, without F7, for C3. Only J12 looks at the first reader's code.

The table's `stated, proof supplied by a reader` may stay once these three places are mended.
