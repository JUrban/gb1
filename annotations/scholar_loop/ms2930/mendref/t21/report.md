# Report on item 13 (R277–R279): the two definitions of infinity

**Verdict: stands.** One side remark (after step 6 of section 2) is false in the generality in which it is put; no proof uses it.

## The statement

I looked at both pages. D1 is 120 r10–r12 and 124 r10; D2 is 124 r12–r13 (in words 120 r13); W is 120 r14–r15 and 124 r17, with "statt Umkeind" in 124 r16. The photograph of 120 r14 shows W, not transitivity. The three definitions are the page's. The pages only define; the arrows between them are the reader's answer to the item, and he says so. "Umkeind" (p. 123: unique in both directions) is used correctly: section 1 needs one direction only; the models given of D2 have both.

## The steps

**Section 1** follows.

**Section 2.** I derived every step by hand; all claims of steps 1–6 are true. Three places are shorter than their reasons:

* *Step 5*, "Either way K(x,x)". From K(u,w) and w≡x one needs K(u,x). Step 2 states invariance under ≡ for J only. It follows: by 3 some w' has J(w',w) with w'≡u or K(u,w'); by 2 J(w',x); so K(u,x). His program has this as K5.
* *Step 6*, "transitive (N is closed under K)". That reason alone is not enough: if N is everything, < is K, and K must be transitive (J06). Transitivity of K is step 3, so the premise is there.
* *The remark after step 6*: "For a one-one Y this is the passage of the footnote …, Dedekind's '<', with the case the footnote leaves out". **False if several things have no predecessor.** They are all ≡, so the construction joins their chains. Take y = x+2 on the numbers: 0 and 1 have no predecessor, J(1,3) gives J(0,3), so 0<3; but 3 is not in the chain of 0 (J05). It is right if exactly one thing has no predecessor, as in Dedekind's number theory. In general, choose one thing e without predecessor, take its chain under Y as N, and put everything else below; or say "for a one-one Y with just one thing without predecessor". The proof D2W → D1 is not touched. K11 and K16 cannot show this: their one-one structure has a single first thing.

**Section 3** follows.

**Section 4** follows.

**Section 5.**

* *First model.* The case that F is empty is not named ("F has a last thing"). It closes at once: a thing outside F exists and has a successor, which lies in F. Otherwise correct.
* *Second model.* The Lₙ are disjoint by step 2 with an induction: a common member of Lₘ and Lₙ, m<n, has J-predecessors in Lₘ₋₁ and Lₙ₋₁; these are ≡, and each L is closed under ≡; so one comes down to L₀, whose members have no predecessor.
* *Third model.* "f maps F into F" has as its reason the sentence at the head of the section: f(a), for a in F, is fixed by every exchange outside F. Correct.
* The passage to set theory without atoms is cited, not proved. The cited theorem covers these statements.

**Section 6** is correct; I recomputed the four counterexamples.

## The programs

All 16 checks pass here. K02 and K03 really derive each step from named earlier ones, with the predicates put for Z written out. K05 is complete for 1–4 things. K07–K09 use a decision procedure, not a window. K12–K14 cover small supports only and say so. I found none that tests less than claimed. `verdict.tsv` gives 14 checks where the run prints 16.

## My own program

`checks/run_all.py`, 10 checks, all pass: the arrows and every claim of section 2 on all relations of 1–4 things; the same claims on 400 random W-relations of 26 things with several first things, J different from Y, and cycles outside N; the counterexample to the remark; the missing premise in step 6; the three permutation models by my own enumeration, with empty F included; section 6. No counterexample to the result.

Uncertainty left: the independence results are checked by hand and on small supports, and the transfer theorem is taken as known.
