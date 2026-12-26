# Method

Checked: every substitution and detachment of pages 17–20, sign for sign on parsed formulas (own simultaneous substitution and detachment in `checks/run_all.py`), and the formulas of page 20 by truth table. For failing rows all changes of one connective or one bar were searched; each time exactly one candidate passed, and the ink shows it. The two unread formulas were found by trying the formulas in play. The derivations were also run end to end on concrete formulas.

`checks/selfcheck.py` compares the formulas used "as read" with `text.md`; only p20 r03, whose formula is split over five tokens, had to be compared by eye. `checks/build_ledger.py` writes `ledger.tsv`.

Order of work: the page overviews were looked at before the script was run, so the ink was known when the claims were formalised. The formulas were nevertheless entered as `text.md` has them. No formalisation was altered after a FAIL.

The FAIL lines are eight, but L12/L14, L21/L22 and L26/L27 are three misreadings counted twice. L04 is a misplaced letter on a transcribed row. L18 is a clash of variable names on the paper.

Not checkable: remarks on implication (p17), the sentence that finitely many formulas suffice, and laws only named (p20). L02 is a sample for substitution, L33 is run for 3 and 4 formulas only.

Entries in `changes.tsv` for p19 r05, r08 and p20 r03 confirm readings that carried a question mark; they repair nothing.

Not computed: whether 𝔊 with the clashing variable could yield 𝔉 by another route; whether the formulas of p20 follow from the axioms of p21–22.

The folder: `first/`, `lecture/`, `asked/` are absent. p19 r12 and r13 cut one insertion twice, so the same G appears in both rows. `tools/logic.py`: nothing failed.
