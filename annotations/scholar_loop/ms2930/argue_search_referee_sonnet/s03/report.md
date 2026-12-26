# Referee report, s03 (page 38, claim R097; page 40, question R100)

**Verdict: stands.** Certainty 87.

## The statement
In part the page's. Page 38 (r11-r16) writes only that striking out gives no independent inabundant axiom system for this example. The reader proves that *no* independent inabundant axiom system exists. That is stronger, and answer.md says it is only suggested by r16. Page 40 asks a question and answers nothing. With the ink's "Abundanz" (sense A) the reader's "no" follows from S7-S9. Sense B (admitting abundant axioms) is an emendation. The one-sentence summary in verdict.tsv states sense B as what page 40 asks, without saying so.

## Steps
All 20 claims are true. I found no gap.
- S5: r14 reads a_{k+1} on the photograph. The claim also needs the chains a_{k+n}->a_k (n>=2) and the set {k+1}; both are available. The page strikes all dependent sentences at once. Its argument therefore does not cover striking one at a time; S7-S9 does.
- S7-S9, S12: checked by hand, with no missing case. S7 rests on the definition of p. 37 r13-r16.
- S13: needs S17 as well as the cited S15-S16.
- S17: the table row is incomplete. S15's construction (least y as premises) gives a0 a_{k-1}->a_k on page 38, not a0...a_{k-1}->a_k. The variant with all elements above m as premises, stated in answer.md, does give it, and the same proof works (J03, J04).
- S16: the extension of witness sets is correct, including equivalent elements.
- S18-S20: the counterexample is correct. From a_i neither c nor b is reached, so K1->b is never used.

Principles: enumeration (S15 only), finiteness of derivations and soundness are what is used. Induction on stages (S16) is not listed but is elementary. No choice or compactness is needed.

Other pages: no step is labelled "from the lecture". Four steps cite rows of other pages (S3: p. 37; S10, S16, S19: p. 39). In all four the rows say what is taken. S3 depends on reading p. 37's "evident" as "abundant"; I had no photograph of that page.

The answer does not depart from first.md, so there is no departure for rows to carry.

I did not judge the shorthand readings "Abundanz", "Verzicht" and "abundanter".

## The reader's programs
K01-K13 all pass. They are finite windows, as the reader says. K13 tests less than its line says: it checks only that the premise sets contain a0, and computes no closed system. K04 tests S12 on a finite chain, and its printed line says so.

## My checks (checks/run_all.py, J01-J09, all pass)
- S7.
- S8/S9 on 1500 random axiom systems.
- S15/S16 on random preorders of 5-10 elements in random list order, at every stage.
- S17 for both pages.
- S12.
- S18-S20 in windows N=2..5.

None of these proves the infinite statements. Those rest on the hand arguments, which I followed.

## Table of results
The reader's "posed as a question" is right for page 40. The proposed R097 status "stated, proof supplied by a reader" is not right: the page does not state the general claim, as answer.md itself says. The line's statement column (each a0->ak is superfluous) is what the page argues, so it should stay **proved on the page with a repair**, with a note that the wider claim is suggested by the page and proved by a reader. No change is proposed for R100.
