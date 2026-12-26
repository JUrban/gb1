# Referee report: page 31, r13-r16 (R080), sharp cycle theorem

**Verdict: stands.** No step fails.

## The statement

The page (r04-r16): sentences a->b over elements, the chain rule as the only inference, closed systems, finitely many elements. "There are different axiom systems if and only if there is a cycle a1->a2, ..., an->a1."

The proof keeps that calculus and those hypotheses but proves a different conclusion: it adds "independent" (not on the page's r13) and replaces "a cycle" by "a cycle of three or more elements, or a two-element cycle linked to a further element". So it is the page's statement only **in part**. This is what the item asked for, and answer.md says openly that the page's sentence fails as written. The failure is real: a->b, b->a alone has a cycle and one independent axiom system.

## The steps

Each was tested against what it cites (steps.tsv). The doubtful places:

* **Case (i), "the sentences of T inside C are exactly H".** It needs: paths in (R minus the class) plus H between elements of C use only H (from (P)); each c_i->c_{i+1} is derivable from T; only one sentence of H starts at c_i, since the m >= 3 elements are distinct. All are cited and available. The reversed cycle H' is a cycle of the same kind, so "likewise" is justified.
* **Case (ii).** b->d is recovered from b->a and a->d; neither is dropped. The thinned T must have a path from a to c, and its exit from {a,b} cannot start at b. The mirror case follows by reversal.
* **Part 2, induction.** "Between" sets strictly shrink: z is excluded from the smaller set, and w != y (and, dually, w != x) because y (x) is alone in its class.
* **Conclusion.** M generates R, lies in every axiom system, hence is the only independent one.
* **a->a not counted.** Deleting (beta) suffices; the remark that a->a, b->b follow from (alpha) then has nothing to do.

One small overstatement, not in the proof: "complete listing up to 5 elements". With a->a counted the reader's listing stops at 4 (the Checks section says so). My run covers 5.

## The reader's programs

run_all.py printed 16 of 16 pass. Reading it: the checks test what answer.md says. K04 and K07 really enumerate all independent systems (4 elements with a->a, 5 without). K09 and K16 are samples and are labelled so. K05 and K08 thin in one fixed order only; K15 and K16 cover the step where the order could matter. K14 is a diagnostic of an earlier objection, not evidence for the theorem. No check tests less than claimed.

## My own checks (checks/run_all.py, 9 of 9 pass)

* Chain rule = paths, n <= 4 (sampled for n = 4 with a->a).
* Theorem with every independent system listed, both conventions, n <= 4.
* "Unique iff the unavoidable sentences generate R", against that listing; then the theorem by this criterion on every closed system up to renaming: 5 elements with a->a, 5 and 6 without.
* Part 2: M is that unavoidable set and generates R; the induction's inclusions hold.
* Part 1 lemmas, every order of thinning, n <= 4: inside the class exactly H; in case (ii) a link at a and none at b.
* The page's sentence: necessary half true with n >= 2, sufficient half false.

No counterexample. The general case rests on the written argument, which I find complete.
