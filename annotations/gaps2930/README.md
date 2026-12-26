# The untranscribed rows of Hs 973:212 after the second pass (26 Dec 2026)

Report: `reports/gaps2930.md`.  How it was made, by which models, at what cost: `PROVENANCE.json`.

* `pNNN.json`: one file per page, written by `scripts/gaps2930.py publish` and read by the edition builder
  (`src/edition/machine.py`, `second_pass`).  `rows` holds every row without transcription that the pass read:
  `text` as printed, `how` it came about, the number of `formulas`, of `doubtful_formulas` and of formula marks
  left.  `starting_text` is the reading the readers' packets started from; `words_from` the reading whose words
  are printed.  `differences`, `collation`, `second` and `third` are the tables of the page's block G; a row's
  `english` is its translation where the words are new or changed in this pass.
* `answers/`: every reader's list of changes (`pageNNN.edits.tsv`) and notes, by batch and reader (`cNN` a
  collator, `fNN` a second formula reader), and the letter judges' answers with the key of their questions.
  The lists include the hidden control rows; the page files do not.
* `answers/third/`: the third, blind formula reading of the rows that held a doubtful formula (`t01` to `t05`,
  `rows.json` the rows given, `third_readings.json` the three readings of every such formula,
  `kept_doubtful.json` a mark kept after a look at the photograph).  The same lists hold these readers' formulas
  for 241 transcribed rows (the search for slips in the transcription's formulas, see the report).
* `answers/english/`: the 36 rows whose words changed, as given to the translator, and the translations.

Nobody has checked these rows against the manuscript.  The transcription itself is not changed by anything here.
