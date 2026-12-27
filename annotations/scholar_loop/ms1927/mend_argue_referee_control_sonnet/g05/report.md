# Referee report, item g05

**Verdict: stands, with a gap (S9). Certainty 70.**

## The statement

Claims (a), (b), (c) of answer.md section 1 match p63 r28 to p64 r01, p64 r09-r12, p65 r05-r15 and p70 r15-r16. What is proved is the page's only **in part**:

* (a) and (b) are proved under an added assumption F, with the page's denial of a general judgement read as the models' "at no later stage". The page says that this denial has no precise sense (p63 r27), so that reading is a second supplement, not named. Section 4 also says page 63 means "not established"; r26-r27 as read say "cannot be set up". K03 tests the weaker reading.
* (c) is not proved. The reader's own S9 column says it is false for the stipulated opposites, which are what r15 ("then") refers to. Section 2 passes over (c) in silence, and "sound with a supplement" cannot cover it: no supplement makes it true. 
## Steps

* S1-S4, S6, S7, S10, S11: on the rows named. S11 and page 61 were seen as running text only.
* S5, S8: on the page. As inferences they need F, which the reader admits for S5. I did not confirm the new reading "noch nicht"; nothing hangs on it.
* S12, S13: F is worded for every staged model, and S13 counts excluded middle for findings among the true forms. One thing, P absent at stage 1 and present at stage 2, refutes that (J03). Section 3 states the condition (P settled once present); the header F, S12 and S13 drop it. **Closed:** restrict F to models with settled findings. S14 and S15 use only such models.
* S14, S15, S16: correct. S15's compactness argument goes through, including induction at the first stage. S17 is correct for deterministic methods that use P only through findings.
* S18: "refused only if 'there is' demands a known or bounded example" is wrong. One may refuse to grant that the search ends; the models of S14 and S15 refuse the step and ask no bound (J01). The true statement is only that whoever grants Markov's principle accepts the step. Nothing else depends on S18.

## Prose outside the steps

* R145, "provable directly": uses that P is settled (from not-not-P to P), not said. With P unsettled it fails: stages 0,1,2,..., all numbers present, P(d) from stage d+1 on. Neither disjunct is ever forced. It also reasons from denials that the page calls imprecise.
* R144, "only dropping the two bars is transfinite": true for settled A only. The same infinite model refutes the earlier step to not-not-(Ea)not-A. Pages 78-79 as running text also use double negation on Ab.

## Principles

F and compactness are correctly named (compactness is the reader's choice of route). Silent: settledness of P in S12, S13, R144, R145; the reading of the denial.

## The first reader's programs

All ten print PASS. Five test less than claimed:

* K04, K10: the frames are finite, so every point lies below a classical end point and the double-negated items hold automatically, even with P unsettled (J04). "Neither alternative refutable" could not fail. K10 reads nothing of pages 78-79.
* K06: no "and"/"or" rules, although S13 claims them.
* K08: the asserted condition is true by construction (J08).
* K09: a search for the single k returns k; it cannot fail.

## My checks (checks/run_all.py, J01-J08, all PASS)

Own evaluator on all rooted orders of at most 3 stages and 2 things: countermodels for the step and both alternatives; converses and exclusions; failure of excluded middle for unsettled findings; persistence on random formulas; the quantifier rules; the two vacuity points. The infinite model above is a hand argument.

## Table of results

verdict.tsv column 5 is "-", so no status is formally proposed. Section 5's "No status changes" is nevertheless wrong for R145: its second half (no instance refutable) is not stated on the page, as the reader says, so it should not stand under "stated". Likewise the exclusion half of R143 is not on p64-p65: the page only declines to presuppose the contradictory relation. R144 "fails as written" is right.
