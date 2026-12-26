# The untranscribed rows of Hs 973:212 after the second pass (26 Dec 2026)

Report: `reports/gaps2930.md`.  How it was made, by which models, at what cost: `PROVENANCE.json`.

* `pNNN.json`: one file per page, written by `scripts/gaps2930.py publish` and read by the edition builder
  (`src/edition/machine.py`, `second_pass`).  `rows` holds every row without transcription that the pass read:
  `text` as printed, `how` it came about, the number of `formulas`, of `doubtful_formulas` and of formula marks
  left.  `starting_text` is the reading the readers' packets started from; `words_from` the reading whose words
  are printed.  `differences`, `collation` and `second` are the tables of the page's block G.
* `answers/`: every reader's list of changes (`pageNNN.edits.tsv`) and notes, by batch and reader (`cNN` a
  collator, `fNN` a second formula reader), and the letter judges' answers with the key of their questions.
  The lists include the hidden control rows; the page files do not.

Nobody has checked these rows against the manuscript.  The transcription itself is not changed by anything here.
