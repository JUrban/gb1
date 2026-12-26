# Referee's report: page 22, the independence tables

**Verdict: stands.**

## The statement

The page (r18-r19) demands that each axiom be independent of the others of its own group and of the preceding groups. `answer.md` proves exactly this for the 16 axioms, by finite tables that keep the distinguished values under detachment. It does so twice, with (A→¬A)→¬A and with A→¬¬A as V 2 (r14). I compared the formulas with the photographs. The ink of r05/r06 has (B→C)→((A→B)→(A→C)), and r12 ends in A~B, as used here.

What goes beyond the page is marked as such.

## The steps

* **Tables.** I typed the tables from the text of `answer.md`; only the ~ tables, and & and ∨ for I 1, come from `tables.txt`, as the text directs. All 16 do their work in both forms (J01, J02). So do the places of failure (J04).
* **Least number of values.** Confirmed by going through all two- and three-valued tables (J08, J09).
* **Independence of all the others.** Fourteen axioms in each form, by table. The exceptions are I 2, I 3 (first form) and I 1, I 3 (second form) (J03). Their dependence rests on the derivations below.
* **I 1 with A→¬¬A, steps 1-7.** Each step follows. Step 2 is I 3 applied to an instance of step 1. Step 3 is III 3 with B := A. Step 4 is III 1 put into I 4 with its premises exchanged. Step 6 needs C = Q→A, which is allowed, since steps 3-5 hold for every C. I wrote the derivation out again with my own rule-only checker (J13).
* **The version with &** is only sketched in the text ("the same can be done"). I carried it out: Q→((Q→¬A)→¬A); by V 1, Q→(¬¬A→C) with C = ¬(Q→¬A); by A→¬¬A, Q→(A→C); by II 3 and II 1, (A→C)→(A→A); then exchange (J14).
* **I 3 and I 2.** `answer.md` gives no steps, only the reference to c06 and the program. The terms in the program prove what is claimed. I rechecked them with my own condensed detachment (J15-J17). I 2 is obtained without using I 3 as an axiom, so both can be left out together in the first form.
* **Not both I 1 and I 3.** Table I13 is right (J06).
* **Consequences for r20-r21.** They follow; "changes nothing in what is derivable" rests on c06, L19, not on a check here.

## Blemishes that do not touch the result

1. "Groups II and III are essential" is too strong as worded. Either one alone suffices, as the answer's own two derivations show. K07 proves that they cannot *both* be missing.
2. In this copy `run_all.py` stops at K16 with a file error: it looks for `proof/units/`, while the folder lies one level higher. With the path corrected it passes, and J18 confirms the 34 tables. They are indeed not missing.
3. Only `tables.txt` says that the table for I 3 also refutes V 3. This is harmless, since V comes after I.

## The programs

K01-K14 test what they say. The searches K08 and K09 are complete: they prune only tables that violate an axiom or detachment. In the derivations, unification only finds the substitutions; a separate function then checks every line as an instance or a detachment. One check tests less than its line says: K15 asserts what "the ink has", which no program tests. The photographs do.

## My own programs

`checks/run_all.py`, 18 checks, all pass, under a second. No code is shared with the first reader; his long proof terms for I 2 and I 3 are used only as data. Attempts to break the claims, over every table with at most three values:

* no model of I 1, I 4, V 1-3 refutes I 2 or I 3 (J10);
* no model of I 1, I 2, I 4, V 1, A→¬¬A, V 3 refutes I 3 (J11);
* of the 406 models of I 3, I 4, A→¬¬A, V 3 that refute I 1, none admits an ∨ with III 1 and III 3, and none that also satisfies V 1 admits an & with II 1 and II 3 (J12).
