Checked: the sum formulas as arithmetic on small numbers; each step of the transitivity proof by structural
comparison, truth table or finite domains; the incidence axioms in three finite geometries; the k-valid claims on
1, 2, 3 elements; the two-element expansions by a program that replaces the quantifiers and compares sign for sign.

Not checkable: the two statements about all derivations (L19, L23) and the heuristic remark (L28).

The checker has no constants and no expansion over a domain; `expand`, `rename` and `drop` in `checks/run_all.py`
supply them. Truth in a standard model was the test for axioms: it shows a wrong reading, not independence.

The calculation refuted four formulas; in all four the ink shows plainly the reading that passes. I saw the page
overviews before running anything, so the ink was not looked at blind.

Seen in the ink but required by no claim, hence not entered: page 83 r06 has A_1, B_1, B_2 where the transcription
has A_1, A_2, B_2. The struck formulas before r16 and r17 of page 83 are not in the text.

A next reader should compute: the existential axiom and scheme on two elements, substitution and detachment
(page 84), and the general k; words of machine-read rows were not checked, except the number words of page 82
r09 and r11 and the remark of page 81 r07, which the calculation supports.

Folder: no `first/`, `lecture/`, `asked/`, so no `reading` lines. In page 81 r11-r12 token numbers have got inside
the LaTeX. `ledger.tsv` and `changes.tsv` are written by `checks/make_ledger.py` and `checks/make_changes.py`.
