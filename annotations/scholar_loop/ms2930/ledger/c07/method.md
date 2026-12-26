# Method

Formulas are read by program from `text.md`. Group I is the combinators K, W, C, B: a derivation is a term, the program computes its most general conclusion by detachment with unification and compares it with the page. Lines given as detachment, substitution or chain are compared sign for sign. Non-derivability is shown by tables. For page 29 the values are piecewise linear in three variables; the program finds their exact maximum at the corners of the linear pieces, so "always 0" is a proof for all real values.

For kind `reading`, PASS means that the proposal passes; whether the change is needed stands in column 11.

Not checked: two cancelled fragments, and the proviso "in one calculus".

Limits of the checker: `logic.py` has no sign for the circle (read through as `&`, then renamed), no `\underline`, and no derivations; `checks/common.py` supplies them. `from_tex` gives None for an unbalanced formula, which here was the finding itself.

The calculation could not choose between the two formulas of page 29 r18 (both always 0); I opened the ink there although nothing failed. It also does not show that I 4 is the only axiom that serves on page 26 r30.

Formalisations corrected once: page 27 r05 (outer bracket; still fails), page 28 r04 (the replaced formula had been left among the premises), page 29 r16 and r22 (part of a brace; bracket of the whole remark).

To compute next: whether I 3 can be spared at page 26 r30 (no table of three values decides it), and a separating model for page 28 r04 which also satisfies III 3.

Folder: `first/` numbers its page 27 heading as r02, whose text stands only in a note; page 28 r22 is cut by the lower edge. Nothing else wrong.
