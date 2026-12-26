# Page 22: the independence tables, for both forms of V 2

**Item.** Page 22, r18–r19 (R055): each axiom is to be independent of the others of its group and of the preceding groups. Write out the tables, also with A→¬¬A for V 2 (r14).

**Outcome.** The demand holds for all 16 axioms, in both forms. The tables are in `checks/tables.txt`. The item's premise needs correcting: c06's tables were not missing. They are in `units/c06/checks/tables.txt`, and all 34 do what their lines say (K16). I give a smaller, readable set, checked by a separate program.

**New.** With A→¬¬A for V 2, **I 1 is derivable from the other axioms**. This settles the question c06 left open (L24).

## Tables

→ keeps the distinguished values under detachment in every table. Rows are the value of A, columns that of B.

*Two values, 0 true.* Only one sign departs from the usual table:

| axiom | change | axiom | change |
|---|---|---|---|
| II 1 | A&B := B | IV 1 | A~B := B→A |
| II 2 | A&B := A | IV 2 | A~B := A→B |
| II 3 | A&B false | IV 3 | A~B false |
| III 1 | A∨B := B | V 2, either form | ¬A false |
| III 2 | A∨B := A | V 3 | ¬A true |
| III 3 | A∨B true | V 1, with A→¬¬A | ¬A := A |

*More values.* 0 is distinguished (for V 1: 0 and 1). & is the maximum and ∨ the minimum, except for I 1. The tables of ~ are in the file.

| axiom | → | ¬ | fails at |
|---|---|---|---|
| I 1 | 011/000/011 | 100 | A=2, B=0 |
| I 2 | 012/001/000 | 210 | A=1, B=2 |
| I 3 | 011/002/000 | 100 | A=1, B=0, C=2 |
| I 4 | 0113/0000/0003/0000 | 1000 | A=2, B=1, C=3 |
| V 1, both forms | 002/002/000 | 021 | A=1, B=0 |

- I 2 is the table 0, ½, 1 of page 29.
- Two values do not suffice for I 1–I 4, nor for V 1 with the first form of V 2. Three do not suffice for I 4. Both by complete search (K08, K09).
- I 3 needs three values, not the four of c06's table.

## Independence of *all* the others

This is more than r18–r19 ask, but r20 ("im Ganzen auch nur eine Abhängigkeit") is about it.

**First form, (A→¬A)→¬A.** The other fourteen axioms are each independent of all the remaining fifteen (K04). I 2 and I 3 are not: both follow from I 1, I 4, V 1–3 (K13, K14; c06's derivations, unfolded and rechecked line by line).

**Second form, A→¬¬A.** Fourteen are again independent of all the rest, now including I 2 (K05). The exceptions are I 1 and I 3.

*I 1 from I 3, I 4, III 1, III 3, V 2, V 3* (K10, 27 lines):
1. A→A, from ¬¬A→A and A→¬¬A by I 4.
2. Q→((Q→A)→A), from (Q→A)→(Q→A) by I 3.
3. (C→A)→(A∨C→A), from III 3 and 1.
4. (A∨C→A)→(A→A), from III 1 by I 4 and I 3.
5. (C→A)→(A→A), from 3 and 4 by I 4.
6. Q→(A→A), from 2 and 5 by I 4, with C = Q→A.
7. A→(Q→A), from 6 by I 3.

The same can be done with & (K11, 36 lines): II 1, II 3 and V 1 in place of III 1, III 3, with C = ¬(Q→¬A).

*I 3* follows from I 1, I 2, I 4, V 1–3 (K12, c06's derivation).

*Not both.* A three-valued table satisfies everything except I 1 and I 3 (K06), so only one of the two can be left out.

*Groups II and III are essential.* Without them I 1 is independent, even with both forms of V 2 (K07).

The first form escapes this argument because step 1 is not available without I 1: in the table for I 1, A→A fails at A = 2.

## What this means for the page

- r18–r19: correct in both forms.
- r20–r21: "only one dependence, I 2" fails in both forms. In the first, I 3 is dependent as well. In the second, I 2 is *not* dependent, while I 1 and I 3 are. "Oder auch" (r14) therefore changes nothing in what is derivable, but it changes which axioms can be spared.
- As transcribed, r05.1 line 4 is an instance of I 1, and r12.1 is not identical (K15). On the overview photograph both formulas (r06, r12) show the forms used here. These doubts are already on record, so I add no `changes.tsv`.

## Status

R055 keeps *stated, proof supplied by a reader*. Its note should now read: tables in the folder, both forms of V 2. The account's remark on the two forms (S05) should add that with A→¬¬A, I 1 and I 3 are each dependent, but not both together.

**Open.** Nothing in this item. Every claim is a finite table or a derivation checked line by line. `checks/run_all.py -v` prints the two short derivations.
