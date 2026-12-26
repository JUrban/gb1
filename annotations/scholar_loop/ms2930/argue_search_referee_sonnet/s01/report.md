# Referee report: Löwenheim's theorem, pages 98-100

**Verdict: stands, with a gap (certainty 80).** The gap is one of principle, at S5, and it can be closed.

## Statement
The page's statement. Sense A matches p98 r09-r13 and p100 r07-r08: the same matrix, no identity, the same two hypotheses. Sense B matches the heading p98 r08 and p97 r04.

## Steps
The on-page steps S3-S10, S14, S16 and S17 are on the named rows. S12 is there only in part, since r21 has "identisch". I looked at the images of p99 r17 and r21 and of p98 r07 and r18. The last word of r21 looks like "identische" of p98 r07, not like a slip of the transcription. S12's reason as written does not give its claim; S13 with closure (S11) does.

**S5 and the principle.** The answer (s.4) and the verdict sentence say the correlation of p98 r17-r18 needs the axiom of "(dependent) choice". That correlation gives a pair to *every* triple of an arbitrary, possibly uncountable, domain. This is a choice function over all of D^3, which dependent choice does not give. Dependent choice suffices only for a rearranged proof that the steps do not contain (S5 and S15 use the fixed correlation).
Closing it: either name the axiom of choice, with S5 unchanged; or replace S5 by stage-wise selection. A state is then a finite partial correlation on the named things; each stage adds pairs for all triples of 1..k; dependent choice gives the sequence; S11, S15 and S18 go through unchanged.

The reader's converse (a countable closed part for every R gives dependent choice) is correct.

**Minor points.**
- S8-S10 follow the page's special case (u, v named 2 and 3). S15 covers the general case.
- The side proof "without choice" (s.4) is written for identity-free formulas. With identity its tables must treat "=" as a congruence, which it does not say.
- S19 needs prenex form. S1 covers it (the page's "every formula"); p75 r25 also has it.
- S15's "p086-087" shows recursion by "usw." at p86, but no stated induction at p87 r18-r28.

## Rows from other pages
Seven steps cite other pages (S1, S2, S3, S4, S15, S19, S20). In six the rows say what is taken: p96 r18 and r21, p97 r01-r04, p88 r13-r16, p92 r04, p68 r02, p96 r18, p94 r06-r09. S15 is only partly carried. These are readings I could not check against ink.

The departures from first.md are only two added sources: p68 r02 (non-empty domain) and p82 r06, p84 r05-r09, p90 r03 ("k-zählig identisch" as a standing phrase). The rows carry both.

## The reader's programs
All nine pass. They are finite or sampled support, as the answer says. Two test less than their lines say:
- K06 defines the matrix `lt_matrix` but never uses it. "Formula carried over" tests two conjuncts and irreflexivity, not transitivity, on three stages.
- K09 says the tables "never run out"; it tests n at most 3.

K07 tests S2, although S1 cites it.

## My checks (checks/run_all.py, J01-J07, all pass)
- J01: closure with identity in the matrix, over all 512 relations on 3 things.
- J02: the order of m-tuples.
- J03: a case where the first stage brings only one new thing; the numbering still grows.
- J04, J05: Skolem's step with a tuple of being-signs, and with no leading all-sign.
- J06: identity blocks passing to larger domains.
- J07: satisfiable does not give identical.

No counterexample was found.

## Verdict word and table
"Sound with a supplement" is the right word; the supplement should read "the axiom of choice" (or dependent choice with the stage-wise rearrangement). Column 5 of verdict.tsv proposes no status ("-"). The answer's remark that R228 keeps "proved on the page with a repair" seems right.
