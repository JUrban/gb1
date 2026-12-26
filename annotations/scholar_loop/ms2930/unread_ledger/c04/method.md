# Method

Every formula of the four pages was put into `tools/logic.py` with "or" binding closer than "and" and compared with `text.md` by program (`from_tex`) wherever a single formula carries the claim. Normal forms (p. 15) were checked over all 256 functions of three variables. For the axiom systems (p. 16) I wrote a condensed-detachment checker (`checks/cd.py`) and derived the systems from each other (`checks/derive.py`); this refutes the necessity of Frege's third formula as transcribed.

Unread formulas: the overview photograph of p. 16 was opened before the candidates were computed, so the order the note asks for was not kept: the counts of candidates were computed independently of the ink, but by a reader who had seen it. For r07 the count holds only within a stated shape. r11.2 is a brace, not a formula.

Not checked: that Nicod's formula suffices, and completeness itself. The arithmetic premises of p. 13 have finite evidence only.

The checker has no derivations, only truth tables and single detachments; `from_tex` returns None for unbalanced brackets without saying why.

A next reader should derive the system from Nicod's formula with the scheme of p. 17, read the three outlines between the two formulas of p. 14 r11, and look for a cutting of *letzten* for p. 16 r10.8.

The folder: no `first/`, `lecture/` or `asked/`. Two places are unread without carrying the sign for it: p. 14 r11 (formulas mentioned only in a note) and p. 15 r01 (an omission sign). The row images of p. 16 r21 and r22 are cut too narrow; the rest of those rows is in r19, r18 and the overview.
