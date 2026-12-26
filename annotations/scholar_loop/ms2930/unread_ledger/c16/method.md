# Method

Checked: every replacement and inference rule by truth table; the quantifier rules as implications from the premise for all values of a, over domains of 1 to 3 elements; the change of letters on page 66 symbolically, on one instance with a in both members and x bound.

Unread formulas: for r10 and r13 of page 65 and r12 of page 66 the candidates were enumerated before the ink was opened (`checks/candidates.py`). For page 63 r20 and page 66 r24 the calculations (L07, L36) were run after the ink had been seen, so they confirm and do not predict. The calculation left one candidate up to the order of two letters or members in L14 and one up to spelling in L36; in L31 the formula of page 63 had to choose between two; in L16 the shape of the next row did; in L07 the order is not determined.

Not checkable: the schema of disjunction (only named). The substitution rules of page 63 are definitions and are not listed.

The checker has no bound-variable bookkeeping: renaming, the side conditions and the rule of formation are written in `checks/run_all.py`. Its `_signature` has to be called through the module.

A next reader should run page 66 on further instances (several bound letters, b also in the antecedent).

About the folder:

* page 66 r06: the ink has the second and third formula in the other order than the transcription. Both orders are valid, so by the rule no doubt is entered (L30).
* page 66 r15 and page 67 r18 have formulas in the ink that have no token in `text.md` (L34, L50).
* `first/`, `lecture/` and `asked/` are missing, so column 11 is empty throughout.
* `looks/` holds my enlarged rows.
* `checks/make_ledger.py` rewrites `ledger.tsv`.
