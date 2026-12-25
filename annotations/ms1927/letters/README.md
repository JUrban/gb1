# The third look at single letters (stage 10; H15 in notes/NOTEBOOK.md)

Eleven questions on eight pages of the 1927 edition, 25 December 2026, four judges (`claude-opus-5-6`, brief
`config/letter_judge.md`, three questions a judge).  `jN/qM/question.md` and `refs.md` are what a judge was given
besides the row images, `jN/answers.tsv` what it wrote; `KEY.json` says which candidate was whose and which
formula tokens of which page a row stands for (it was kept outside the judges' folders).

The row images are not in the repository; this builds the folders again, images included, from the run folders
and the collated lists (see `annotations/ms1927/collation/README.md` for `/tmp/a79` and `/tmp/a20`, before the
`letters.py apply` line there):

    GB_NO_1927=1 python scripts/ms1927/letters.py packet /tmp/letters /tmp/letters_key/KEY.json data/ms1927/N79:/tmp/a79 data/ms1927/N20:/tmp/a20

The test of the stage on planted questions is in `annotations/letters_test/`.
