# Referee's report: page 055 r28–r32 with page 108 r00–r01

**Verdict: stands, with a gap.** The gap is in part A, is small, and closed below. B and C stand; for irrationals C1 rests on a standard theorem, named as cited.

## The statement
I read the rows on the photographs. The note is a definition: which R(x,y) are admitted, and what "elementary recursion" means. Both brackets are there, so joining the two pieces is right. The page asserts no theorem; the answer says so and asks whether the definition does its work. Its schema, operations and basic relations are the page's, and S(R) is used with the page's four conditions. B and C are the reader's additions, not claims of the page. In that sense it is the page's statement.

## The doubtful steps

**A, first paragraph (existence).** "Exactly one solution: induction on b, since f(a,b) fixes f(a,b')." The reason gives *at most* one. For existence, induction and a determined successor value are not enough. On a ring of two things (1'=2, 2'=1) induction holds, yet f(1)=1, f(b')=f(b)' has no solution in the numbers (J04). One also needs that 1 is no successor and that different numbers have different successors.
*Closed:* both hold of the numbers. By induction on n there is exactly one f on 1…n obeying the equations: n' is new, so its value can be set freely and only once. These pieces agree; their union is the solution.

**A, second paragraph (both sources needed).** The reason concerns terms in the *successor alone*. The conclusion is about what recursion can do from *preceding functions*, and other preceding functions are not considered.

- *Product half: false as worded.* The product does not need + as an earlier function. Take P(a,b)=a+b' (P(a,1)=a'', P(a,b')=P(a,b)') and the predecessor V (V(1)=1, V(b')=b). Then a·1=a, a·b'=V(P(a·b,a)), and + is not in the list (J05), though V(P(a,b)) expresses it. What is shown is only that the successor does not suffice as the sole earlier function.
- *Sum half: true, not proved.* *Closed:* call f tame if, for some C, each value of f lies within C of one of its arguments or of 1. Successor, constants and single variables are tame. Substitution keeps this (the constants add). So does f(a,1)=g(a), f(a,b')=h(a,b) without the own value (b is within 1 of b'). But a+b is not tame: take a=b large. So no chain of such definitions gives + (J06 illustrates).

The remark on the wording ("take the preceding functions together with the function's own preceding value") uses only the sum half and survives. Nothing in B or C uses this paragraph.

**B, lemma.** If a_j is further than T from a_i, then c is further than T/2 from a_j, and d from b_j; the base point gives d≥1; the far choice gives distances of at least T. Correct.

**B, consequences.** Correct; each condition is used for what it gives.

**C1.** The rational half is proved. In the irrational half no linear form with integer coefficients vanishes on the ray, so the cone exists. This follows from Presburger's theorem.

**C2, C3, C4.** Correct. In C3 the prime divides v because i−j divides n!, which divides v. C4 is the identity: left minus right = c(a+b−c) (J12).

## The first reader's programs
All 11 pass. Two test less than claimed.

- **K03** prints that a·b' "needs + as an earlier function"; it tests only the successor.
- **K10** prints "for no other [value]". One assertion compares a fixed remainder with a different number. The other infers 8 from "2, doubled, doubled"; it passes with random tables in place of the remainder (J13). It also uses the remainder operation, not the formula in + and ·. The claim itself is true (J10).

K04 (samples) and K08 (illustration) are announced as such.

## My own programs
`checks/run_all.py`: 13 checks, 13 pass, using none of the first reader's code. They test the lemma of B against types computed directly from the quantifiers (depth to 3), consequence 2 on such types (depth to 2), both points in A, and C1–C4. No counterexample to B or C appeared. These are finite tests; the general claims rest on the proofs.
