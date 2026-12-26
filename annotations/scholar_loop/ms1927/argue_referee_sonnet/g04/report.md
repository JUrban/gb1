# Referee report, g04 (R064, R136)

**Verdict: stands** (certainty 74). The reader's word "stated without proof" is right, and so are the proposed statuses.

## The statement

Page 28 with the insertion (as read; photographs of the inserted rows are not in the folder) says only that no general procedure is at our disposal (A1). The reader says so, and separately proves A2: under assumptions (i)-(iv) some bound has no admissible law. That is stronger than the page and depends on the reader's notion of "admissible". So what is proved is the page's claim only "in part". It implies A1, and the answer labels it as supplied. The demand B is rightly left unproved. B′ is given on page 61 with "denn damit", and the supplied argument for it holds.

## Steps

All nineteen claims hold, with these remarks.

- **S15, in part.** 061 r15-r16 is a conditional ("as long as one cannot do this and does not even set this goal ..."). It presupposes that the thing is not yet done, but does not assert "so far one cannot show S12". The clause is aimed at those who proclaim a standpoint. Section 5 of the answer repeats the overstatement. Nothing depends on it.
- **S16.** "Quantifier-free" should read "numerical": built only from computably defined signs. A quantifier-free formula with a transfinitely introduced term cannot be decided "by computation". The answer's "by computation" shows this is what is meant.
- **S8, assumption (iii), is not needed.** By Cantor some b with infinitely many 1s has no law in the countable D. That b is the bound of periodic fractions below it (J02), so (i), (ii) and (iv) suffice. As worded, (iii) is also doubtful if "law" means law of a dyadic fraction with infinitely many 1s: the even part of 101010... is zero (J03). Read it for arbitrary 0/1 laws.
- **S5** is partly on the page: 027 r09-r10 calls a law a finite figure, but says nothing about enumeration.
- **Places** are counted from 0 in the construction, while dyadic places usually start at 1. This is a harmless re-indexing (J01 counts from 1).
- **S2.** I cannot confirm "darf" from the photograph. Either way the row says the condition is not to be a constituent of a law.
- **S18.** Page 109's example is the alternative "bounded or unbounded", not convergence. The recast is of a neighbouring statement, and the answer's "Page 109's own example" is loose. a must be a whole number.
- **The remark on arithmetical truth sets** (not a listed step) is correct: the Tarski clauses are arithmetical uniformly in the level.

Principles: the diagonal is needed for A2. I found no other silent principle of weight (S10 takes prime factorisation as known).

## The programs

`proof/checks/run_all.py`: K01-K08 all pass. Three test less than they claim or suggest.

- **K05** never follows a "false" answer. The sufficiency half of "needs d-1 questions" is built into the win condition. The statement itself is true (J06).
- **K06**'s comment promises an adversary that is not implemented. With one iterate instead of a·k it still succeeds in 82 of 150 samples (J10).
- **K07** asserts arithmetic identities that cannot fail. Its example r(i)=i/k is unbounded, so outside the hypothesis. The capped r(i)=min(i,ak-1)/k repairs it (J04).

Also, K03, cited for S1, tests chains of sets and says nothing about what the page says. K08 samples a few prime sets.

## My checks

`checks/run_all.py`, J01-J10, all pass: exact values for the diagonal set (J01); the simpler route without (iii) (J02, J03); the convergence lemma exhaustively on small cases (J05); adaptive questioning and the two-instance disjunction (J06, J07); Euler for all small prime sets up to k=3 (J08); the bound of a listed set (J09). I found no counterexample. S19 rests on Gödel and Herbrand and was checked only by hand. Pages 64-66 and 71-73 are not in the folder.

## Table of results

R064 "stated, proof supplied by a reader" is acceptable, provided the note says the proof is of the strong form, under assumptions on "admissible" that the page does not give. R136 "left open by the page" is right.
