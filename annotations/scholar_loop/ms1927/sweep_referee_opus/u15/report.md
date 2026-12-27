# Referee's report, item 15 (R147, R148)

**Verdict: stands.** Both lines of the results table are proved. I found no step that fails to follow. One program check tests less than its text says (K10).

## The statements

**R147** (066 r23 - 067 r02). The page says that carrying the laws of calculation over from finite to infinite sums is not self-evident and needs a special justification, for instance by the limit method. The proof shows that two finite laws (removing brackets, reordering) are false for series, and that two others hold by a limit argument. This gives the page's assertion: being a law of finite sums is not enough. The remark under "Meaning" that the true laws get their proof from the limit method is illustrated by two laws, not proved in general; the page too gives the method only as an example.

**R148** (067 r13). The line of the results table is proved exactly, together with its negative counterpart. The page has less and more: it reports in a few words a thesis on judgements in general, without a formula. What is proved is the modern form of the four categorical judgements, without existential import. The universal ones become *negated* existential statements, so the reduction holds only if the denial of an existential judgement counts as one too; the answer does not mention this. It does say that the formula is the readers'. For these reasons I answer "in part" to the question whether the statement is the page's. This is no fault in the proof of the table's line.

The shorthand itself was not re-read.

## The steps

All are in `steps.tsv`. Those I doubted at first:

* *S_2m < 1 and the limit L.* The regrouping 1 - (1/2 - 1/3) - ... - 1/(2m) is right. Monotone convergence is used here and named only at the end; it is standard.
* *Every index once.* The three cases (odd, 2 mod 4, 0 mod 4) exclude one another and each fixes k, so existence and uniqueness are both given. K04 alone would be a sample.
* *Passing from T_3m to all partial sums.* The other two partial sums in a block are named and differ by terms tending to 0.
* *Right to left in R148.* This is where classical logic enters (double negation), named. The second equivalence does not need it, as claimed.
* *Condition.* "Fails exactly when nothing is S" cites K10, which does not establish it. It follows at once from the Claim: if nothing is S, the left side with import is false and the right side true; if something is S, the import clause is true and the Claim applies. No gap.

## The first reader's programs

All 10 pass. K03 is a proof (five points, degree at most 2, after clearing denominators). K01, K02, K04 and K05 are finite instances and are called so. K06 and K07 are real derivations with assumptions and eigenvariables tracked. The refusals in K08 are due to the eigenvariable conditions, as I found by reading them through.

**K10 tests less than it says.** It asserts that every failure has no S, and that the empty domain is among the failures. It does not assert that every domain without S is a failure: it would pass if the empty domain were the only one (J10). My J03 tests both directions and passes.

## My own programs (`checks/run_all.py`, 10 checks, all pass)

* J01-J03: truth of the formulas depends only on which of the four types of thing occur, so 16 cases decide them for every domain, infinite and empty included. Both equivalences hold, and the condition on import is exact.
* J04: the block identity as an identity of polynomials.
* J05: an explicit inverse of the rearrangement, up to 20000.
* J06, J07: 2 T_3m = S_2m by another formula for S_2m; enclosures of L and L/2 are disjoint.
* J08: the finite laws, and the subsequence claim, on random fractions.
* J09: 12000 spoiled versions of his derivations given to his checker; 1683 were still accepted, and none of these is unsound.
* J10: the finding on K10.
