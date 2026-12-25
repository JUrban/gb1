# The third look at single letters (stage 10; H15 and H15c in notes/NOTEBOOK.md)

Ten questions on eight pages of the 1927 edition, 25 December 2026, four judges (`claude-opus-5-6`, brief
`config/letter_judge_blind.md`).  The judges had the photographs of the rows and **nothing typed about them**.
`jN/qM/question.md` and `refs.md` are what a judge was given besides the images, `jN/answers.tsv` what it wrote;
`KEY.json` says which candidate was whose and which formula tokens of which page a row stands for (it was kept
outside the judges' folders).  An eleventh question is in the key with no rows: every row of its page has one of
the two letters at another place as well, and such rows are not asked.

The images are not in the repository; this builds the folders again, images included, from the run folders and
the collated lists (see `annotations/ms1927/collation/README.md` for `/tmp/a79` and `/tmp/a20`, before the
`letters.py apply` line there):

    GB_NO_1927=1 python scripts/ms1927/letters.py packet /tmp/letters /tmp/letters_key/KEY.json data/ms1927/N79:/tmp/a79 data/ms1927/N20:/tmp/a20 --blind

A first round, in which the judges were also shown the row as typed with the letter blanked, is in
`../letters_round1/`; it is not applied (see there).  The tests on planted questions are in
`annotations/letters_test/`.
