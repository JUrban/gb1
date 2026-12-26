Checked: the theorem of the upper limit in both forms, its three proofs, and all formulas of page 19.

How far each check reaches:
- Proofs: the order arguments (L05, L07, L10, L21, L22, L25, L26), as ground instances decided by truth table. The instances (a fraction between two reals, a witness in M) were chosen by hand. Page 19 by polynomial identities.
- Samples only: L03, L08, L11, L20, L29-L31, L33, L34 (unions of intervals and points with rational ends, 14 digits); L23 uses roots of fractions. L06 is "no countermodel up to 3".
- Not checkable: comparisons of simplicity, the role of the theorem, the postponed recursion.

The three FAIL lines: the empty set (tacit condition), the word in -folge on page 18 r04 (plain in the ink), and page 18 r15 without its unread bracket (repaired in the ink). No typed formula failed.

The calculation requires only the bracket of page 18 r15.7. For the three letters S it excludes G but cannot choose S among other letters; that rests on the ink. I knew the first reader's readings before looking, so my looks are not independent.

`tools/logic.py` has no arithmetic, dense orders or sets; `checks/base.py` supplies them. `valid_upto` returns None for success, which is easy to misread.

Earlier decisions about words (not formulas) were not computed: page 17 r08.6, page 19 r02.7, r03.16, r21.5, r11.1. First-reader "keep" lines with formulas are covered by the claim lines, not listed again.

Next reader: compute the recursion of pages 27-28 against L31; look for other compounds in -folge(n) to settle page 18 r04.14 (the ending may be plural).

Folder: no `asked/`, no `NOTE.md`; nothing wrong found. `looks/` holds my enlargements.
