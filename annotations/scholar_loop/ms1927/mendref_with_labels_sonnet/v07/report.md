# Referee report

**Verdict: stands, with a gap** (certainty 85). The gap can be closed, and is closed below.

## The statement

The page (91-92) claims that a proof with quantifiers of a numerical formula can be turned into one of correct numerical formulas, first without induction (91 r11), then with it (92 r19-r25). The reader proves the first case only, and by another elimination (a constant for each closed existential formula), not by the page's lists over end pieces. So it is the page's statement **in part**. `answer.md` says this openly, and "with induction: fails as written" rests on the earlier finding, not on a new one. The reader's other claim (the natural repair, one list for each quantifier, does not end) is about the reader's own repair of the page's method.

## The gap: `3, Lemma 1, all cases covered`

Page 89 adds to this number theory the recursion schema (and 1 = 0', 2 = 0''), and says both must be handled when function signs are removed. The list of the calculus and of the quantifier-free axioms in `answer.md` names only a = a, a' not 0 and delta a' = a. So a proof using an introduced function has starting formulas that no case covers.

Closing it: recursion equations have no quantifiers and are right for all numeral values, so they belong to kind (N). Lemma 1 for equality axioms and Lemma 2 treat terms as opaque, so nothing changes there. In "End", after constants become 0, evaluate the function signs innermost first, in their order of introduction (page 89). The abbreviations are written out. The same remark applies to the four kinds in section 1.

## Other steps

- Lemma 2: choice of c, steps 1-5 and the measure follow from what they cite. In step 1, (Ex)B cannot occur in another line of rank at most n. In step 3, replacing c by a term is a map on atoms, so it keeps propositional consequence.
- Lemma 1: detachment, rule, equality axioms (induction on A) and putting in are right.
- E2: the four starting formulas need x+1 in Y and y+1 in Y for each y in Y. No finite nonempty Y does this.
- E6: identities (3) and (7), the forced identification and the circle check.
- "If it ends, all is right": needs the two sides of an equality axiom to share lists. The text covers this by calling it an axiom.
- `verdict.tsv` says it is undecided "for nested quantifiers" whether one obstacle can suffice for a circle. `answer.md` (E6, without nesting) shows that one obstacle does suffice. The sentence is unclear; no step depends on it.

## The programs

All K01-K21 pass. Most test what they say, on the stated examples or on samples. K06, K16 and K17 are exhaustive within their stated ranges. Two test less than their wording:

- K13 checks hand-chosen sets by arithmetic and never uses the tree E2.
- K18 tries two small proofs with two substitutions, but is worded as a general fact.

K19-K21 use 200 random sets (346 rounds), as said. K09 is marked as no longer cited. None of K10-K12 uses a recursive function.

## My own checks (`checks/run_all.py`, J01-J05, all pass)

- J01: E2, all nonempty X, Y inside {0..8}.
- J02: E6, all labellings of the five places.
- J03: Lemma 2 with my own code (nameless variables) on random nested contradictory sets.
- J04: one shape of the quantified equality axiom (small test).
- J05: lists for each value in E2.

I did not test the whole statement by generating proofs. It cannot be refuted by small cases here; I rely on reading Lemmas 1 and 2.
