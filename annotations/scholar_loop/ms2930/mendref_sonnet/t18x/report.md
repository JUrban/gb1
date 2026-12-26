# Referee report on R249 (page 107)

**Verdict: stands, with a gap.** The laws listed are true and their derivation holds up. One premise is missing from the argument.

## Statement
It is the page's only in part. Page 107 defines order and equivalence of pairs of numbers != 0 and says a cut is a set of fractions "mit vier Eigenschaften". It states no law and lists no property. The four properties, the sum and product of fractions, and the choice of laws are the reader's; the answer says so for the list and for sum and product. r16-r18 on the overview image agree with the formulas used. From memory, not checkable here: Landau's Grundlagen states a cut with three conditions, the first being "contains some rational but not all". Split, that gives the reader's four; r21 seems to point to Landau's book.

## The gap (Step 2)
Step 1 says the definitions give nine equations, and Step 2 derives "everything else" from them. The checker also uses induction, which is not among the nine, is not derived, and is not listed under "What remains open". The nine do not imply it: J05 gives a model of them (the numbers plus a two-way chain) in which 0+n=n is false. So `verdict.tsv`, "From nine equations ... for all numbers", omits a premise.

It can be closed. `lecture_v3.md` reports, for page 104 r19-r23, that the set of numbers D is the intersection of all sets containing 0 and closed under successor. For a property A, separation gives the set of members of D with A. If A(0), and A(x) implies A(Sx), that set is closed, so it includes D. Sum and product inside A are expressed by the functions of the recursion theorem. The checker uses induction only for arithmetic, not for set letters. I have not seen page 104; the account records a doubt on its transcription (Q31).

## Smaller points
- F13-F16: "respect ~ and <" is derived only in the first argument (`cong`). The second follows because sum and product of pairs are commutative (J02 tests both).
- C2 cites only F7. It also needs (3) for C and D, and C1 for D. The program uses them.
- F17 shows that (0,0) breaks transitivity. It does not show that numerators must be != 0 for that; they are needed elsewhere (otherwise there is a least fraction, J03).
- Step 1.1-1.3 use 0 = empty set and the existence of a closed set containing x without saying so. Both are harmless.
- C1, C3, C4, C5, C6 are correct. C5 is derived by program only for indexed families; the hand argument covers any set of cuts, and it is right.

## The programs
All 37 checks pass (1477 derivation steps). I read the checker's rules (eigenvariable conditions, induction, normal forms after the laws, cancellation) and found no unsound rule.
- K01 is weaker than its label: the "recursions below 30" compare Python iteration of +1 and +i with Python + and *, so they can hardly fail; S a != 0, injectivity and a<b are not tested.
- K18-K21 cover one argument of "respect".
- K12-K22, K26 and K28-K31 only assert that a closed theorem exists under the name; `run_all.py` compares statements only for F1-F6, C1-C3 and C5. Reading the goals in `fractions_cuts.py`, I found they match the text.
- K32, K34 and K36 do check the hypothesis sets, as claimed.

## My own checks (`checks/run_all.py`, J01-J07, all pass)
These are finite samples, not proofs, written without the reader's code: the order laws (members 1..6); F9, F10, F13-F16 in both arguments (1..5); where "!= 0" matters; the lemma on Z(b) on sets (b<9); the model without induction (on a window); cuts below u and below root 2 for C2-C4 (sample 1..12); the four independence examples of C6 (1..8). No counterexample to any stated law.
