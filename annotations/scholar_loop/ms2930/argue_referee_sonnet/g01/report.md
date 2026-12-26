# Referee report: completeness of the predicate calculus (pp. 90, 92, 103, 120)

**Verdict: stands, with a gap (S16). Certainty 82.**

## Statement
It is the page's. p. 103 r05-r06 asks whether every valid formula is derivable in the predicate calculus; p. 90 r25 asks about completeness of the rules; p. 120 r04-r08 asks whether a first-stage formula provable on the second stage is provable on the first. The page proves neither. "posed as a question" is the right word; the proofs are a supplement.

## Steps
* **S1-S5** are on the named rows. For r05.12 on p. 120 I see a cancelled word; I could not confirm from the crop that it is a begun "Formel". The mathematics does not depend on it.
* **S6** is only in part as said. pp. 92-93 and 97 give validity criteria, with derivability implicit. p. 94 does derive, and p. 100 says outright that the one-place case is derivable.
* **S7-S13** (Q1) hold. In S9 the bound n <= (n-1)s+1 is right and the y-numbers are fresh. In S10 the variable conditions of the all-schema are met. In S11 the D_n are nested, so the selection works. S12 and S13 follow. The order used in S9 is on p. 98. Identity: p. 102 writes the congruence conditions only for A(x), B(x,y); the general form is routine.
* **S14-S15** (Q2) hold. S14 is standard soundness, asserted rather than written out; p. 113 is held back.
* **S16 does not follow as stated.** "A finitary answer to Q2 is impossible" cites Goedel's second theorem, unrestricted substitution and finitary first-stage underivability. These show only that no proof of Q2 *formalizable in the second stage with the axioms of p. 117* exists. The further premise, that every finitary argument can be so formalized, is named nowhere (steps.tsv, answer.md). Goedel's 1931 paper explicitly left this open (from memory). *Repair:* "Q2 has no proof formalizable in that system (if it is consistent); hence no finitary proof, provided finitary reasoning is formalizable there." answer.md's sentence "not provable within it" is already correct; the heading and S16 overstate it. This is a side remark; Q1 and Q2 do not depend on it.

A lesser point: verdict.tsv says a proof "lacks only" Koenig's lemma and fresh variables. The reader's own table of needs also lists soundness in infinite domains, the deduction theorem and excluded middle.

## The first reader's programs
All nine print PASS. Three test less than they are cited for.
* **K08:** the "safe over all sets" half cannot fail. Z is a subset of D, so it is in `allsets`, and "B holds of all sets" already gives B(Z). It is no test of S14 (my J05).
* **K07:** tests only equivalence of validity on two things for one prefix shape, not the deductive equality of S7 or the final (Ex..)(y..) form.
* **K09:** shows there are no models with 1-4 things. It is cited as "small cases" for S16 but tests nothing S16 claims.

K02 checks the variable conditions properly, though its being-schema comparison repeats its own construction. K03 is a real test of the theorem for one prefix. K04 is a sample, as stated.

## My own checks (checks/run_all.py, all PASS)
* J01: the numbering bound of S9 (r <= 4, 600 tuples).
* J02: prefix (Ex)(y) with two one-place letters, all 65,536 matrices: valid iff some D_n (n <= 6) is an identity.
* J03: prefix (Ex1)(Ex2)(y), 250 random matrices: where D_n is an identity (n <= 5) the formula holds on 1-3 things, and falsifiability is nested.
* J04: replacing = by a congruence letter preserves validity on 1-3 things (4 formulas).
* J05: the K08 point above.

Finite tests cannot reach S11 for non-monadic cases; I checked it by hand.

Note: TASK.md says "seven columns" for referee.tsv but lists eight; I wrote eight.
