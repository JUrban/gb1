# Referee: independence of the formulas of page 20 (R047)

**Verdict: stands.** I found no step that fails. Two sketches are too short, and one limit can be removed.

## The statement

The page claims no independence; `answer.md` says so. The question is the results reader's, and `answer.md` answers it for the right objects. I compared the 13 formulas with the photograph (overview, r17): r09, r10, r13–r16, r18 and the two behind the stroke stand as written; r16 begins with the arrow and takes its antecedent from r15; r17 reads "ebenso für ∨, und für →", which gives four formulas. The rules are those of the lecture, substitution and the Schlußschema.

Rows r11–r12 only *name* laws for &, ∨ and negation. So the question has two forms: the 13 written formulas alone, and the list with laws. Both are answered. The second depends on the choice of seven laws, which is the ledger reader's (L48); `answer.md` says this.

## The steps

- **Part 1 (13 tables).** The method is sound: validity in a table is kept by substitution, and by detachment if no distinguished value implies an undistinguished one. All 13 tables pass in my evaluator (J01). An exhaustive run over all 2-valued tables (J03) separates exactly r13, r18, r15.2 and r16.2, the four for which two values are given.
- **Part 2, r13, r18, dist.** The tables pass (J02). The step "whatever laws for &, ∨, ¬, written as equivalences" is argued, not computed. It is right: &, ∨, ¬ are Boolean in both tables, so both sides of such a law have the same value, and X∼X has the distinguished value. The restriction matters: in the table given for r13, A&B→A and A→A∨B fail (J06). It can be removed: a second table of mine (J08) refutes only r13 and gives X→Y the distinguished value whenever X ≤ Y in the Boolean algebra. For r18 the table given already does this.
- **dist.** With both distributive laws (page 6) neither is independent: from ¬¬(A∨(B&C)), De Morgan, the other law and De Morgan back give dist.
- **Part 2, the 17 dependences.** The sketches are correct, with two omissions. For r17 with → (left) the passage A∼B ⟹ ¬A∼¬B, that is r14, is also needed, and likewise for r15 and r16; these are available there, and the derivations use them. No circle arises, because each derivation is made from the full remaining 19. For r09 and r10 the danger is that the dropped formula enters through symmetry or replacement; it does not (J09, J10).
- **assoc.** The four lemmas are derived without assoc, then used. Correct (J24).
- **"Must contain r13, r18 and dist"** follows from their independence.

## The programs

`proof/checks/run_all.py` does not start in the folder as handed to me: it looks for `base.py` under `proof/units/`, which was not copied. With the path to `units/c05/checks` supplied, unchanged otherwise, 39 of 39 pass in 10 seconds.

The checks are real. K02–K17 test detachment, all other formulas, and the failure of the one. K18–K38 admit only axiom instances, detachment and substitution into theorems, and check that the dropped formula was not used. One printed line says too much: K15 "any law of &, |, ~ may be added" is shown by its table for equivalences only (`answer.md` words it correctly; J08 supplies the rest).

## My own checks (25, all pass)

- J01–J03, J05–J08: as above.
- J04: all 2-valued tables with the seven laws; none refutes a dependent formula. Weak: no 2-valued table separates anything there.
- J09–J25: for each of the 17 dependent formulas the first reader's program is run, the sequence of its theorems recorded, and each entry justified afresh by a kernel of mine: axiom instance other than the dropped one, detachment from earlier entries, or substitution into an earlier entry. His checker is not trusted.

A random search over 3-valued tables reached none satisfying the other 19; it says nothing and is not counted.

## For the edition

The proposed note to R047 may stand. "Laws for &, ∨, ¬ added, r13 and r18 stay independent" holds without the proviso on equivalences.
