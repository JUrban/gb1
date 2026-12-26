# Referee report: the two definitions of infinity (R277–R279)

**Verdict: stands.** Certainty 91.

## Statement
The page gives D1 (120 r10–r12; 124 r10), D2 (124 r12–r13) and the demand W "weakened so as to be expressed without identity" (120 r14–r15; 124 r14–r17). `answer.md` states these three formulas correctly. I looked at both page photographs: W and the brackets are as it says. Its chain D2 → D2W → D1 → not finite, the converse under countable choice, and the failure of each converse without choice go beyond the page. They include what the page needs for R279: D2 gives W, and D2W has no finite model.

One dependence the answer does not mention: 124 r10 writes "Ord", and D1 there is irreflexive and transitive only because 124 r01 defines Ord so. A dropped "&" stands under r01, and connexity (r05) is placed in the cut. If Ord meant linear order, D2W → D1 would not survive without choice. Page 120 writes D1 out without connexity, so the reading taken is well supported.

## Steps
All steps are in `steps.tsv`. The doubtful places:
* §2.5 silently uses that K(x,v) is unchanged when x or v is replaced by an ≡ thing. This follows from §2.2 and §2.3 (the program proves the second-argument half as K5).
* §3 needs a non-empty domain: the empty relation on the empty domain satisfies D1. This is the calculus's standing assumption.
* §5, first model: "F has a last thing" needs F non-empty. It is, since things outside F exist and have their successors in F.
* §5, third model: "f maps F into F, each other pair onto itself" follows from invariance under the exchanges; only the reasons are compressed.
* §5, second model: disjointness of the L_n uses their closure under ≡, which §2.2 gives.
* §2 remark on the footnote: two parts of the footnote are unread (124 r19, r21), so "the case the footnote leaves out" is not established. No step rests on it.
* Jech–Sochor is cited, not proved; it applies to these statements.

I found no step that fails and no missing case that matters.

## The first reader's programs
All 16 checks pass. I read the code. The derivation checks prove each step from named premises with an uninterpreted-equality Herbrand prover; the instances of comprehension are written by hand and are the right ones. The induction over finite sets is checked as base, step and conclusion, the induction itself being by hand. K05 and K06 are exhaustive up to 4 things. K07–K11 use a Cooper decision procedure, and K15 confirms the four negative clauses by plain arithmetic. K12–K14 are small finite pieces of the models (K14: three pairs, and surjectivity is automatic there), and the answer calls them "finite parts". K16 is a window below 40, as labelled. None claims more than it tests.

## My own checks (`checks/run_all.py`, 9 of 9 pass, no code of the first reader)
* The order of §2 on all 25226 relations with W on 1–5 things, and on 20000 random ones with up to 21: irreflexive, transitive, contains Y on N, other things below E.
* No model on 1–5 things of D1, D2 or D2W; D2 → W on all relations with one-one converse there.
* First model: up to 3 fixed atoms, no invariant relation is irreflexive, transitive and total.
* Third model: one fixed and three moved pairs, every invariant total one-one relation is onto.
* The pairs rule and the even/odd order on a window of 30.

These are finite tests. The general parts of §4 and §5 I checked by hand.
