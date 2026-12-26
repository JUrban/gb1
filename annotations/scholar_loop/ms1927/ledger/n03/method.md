# Method

The pages are mostly prose: 44 lines, 34 checkable. I worked with exact fractions and with dyadic expansions having infinitely many 1s. A set given by a condition (x < q, 2x² < 1) lets the program decide “there is a fraction with this beginning” exactly, so the rule of page 27 was run on infinite sets too. Every formula was put in as read. No claim failed, so there are no repairs and no changes.tsv. For each formula I also ran rival readings; for the indices and the rule of page 27 the rivals fail.

Not checkable: the postulate, the remarks on laws, the ban on page 28, the statement that every normal set comes from a magnitude (axiom 6**), and three letters on which nothing depends.

New from the calculation and the ink:
- the first line of the figure on page 26 has open and filled points alternating, so it is a division too, and not a cut;
- the rule for the bound never gives period 0 if the members have none.

Limits: passes on samples are evidence, not proofs; the short proofs are in proofs.md. L04, L23, L32, L39 and L44 are reconstructions, not claims of the page. `tools/logic.py` has no arithmetic, so most checks are plain Python. run_all.py takes about 30 seconds. The open words (page 27 r19.3; page 28 r03.5, r07.7) are outside what a calculation decides.

A next reader could compute the rule with the added pages 30–33 and the version in signs on pages 50–51.

Folder: there is no `asked/` and no NOTE.md; page028/text.md contains rows of pages 32 and 33 without photographs here; first/page027/changes.tsv calls most formulas `keep`, and I listed those as readings. `checks/make_ledger.py` writes ledger.tsv.
