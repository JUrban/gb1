# Referee report

**Verdict: stands** (certainty 87). No step fails to follow; one of the first reader's checks tests less than it says.

## The statement
The rows named (055 r28-r32, 108 r00-r01) are a definition of the admitted relations, not a theorem. `answer.md` takes the definition as the page gives it (Seq, =, the listed logical operations, operations added by recursion) and asks whether it does its work (A to C). Those questions are the reader's own, and the answer says so. S(R) is used as page 50 of `whole.md` has it; its second condition is incompletely transcribed there, and the proof uses only "some R(x,y) fails". The photograph of page 055 and the bracket on page 108 agree with the joining of the two places. I did not check the shorthand word by word.

One interpretive premise: the "need of the own value" assumes that the starting functions are the successor and what is written with the variables and 1. The answer states this.

## Steps (all in `steps.tsv`)
- **A, existence and uniqueness:** follows from axioms 1) to 4), which I compared with page 5 in `whole.md`.
- **Tame functions, terms x+c:** the closure cases are complete. Parameters are permuted by substitution.
- **Lemma:** correct. In the sub-case of the answering move where |a_i-a_j|>T, "this gives d>=1" also needs b_i>=1; it holds, since b_i is a number. "Both exceed T in absolute value" ignores sign, which is harmless with only Seq and =.
- **Consequence 2:** follows from the four conditions and the lemma, including r=1.
- **C1, irrationals:** rests on Presburger's elimination, cited and declared. The cone argument after it is right. "Ray of slope r" means the ray x/y=r.
- **C2:** order needs +, which C4 supplies from the product.
- **C3:** "remainder is c" over numbers from 1 must include the case u=c (no quotient); the naive formula (Eq) u=q.m+c misses it (J05). The claim that it is a formula in + and . is still true.

## The first reader's programs
All 15 print PASS.
- **K10 tests less than claimed.** "The formula holds for the value and not for the next number" is tried only at the one pair (u,v) built for the true values, where c+1 cannot hold once c does. The exhaustive 2^n line filters by clauses that already force the value 8. Neither assertion can fail. The mathematics of C3 is nevertheless correct.
- K05 asserts the difference only for <; for + and . it is plain arithmetic (not counted).
- K04 uses samples of large classes, K06 a finite set of cuts, K08 two points and is labelled an illustration; the text does not claim more.

## My own checks (`checks/run_all.py`, 8 of 8 pass)
Bounded samples, not proofs: random formulas of rank at most 2 cannot separate far pairs (J01); the lemma at ranks 1 and 2 (J02); sampled chains without own value never give a+b (J03); the product step (J04); the remainder and recursion formula (J05); C4 and C2 identities (J06); the mediant (J07); unique solution of random recursions (J08). No counterexample.
