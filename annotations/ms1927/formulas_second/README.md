# The formulas of 54 pages, typed a second time

On 25 December 2026 a second reader (`claude-sonnet-5-6`, 27 sessions of two pages, 2,588,327 tokens) typed
every formula of the 54 published pages of the 1927 notebook that hold a formula of eleven or more symbols.
It had the collator's packet without the collator's answers (page overview, enlarged rows, the reading before
collation with `¤` at every formula, the notation sheets) and the sheet `config/formula_reader.md`.

    gNN/pageNNN/edits.tsv    the second reader's lines: formula, insert, delete (row, what, where, text, certainty, remark)
    gNN/pageNNN/rows.tsv     the reading it was shown
    gNN/notes.md             what it could not settle
    gNN_index.json           which page of which run a folder holds
    n79_dirs.txt, n20_dirs.txt   the folders of each run, for scripts/ms1927/formula_check.py

`scripts/ms1927/formula_check.py` applies these lines to the run's own lists, pairs the formulas with the
collator's row by row and marks every formula with the second reading (commands in
`../collation/README.md`).  Result and what the agreement is worth: `reports/ms1927.md`, section 2j.

Ten of these pages carry held-back blocks of the transcription (the names in `../collation/n79_v1_names.txt`):
whoever measures on those blocks should not read their files word by word.
