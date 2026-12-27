# Referee's report on item 14: R139 (page 062, struck rows r16–r20)

**Verdict: stands.**

## The statement

I compared the three inferences set out in `answer.md` with rows r16–r20 of the page text, and looked at the overview and at row strips of r18 and r20. They agree:

1. from the existence of a thing with E to the invalidity of the impossibility of E, which the page itself glosses as the possibility of E;
2. from the impossibility of E to the non-existence of a thing with E;
3. from general validity to the non-existence of a thing with the property not-E.

The page has no formula and names no calculus. Two choices are therefore the reader's:

* *Impossibility* is written both as ¬∃x E(x) and as ∀x ¬E(x), and items 1 and 2 are proved under each. The two are equivalent in minimal logic (J14), so nothing hangs on the choice.
* Minimal natural deduction stands for the permitted inferences. The answer says so. It is the weakest of the usual calculi, so the results hold in the stronger ones too.

If "possibility" were a separate modal notion, item 1 would say more; but the page introduces it with "d.h.", as another word for the invalidity of the impossibility. So the statement is the page's.

The answer rightly notes that the table's checker formula leaves out item 2, and that the ledger's formula for it (L07) is an identity.

## The steps

* **1a.** Absurdity follows from h and n together and from neither alone (J11). Both are named.
* **1b, 2b.** The inner step needs n at a and E(a); both are at hand, and neither suffices alone (J12). The thing a is new: the open assumptions are closed formulas, and the conclusion ⊥ does not contain a. So the existential elimination is correct. No non-empty domain is presupposed, since a comes from h.
* **2a.** An identity, and the answer says so. The content of item 2 lies in 2b.
* **3.** ¬E(a) from h and E(a) from u at a give absurdity; neither alone does (J13). The remark on a applies here too.
* **No further principle.** I find no use of excluded middle, double negation, decidability of E or a rule for absurdity. The first reader's checker contains no such rule.

Only 1a mentions the discharge of assumptions; leaving it unsaid elsewhere is ordinary usage, no gap.

## The first reader's programs

All nine checks pass.

* K01–K05 are real derivation checks. The proof term is evaluated rule by rule and the resulting formula is compared with the goal, so they can fail. The rules for → and ∀ and the elimination of ∃ are correctly stated. The new variable is required to be absent from all open assumptions, from the existential formula and from the conclusion.
* K06–K08 are three single controls, each refused for the reason named.
* K09 tests the transcription, not the photograph, and the answer says "in the page text". The photograph shows the block crossed out.

None tests less than is claimed.

## My own program

`checks/run_all.py`, 16 checks, all pass; it uses none of the first reader's code.

* J01–J05: the five formulas have no countermodel among 20076 Kripke models for minimal logic. These are all models on four rooted frames (at most three worlds) with at most three things; domains may grow and may be empty, and absurdity is an arbitrary atom.
* J06–J10: a backward search in a cut-free sequent calculus finds its own proof of each.
* J11–J13: the inner steps follow from the premises cited, and fail when either premise is dropped.
* J14: the two writings of impossibility are derivable from each other.
* J15, J16: controls. The converses of 1a, 1b and 3, the step from not-all to a counterexample, and the step from all to existence have countermodels, and the search does not find them.

## Remaining remarks

The proposed status, *stated, proof supplied by a reader*, is right: the page lists the inferences without proof, and strikes the list. What remains uncertain is only whether minimal logic is what the page means by a permitted inference.
