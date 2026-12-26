# Referee report

**Verdict: stands** (certainty 85).

## Statement
ITEM.md asks to write the procedure with a list for each quantifier and to find a proof on which it does not end, so that the status of R214 is exact. `answer.md` does this and adds a positive result: without the induction schema a numerical end formula has a figure of right numerical formulas. That is the page's statement only **in part**: induction (92 r19-r25) is not treated, and the elimination (constants, highest rank first) is not the page's procedure. The answer says both.

## Steps (all in `steps.tsv`)
I found no step that is false or that does not follow.

* §1 is right. It silently assumes a tree without putting-in steps and without induction; §3 Lemma 1 supplies the former.
* E2: truth of the first and third starting formulas alone forces y+1 into Y for every y in Y. No closure condition is needed.
* E3, E6: the splitting arguments hold. Unnamed places can always take the value of their own class. Truth tables over all splittings agree.
* "Does not end" for E6 depends on demanding closed lists; its starting formulas are right for any lists. The answer says so.
* Lemma 1, equality axioms: "induction on A" is only named. It closes as follows. Prove t=u -> (At <-> Au). Atoms: (N). not, ->: propositionally, using both directions. (Ex)C: S gives C(t,c) from (Ex)C(t); induction gives C(u,c); K gives (Ex)C(u); likewise backwards. (J09.)
* Lemma 2, 1-5: the rank argument keeps the other lines of rank n unchanged, and the count falls by one. No gap.

## Outside the proof text
`proof/verdict.tsv` says it is undecided whether one obstacle can suffice for a circle with nested quantifiers. `answer.md` answers that one obstacle does suffice (E6). The verdict line is stale and should be corrected before it enters a table. K09 is a leftover check, marked as no longer cited.

## His programs
K01-K25 all pass (about 2 s). The searches are bounded samples (40 rounds, lists inside {0..5}); the general claims rest on the hand arguments, which hold. Three test less than their lines say:

* K13 checks hand-written arithmetic, not E2's proof or a procedure.
* K22: that At and Au carry the same marks is true by how the checker builds the node, so it cannot fail.
* K23 compares only places with equal raw marks, not the classes the figure joins (2 places missed). Repeated with the joined marks, the result still holds (J11).

K18 is two small proofs with two substitutions, a spot check only.

## My checks (`checks/run_all.py`, J01-J09, J11)
Written independently (J11 reuses his code on purpose): truth tables for the identities of E2, E3, E6; all splittings for E3 and E6; all lists inside {0..8} for E2; growth for E3 and E6; Lemma 2 steps 1-5 with my own model on 120 random refutable sets (ranks up to 3, few at rank 3; constants inside terms); the equality-axiom induction on 150 random nested formulas. All pass; no counterexample found. I did not test Lemma 1 as a whole on generated proofs.
