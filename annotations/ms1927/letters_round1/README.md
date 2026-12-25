# The first round of the third look at single letters (H15 in notes/NOTEBOOK.md): a record, not applied

**Not applied to the edition.**  In this round the judges were shown the row as the collator typed it, with the
letter blanked.  A control then showed that a question of this form can be answered from the typed row without
the photograph (65 of 66 planted rows), so the stage was changed: the judges of `../letters/` have the
photographs and nothing typed about the row, and only their verdicts are in the edition.  At all 43 rows asked
in both rounds the two rounds give the same letter.

Eleven questions on eight pages of the 1927 edition, 25 December 2026, four judges (`claude-opus-5-6`, brief
`config/letter_judge.md`, three questions a judge).  `jN/qM/question.md` and `refs.md` are what a judge was given
besides the row images, `jN/answers.tsv` what it wrote; `KEY.json` says which candidate was whose and which
formula tokens of which page a row stands for (it was kept outside the judges' folders).

The row images are not in the repository; this builds the folders of this round again, images included, from the run folders
and the collated lists (see `annotations/ms1927/collation/README.md` for `/tmp/a79` and `/tmp/a20`, before the
`letters.py apply` line there):

    GB_NO_1927=1 python scripts/ms1927/letters.py packet /tmp/letters /tmp/letters_key/KEY.json data/ms1927/N79:/tmp/a79 data/ms1927/N20:/tmp/a20

The test of the stage on planted questions is in `annotations/letters_test/`.
