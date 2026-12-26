# Method

Every formula was fetched by the script from `text.md` by token number, so the reading itself was tested. All claims are propositional; full tables or full enumeration (16 and 256 functions) decide them. Only L34 (the procedure for normal forms) is a sample: 1500 random formulas, evidence and no proof. Steps were also compared sign for sign where possible (L36, L38, L57-L59), which tests more than equivalence.

Four claims fail as read, all on transcribed rows; all four are damage already noted by the first reader, and the ink shows the repair. Nothing new was found. The calculation did not choose alone in L15: eight fillings of the damaged formula pass, and the smallest repair is not the one in the ink.

Not checkable: readings of words. The word in page 8 r25 stays a matter of its shape: two pairs of laws on these pages fit the sentence (L59, L64).

One helper was corrected: the side remark of L59 on r23/r24 first compared badly formed sides and printed "False"; the verdict of the claim was not affected. The first reader's "keep" decisions on formulas are covered by the claims themselves, not listed twice, except where the calculation is sensitive. The struck drafts of page 6 (r02, r03, r06) were not examined.

Checker: `from_tex` returns None for `\underline`, for lists with commas and for damaged formulas; the script removes underlining and splits lists. It cannot say where a formula is damaged.

A next reader could compute: termination of the three steps.

Folder: page 7 r03.1 holds two members that stand in the ink in r04, so they appear twice. The word "falsch" of r17 is split between r16.2 and r17.1.

`checks/make_ledger.py` and `checks/write_rest.py` write the ledger and the texts.
