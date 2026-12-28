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
* `answers/english2/`: 26 rows translated again on 26 Dec, after 30 words changed between `[Wort?]` and the raised
  question mark (`reports/newwords.md`); 25 of them are rows of `transcription/machine_readings.tsv`.
* In `text`, `Wort<sup>?</sup>` is a word of the edition whose probability is under 0.80 (from 0.60); most often a
  word the readers had no labelled outline of.  `[Wort?]` is under 0.60.
* `answers/scholar/`: stage 11, the reader who follows the argument (`e01` to `e08`, and `f01` on pages 49 to 51;
  claude-opus-5-6, brief `config/scholar.md`).  `pageNNN.argument.md` is what the reader wrote down about the page
  before looking at the ink; `pageNNN.formulas.tsv` its answer for every formula of the rows it was given (keep,
  change or open; certainty; what it saw; what the argument needs).  `index_e.json`, `index_f.json`: the rows
  given.  `edition_score.json`: every such formula with the three earlier readings, the verdict and what was
  done in print (`scripts/scholar.py edition-score`, rule in `verdict_and_act`; notebook H26b, H26c).  A page's
  `scholar` list in `pNNN.json` is the table of its block G.
* `answers/recheck/`: the second reader (`o01`, another model) of 128 transcribed rows: the 64 on which the first
  reader's formula was not the transcription's (`answers/third/differing.json`; 61 rows since the repair of 28 Dec 2026) and 64 others; `rows.json` the
  rows given, `looked_at.json` what a look at each of the 45 agreed places showed (42 since 28 Dec 2026: three were one name typed
  two ways, which the comparison now takes as the same; notebook H98).
* `transcription_formulas.json`: those 42 places, read by the edition builder for block G of their pages
  (`src/edition/machine.py`, `transcription_formulas`).  It is about the transcription's formulas, not about the
  rows without transcription.

Nobody has checked these rows against the manuscript.  The transcription itself is not changed by anything here.
