# Referee's report on R037 and R046

**Verdict: stands, with a gap.** The gap is one under-cited inference in the supplement to R037. It is closed below. R046, the only result for which a proof is claimed, has no gap that I found.

## The statement

- **R037.** Page 14 r01-r02 and r18-r22 lay down 6) and 7); r27 counts 1)-7) as an axiom system. "Nothing to prove" is right.
- **R046.** Page 16 r28-r31 and page 17 r01-r02 give three forms and speak of "certain properties". The page names some of them: increasing and not unbounded (r29), no period 0 (page 17 r02). The answer states full lists and proves that they are the right ones. This is the page's statement made precise; the properties of form 1) are those of page 12.
- The page calls the fraction *one* function with values 0..9 or 0, 1. The answer proves the correspondence for a_0 together with the digit function, and says openly that digits alone reach only (0,1]. Page 16 r08-r10 and r20 also set a_0 apart.

## The gap: R037, 6), last sentence

From "S is properly contained in (a+1)" the answer concludes that S + X = (a+1) is solvable, "then axiom 3". Axiom 3 (page 13) says only that, for different M and N, one of M+X=N and N+X=M is solvable. It does not say which one belongs to proper inclusion.

*Counter-situation (J10).* Keep the normal sets, their product and their inclusion, but add bounds by s*t/(s+t). Axioms 1)-5) hold. Yet for S properly inside (k), S+X=(k) has no solution, and (k)+X=S has one. So inclusion and axiom 3 do not give the claim.

*What is missing:* a sum contains its summand properly. The table has this in R033; the answer does not name it.

*Closing.* Suppose (a+1)+X = S. The fraction a/b lies in (a+1). Take r in (a+1) with r > a/b, and x in X. Then r+x is in S and is greater than a/b, so a/b is in S, against its choice. As S and (a+1) differ, axiom 3 leaves S+X=(a+1). (J11)

## Steps looked at hardest

- **Uniqueness in 2).** "Conditions 2, 3" determine M only because M is closed downwards. M is a normal set by the opening sentence, so this is a standing hypothesis and no gap.
- **No period 0.** For large n the fraction (j_n+1)/g^n would lie in S, against maximality.
- **Every row occurs.** The bracket gives reasons for only two of the four conditions. The other two (closed downwards, no greatest member) follow from the form of the set, as in 2); that argument does not use the increase of the sequence, so it carries over to the d_n, which need not increase strictly.
- **Page's digits.** g M_n = a_n + M_(n+1) follows from the definition; 0 < M_(n+1) <= 1 from the two facts d_n < M and d_n + g^-n not in S, proved in the bullets before.

## The first reader's programs

All nine pass (K01-K09). The answer says that they test finite instances only, and that is so. One tests less than its line says: **K09** prints that digit rows alone reach at most 1, but it computes only two rows of value 1 and asserts that 11 > 1, which cannot fail. Its part on the code is a real test. K06-K08 use rational values only, as their lines say.

## My own programs

Eleven checks, all pass (`checks/run_all.py`), none using the first reader's code:

- the statement: digits found by membership alone, for rational and root bounds, bases 2, 3, 10 (J01); all 512 functions on a 3x3 grid (J02); sequences built another way (J03); the full cycle of rests for 4920 cases (J05); rows without a period (J06); roots to 15 places (J07);
- the remarks: a sequence that stops growing (J04), the code (J08), a_0 = 0 and (0,1] (J09);
- the gap and its closing (J10, J11).

No counterexample to the statement was found. The samples are finite; the judgement rests on the reading.

The `lines.tsv` the item asks for is not in the `proof/` folder I was given.
