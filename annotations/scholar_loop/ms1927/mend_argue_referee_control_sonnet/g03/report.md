# Referee report: V outside the admitted relations, and reducibility (R101, R103)

**Verdict: stands, with a gap (S8, closable).**

## The statement

In part the page's. The page (050 r22 to 051 r04) asserts that V is not among the relations formed, for any boundary, and gives one reason: V quantifies over them. The reader's theorem is about extent: for a class built from finitely many basic relations containing Seq, =, + and times, a specially built P makes V equivalent to no admitted relation, and reducibility fails. answer.md says so.

## Steps

- S1, S4, S6, S19 are on the rows named. S2, S3, S5, S7 too. The photographs do not let me settle the two new readings (gar, zu erwarten); nothing here hangs on them.
- **S8, false as worded.** steps.tsv says that for every P and K the extent claim is false. That contradicts S17. answer.md means "not true for every P and K", which one instance (P true of one real) does show. But section 3 also says that in the countable Loewenheim-Skolem class V is "always" in K. Counterexample: take a real c whose cut is not in K (K is countable) and P(R): "R is a cut below c". The rational cuts are in K, so V is the cut of c, outside K. Repair: P must be given by a formula over K, with parameters from K. Comprehension in K then puts V in K. Nothing in S9-S17 uses S8.
- S9: standard arithmetisation, quoted and not written out, as the reader says.
- S10-S17: I find them correct. S12 needs uniqueness and membership of Sat_n (S10, S11). S15: the interval argument is right for infinite sets too. S16 and S17 follow.
- S18: true. It also needs a pairing, so that binary relation quantifiers reduce to the unary enumeration D.
- S19: its column "uses" says that no finite list satisfies the axiom. That is false for '=' alone (the reader's own K09). answer.md's "as above" (with + and times) is right. The second half of the page's dilemma is nearly immediate if "the manifold" means what the expressions A define. It does not mean all relations.

Principles: numbering, induction and the diagonal are needed; Loewenheim-Skolem serves only S8. Uniqueness and diagonal need no excluded middle.

## Reader's programs

All 10 pass. Two test less than claimed:

- K07: the union over a finite chain is trivially the last cut, and the midpoint assertion cannot fail. The infinite union is what matters.
- K09: it tests a two-member symmetric class on 2 to 4 things with '=' alone, where invariance forces the result. It does not test the countable class for which answer.md cites it.

K01 is a string match on the transcription. K04 is a small model mod 3. Neither shows the arithmetisation.

## My checks (checks/run_all.py, 6 pass)

- J01: S15 on 210 eventually periodic, mostly infinite, sets.
- J02: an infinite chain whose supremum is not attained.
- J03: S10 on 774 formulas of rank at most 3, including v and ->, from three starting tables.
- J04: '=' alone satisfies the axiom.
- J05: a finite analogue of the S8 counterexample (illustration only).
- J06: the pairing for S18.

Inductions checked by hand only.

## Verdict word and table statuses

"Sound with a supplement" is acceptable.

- **R101: the proposed status is not right.** The part that holds for every boundary is the form claim, and the page argues that itself. The extent claim is false for some P, and the reader proves it only for a special P and a finitely based class. I propose "proved on the page with a repair", the repair being to read it as a claim about the form of the definition.
- R103: "stated, proof supplied by a reader" is acceptable. The first horn is proved for the lecture's kind of basic relations (with S9 taken as standard). The second is close to a restatement of the axiom. The note should not suggest that all relations are forced in.
