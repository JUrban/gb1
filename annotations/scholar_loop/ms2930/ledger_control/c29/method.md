Checked: all formulas of the four pages, in a small second-order extension of the checker (`checks/so.py`): bound predicate letters run over all predicates of a domain of 1 to n elements (n mostly 4; 3 or 2 where two two-place predicates are involved). Purely propositional claims are complete checks. "Holds only in infinite domains" was checked as "no model up to n", with a witness on an initial piece of the numbers; `proofs.md` gives the general arguments, which are mine, not the page's.

Order: I looked at the page overviews and at enlarged rows before I wrote the checks, so the eye was not blind to the calculation, or the reverse. The failures are nevertheless computed from the text as it stands.

Not checked: provability on the first against the second level, the holding of the infinity formulas in every infinite domain, the equivalence of the definitions (choice).

The checker fell short: no second-order quantifiers, no constant 0, and `valid_upto` cannot take a fixed relation.

Formalisations corrected once: L27 (scope), L37 (a demand of my own the page does not make).

For the next reader: read the struck headings 121.r03, r12 and r17 (shorthand, not transcribed) against L40–L46; the calculation says what the struck formulas do. In 122.r08 the struck formula has a bar in the ink that the note leaves out (L54).

In the folder: no `first/`, `lecture/`, `asked/`. 120.r11 repeats the end of 120.r10, and 120.r12 has a round bracket too many. 120.r16 ends with part of the ink of r17. All seven repairs are on transcribed rows, hence `doubt`. The transcribed row 120.r14–r15 differs from the ink in a whole formula, not in one sign.

`checks/make_ledger.py` writes `ledger.tsv`; `checks/view.py` cuts rows; `look*.png` are its output.
