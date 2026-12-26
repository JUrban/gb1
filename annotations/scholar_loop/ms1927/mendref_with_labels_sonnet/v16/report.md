# Referee report

**Verdict: stands** (certainty 90).

## The statement
The rows named (055 r28-r32, 108 r00-r01, seen on the photographs; text in whole.md) give a definition: which relations R(x,y) are admitted. It is not a theorem. The first reader says so and proves properties of it: the recursions define their operations (A), the added operations are needed (B), how far they reach (C). Hypotheses, connectives, quantifiers and S(R) agree with whole.md. So I enter "in part": only A bears on something the words themselves presuppose; B and C are nearby questions chosen by the reader. This is no error. The closing remark on words that do not construe was not checked further.

## Steps
All are in steps.tsv. The doubtful places:
* A, step from b to b': removing (b',z) also needs (b',z) to differ from (1,g(a)). That is axiom 2, listed above and used in the case b=1. Not a gap.
* B, c near a_i: "b_j from d" alone gives only |d-1|>T/2, not d>=1. Since b_i is a number and |b_i-1|>T, b_i>T+1, so d>1. Premise at hand; not a gap.
* B, alikeness ignores the sign of large differences. Harmless: Seq and = do not see it, and both cases of the step keep what is needed.
* Product: "needs an earlier function" is shown for the direct recursion of a.b, which is what is said.
* C1: rests on Presburger's elimination, a standard theorem, declared as cited. The cone argument after it is right.
* C2 uses < and +; they are present in the note, or come from C4, without circle.
* C3: moduli, remainders and both directions of the formula are right.

## The first reader's programs
All K01-K15 pass. Most are bounded samples, and answer.md mostly says so.
* K10 claims the formula holds for the value and not for the next number. It tries only the constructed u, v, where refusal of f+1 cannot fail once the value holds; one small brute-force case (value 8) is real.
* K05 says <, + and . differ on the tuples; only < is asserted. The other two differences are plain by construction.
* K08 compares one pair of points per random set and cannot fail by construction; it is labelled an illustration and not counted.
* K01 is a finite initial segment, K04 samples large classes; both as stated.

## My own programs (checks/run_all.py, J01-J06 pass)
J01: an answering number searched for, not taken from the proof (sampled tuples). J02: the statement of B on 120 random formulas of depth <= 2 (bound variables to 32): constant on far pairs. J03: a sample of functions built without own values contains neither a+b nor a.b. J04: successor-only recursions with own value never give a.b. J05: every (u,v) in range satisfying the recursion clauses gives f(a,b). J06: the identity of C4, and < from it. All are bounded tests; none found a counterexample.
