# Method

Checked: the four conditions for a real by exact arithmetic with rational and irrational cuts; the theorem on the union by exhausting all relations on 3 and 4 abstract points; reducibility, induction, equivalence and one-ness over small domains; the axioms and the two descriptions of page 53 in the 16 finite sets of rank at most 3. The neighbouring readings (reversed <, exchanged letters, other index, insertion left out) were computed beside each formula.

Result: every formula on the four pages holds as read. The only failure is a word, 053 r06.11; the repair is in the ink. The first reader's formula decisions, all of them "keep", are confirmed. L13 and L16 passed only after one correction of my formalisation; the first versions are recorded there.

Not checkable: undefinability of recursion and of V, sufficiency of the two restrictions, the programme of one axiom system. The word open at 050 r14.11 has no formula beside it.

Limits of the checker: no second-order quantifiers, no arithmetic, no epsilon; these are plain Python in `checks/run_all.py`. "No countermodel up to n" is evidence; short proofs are in `proofs.md`. L15 and L17 test the form of the formulas only.

Next: page 54 r01-r05, whether 1) and 2) give the null set and all finite sets (1a and 1b without separation have a one-thing model x={x}, so 2 is needed); an explicit P for which V is not arithmetical.

Folder: nothing missing. Rows 051 r17-r21 and 052 r02-r07 are absent from `text.md` without a remark (they are printed under page 47 in `whole.md`); L24, L26 and L27 cover them. `text.md` orders the box of page 53 backwards. `tools/compare.py` prints a deprecation warning, harmless.
