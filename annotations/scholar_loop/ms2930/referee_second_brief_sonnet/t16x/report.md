# Referee report: replacement of parts (R150, R168)

**Verdict: stands, with a gap** (small, in step 7 and therefore step 8; it can be closed).

## The statement

p. 71 r02-r09: A is transformable into B if A~B is provable; if A occurs in S, "als Bestandteil im Sinne des Aussagenkalküls" (insertion), and T arises by putting B for A, S is transformable into T. r09-r11 give the cases &, v, not; r13-r14 the step to (x). The theorem of `answer.md` covers any depth, quantifiers included, at all or some places. It is more general than the sentence r05-r09 taken alone, and it is what that sentence with r13-r14, and item R150/R168, assert. It adds two hypotheses: A~B provable, and K[A], K[B] formulas. Both are needed (J08 for the second; S=A, T=B for the first), and the answer says it adds them. I count the statement as the page's.

## Steps

Cases 0-6 follow from what they cite. In 5 and 6 the earlier cases are used as constructions on F1~G1, F2~G2, not as induction on the larger formula; that is sound.

Step 7 (and 8):

1. "x is not in G1(a), because a was put for x throughout K1(x)". This reason does not give it: B may itself bind x. With K=(x)H(x) and B=(Ex)R(x,a), G1(c) contains x (J07). The missing premise is "K[B] is a formula", which the theorem has. Closed.
2. The axiom (x)A(x)->A(a) and the schema are used for whatever bound letter K has. p. 63 r07-r09 write x; nested contexts need y and more. The theorem says "by the rules of p. 63" and the step does not mention renaming. Close it by reading the letters of p. 63 as arbitrary bound letters, or by citing the renaming of p. 66 ("durch Umbenennung", r13-r14). The answer cites p. 66 only for condition 2. The checker accepts any bound letter in `ax` and `rule`, so the programs do not test this.

Step 8 is otherwise the true dual. I found no missing case.

## The programs

`proof/checks/run_all.py` ran: K01-K16 all PASS.

- K02 and K03 cannot fail. K02 compares t[i] with t[i]. K03 asks whether a pair of bits is among all four pairs, and whether equal indices give equal entries. The truth-functional claim they stand for is true by the meaning of a truth function.
- K04-K11 build derivations and check each line. This is a real test on the stated samples.
- K12 spoils lines by negation and tests one side condition of one rule.
- K14 establishes "holds" only up to two things; the equivalence is evidently valid.

## My own checks (`checks/run_all.py`, J01-J09, all PASS)

These are semantic tests in finite structures (soundness only, not derivability), with my own evaluator.

- 500 random contexts with a one-place H and 400 with a two-place H: no counterexample.
- 1390 contexts of depth at most 2 (one member of an outer binary sign atomic): none.
- The lemma of steps 7 and 8 on 150 pairs: no failure.
- A control with non-equivalent A, B finds counterexamples.
- J07 and J08 show the two points about the formula condition; J09 shows that K02 and K03 are automatic.

I did not see p. 62, and I did not try to read the struck passage in r09.
