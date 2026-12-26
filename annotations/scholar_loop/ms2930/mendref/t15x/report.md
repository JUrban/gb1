# Referee's report: page 31, r13-r16 (R080), the sharp cycle theorem

**Verdict: stands.** I found no step that fails to follow from what it cites and no missing case.

## The statement

The theorem is exactly what the item asks for: the sharp form in R080, now for every finite number of elements. Rule (r05-r07), closed system (r08-r10) and finiteness (r12) are the page's.

It is **not the sentence of the page**, and `answer.md` says so. The page (rows clear on the photographs) says that different axiom systems exist if and only if there is a cycle a1->a2, ..., an->a1. Two things differ:

* "independent" is added. Without it the necessary half is false (K13).
* the condition is narrower. An isolated pair a<->b is a cycle but has one independent axiom system.

So the necessary half of the page is proved (for independent systems), and the sufficient half is refuted and replaced. Hence "in part" in `referee.tsv`; R080 rightly keeps `fails as written`.

## The steps

All are in `steps.tsv`. Those I tried hardest to break:

* **1(i), "T inside C is exactly H".** The cited facts suffice. T is part of R with H put inside C, so by (P) a path in T from c_i to c_{i+1} uses only sentences of H. Only c_i->c_{i+1} starts at c_i. Independence of T is not used, and need not be.
* **1(ii), dropping b->d for all d.** This needs a->d in R for each such d, not only for c. The preceding line gives it for any d, and a->d is not itself dropped.
* **2(gamma).** If z is not y, the rest of the path is not empty and gives z->y in R; so z does lie between.
* **2, induction.** The case w = y is excluded in the text. The mirrored case w = x, covered by "likewise", is truly symmetric: it would give x->z and z->x.
* **2, coverage.** A sentence with one end in a two-element class and the other outside does not occur, because (ii) fails. So the two kinds treated are all.
* **"If a->a is not counted, delete (beta)".** No reason is given. It holds: for different ends, a path can be shortened to one without repeated elements, whose stepwise composition never yields a->a.

**One remark outside the proof.** "n >= 3 demanded: hinreichend is true" takes the a_i to be different, as (i) does. Row 15 does not say this. If repetitions count, a, b, a, b is a cycle with n = 4 and the sufficient half fails for a<->b alone. The page's sentence fails either way.

## The first reader's programs

`proof/checks/run_all.py` ran: 16 of 16 pass. K04 and K07 really list all independent systems. K05, K06, K08 build T, T' and M and test them. K09 and K16 are samples and are called so. K15 is complete on 4 elements. None tests less than `answer.md` claims in its list of checks. The headline "complete listing up to 5 elements" holds at 5 only with a->a not counted, which the list says.

## My own program

`checks/run_all.py`, 13 of 13 pass, none of his code:

* J01-J03: the theorem by bare listing, using the rule itself, on up to 3 elements, with a->a counted and not counted; the path lemma; and the test used for larger sizes (one independent system exactly if the sentences common to all axiom systems generate R).
* J04: my enumeration up to isomorphism gives the known labelled numbers (154303 transitive relations on 5 elements, 209527 preorders on 6).
* J05, J06, J11: the theorem on all closed systems up to 5 elements with a->a counted, and up to 7 with a->a not counted. No counterexample.
* J07-J10: the lemmas on all types up to 5 (counted) or 6 (not counted): M is exactly the common part and generates R; the induction step; H cannot be thinned (at most six cycles tried per class); the construction of case (ii) in both directions.
* J12, J13: both halves of the page's sentence fail as stated in `answer.md`.

**Open:** as the first reader says, whether Bernays meant independent systems; the page does not decide it.
