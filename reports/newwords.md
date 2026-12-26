# A doubt mark for words the readers had no outline of

*26 Dec 2026.  Script `scripts/newwords.py`, table `config/look_again_calibration_kind.json`, tests
`tests/test_newwords.py`.  Plan, written before the test: `notes/NOTEBOOK.md`, "plan W7".  No reader was used for
the stage itself; one translator session repaired 26 English rows afterwards.*

## The question

After the two readers (text pass, image pass) the chain's reading of rows it was not trained on differs from the
transcription in about one word of eight or nine.  The edition printed every word with a probability of 0.60 or
more plain.  Can the words that are likely to be wrong be told from the others better than that, without another
reader?

## What was counted first (exploratory, on folds 0-2, stored readings only)

Five ways of adding a reader's vote were counted on readings that already exist.  None can find more than about
one in eight of the remaining differences:

| what would be added | counted on | result |
|---|---|---|
| the formulas, now typed, shown to the text reader | 218 of 540 rows have a formula; 107 of 335 differing words stand in them | in 22 such rows read with the formulas written in, the formula decides no word |
| a second text reader of another model as a vote | 1,253 words, chain wrong at 127 | it has the transcription's word at 10 of the 127 |
| a second image reader of another model as a vote | 402 words, chain wrong at 33 | the two differ at 14 places: chain right 7, the other 2, neither 5 |
| an independent image-only reading as a vote | 1,368 words, chain wrong at 120 | it has the transcription's word at 16 and **the chain's word at 76** |
| a new word read at several places counts as confirmed | 477 new words | read once 77.2 % right; on another page too 59.0 % |

At six in ten of the places where the chain differs from the transcription, a reader of the ink who never saw the
chain's text wrote the chain's word.  The transcription is a working draft, and a comparison with it overstates
the chain's errors; the outline judges of 25 Dec had said the same (`reports/witnesses.md`).

## What is new: the gallery's vocabulary

The image reader reads by comparing an outline with labelled outlines of the same hand (the gallery).  A word
whose spelling occurs nowhere in the transcription has no labelled outline: the readers construct it from the
recogniser's letters and from sense.  The transcription is small, about 8,000 words and 1,400 spellings, so such
words are common, and not only rare ones (*Annahme*, *Widerspruch*, *definiert* occur in no transcribed row).

| folds 0-2, final reading, 3,211 tokens | tokens | as the transcription |
|---|---|---|
| spelling occurs outside the fold | 2,305 | 92.1 % |
| spelling occurs nowhere outside the fold ("new") | 477 | 76.1 % |
| class M, not new / new | 785 / 343 | 85.9 % / 72.6 % |

The 1927 read had shown the same gap (in the gallery 90 %, not in it 75 %; `reports/ms1927.md`).  It was
reported and never used.

## The stage

Every word of the final reading has a *category*: where it comes from (the recogniser's word with high or lower
posterior, a change by the text reader, a change by the image reader) and what the image reader did with it.  The
table `config/look_again_calibration.json` gave each category the share of its words that were right on the folds.
The new table splits each category by *kind*: **new** (the spelling, lower case and without punctuation, is not in
the transcription outside the pages being read), **once** (one occurrence), **known** (two or more).  A cell is
pulled towards its category's value with the weight of eight tokens.  Formula marks, numbers and single letters
keep the category's value.

Printing rule: plain from 0.80; from 0.60 to 0.80 the word carries a raised question mark (`Wort`<sup>?</sup>);
below 0.60 `[Wort?]` as before.  No word is changed.

## The test

Fixed in the notebook before it was run: both tables fitted on folds 0-2 only, then applied to pages read blind
by the same chain on 25 Dec that are in no fold of the fit.  The plan named the ten development and test pages;
page 89 turned out to belong to fold 0 and is left out, so the test is on nine pages (25, 30, 45, 53, 64, 85, 91,
113, 118).  Counts in aggregate; no row of a test page was looked at.

| nine pages, 1,050 tokens, 94 not as the transcription | category alone | with kind |
|---|---|---|
| log loss | 0.2661 | **0.2600** |
| Brier score | 0.0736 | 0.0718 |
| errors among the 10 % least sure tokens | 37.2 | 36.5 |
| errors among the 15 % least sure | 42.3 | 46.8 |
| errors among the 20 % least sure | 48.5 | 55.5 |

By kind on these pages: new 107 tokens, 79.4 % as the transcription; once 56, 82.1 %; known 781, 93.9 %.  Inside
the present class M: new 80.0 % (56 of 70), not new 88.0 % (221 of 251).

Decision rule: the kind goes into the edition if the log loss is lower with it and new words of class M are right
at least 8 points less often than the others.  Both hold, the second by a hair (8.0 points), and unevenly: 3.9
points on the six test pages, 22.7 on the three development pages.  Expectations (new 70 to 82 %, known 90 % or
more, more errors among the 15 % least sure) were met; among the 10 % least sure the new table is not better.

What the printing rule does on the nine pages:

| printed | tokens | not as the transcription |
|---|---|---|
| before: plain (0.60 and more) | 1,030 | 83 = 8.1 % |
| before: `[Wort?]` | 20 | 11 |
| now: plain | 935 | 55 = **5.9 %** |
| now: raised question mark | 100 | 31 = 31.0 % |
| now: `[Wort?]` | 15 | 8 |

With the old table and the same rule 175 words would carry the mark and 35 of them differ (20.0 %); the kind makes
the mark rarer and more often right.

The other worker asked for the same test with page 89 taken out of the fit instead of out of the test, with a
stricter vocabulary for the fit (no development page in it), and for the six reserved test pages apart
(`advice/adviser/55-vocabulary`, `scripts/newwords.py sensitivity`).  The fit makes no difference; the choice of
pages does:

| test pages | tokens | log loss, category alone / with kind | class M: new right | not new right | gap |
|---|---|---|---|---|---|
| the planned ten (four fits: as run, without 89, stricter vocabulary, both) | 1,177 | 0.2556-0.2561 / 0.2497-0.2500 | 59 of 74 | 242 of 274 | 8.6 |
| nine, without 89 (as run) | 1,050 | 0.2661 / 0.2600 | 56 of 70 | 221 of 251 | 8.0 |
| **the six reserved test pages alone** | 766 | 0.2694-0.2698 / 0.2657-0.2658 | 46 of 55 | 162 of 185 | **3.9** |

On the six pages that were never used for anything, the log loss is lower with kind, and the gap in class M is
3.9 points, under the 8 of the rule.  With 55 such words one standard error is about 5.5 points, so neither 3.9
nor the pooled 8.0 is told apart from 8.  The gap is 13.8 points on the folds and 22.7 on the three development
pages.  What is firm is the direction and the lower log loss on every subset; the size of the gap on new
material is not.

Leave-one-fold-out on the folds themselves (where the gap was first seen, so not a test): log loss 0.3386 without
and 0.3399 with kind, that is, not lower; errors among the 15 % least sure 135.0 against 147.3.  Three folds are
few for a table with three times the cells.

## In the edition

The table is applied to the rows of the 1929/30 manuscript that have no transcription and to nothing else (the
1927 and 1934 chains and the transcribed rows keep their probabilities: not tested there).  Vocabulary: the
transcription without the six test pages, which is what the edition's gallery was cut from.

| 3,330 words of machine proposals | before | now |
|---|---|---|
| plain | 3,278 | 2,712 |
| raised question mark | none | 576 |
| `[Wort?]` | 52 | 42 |

358 of the words are new, 186 occur once.  Of the new ones 268 carry the mark, 73 are plain (for instance the recogniser's
own word with high posterior that no reader doubted: 93.8 % on the folds), 17 are bracketed.

Two things to know when reading these figures:

* The edition lowers every probability of a row without transcription a little (a relation measured on a reviewed
  sample for the previous chain and carried over as an assumption).  186 of the 576 marks are words whose table
  value is 0.81 to 0.82 and falls under 0.80 only through that.  Without it 390 words would be marked, 12 % of
  the words, against 9.5 % on the test pages.
* 30 words moved between `[Wort?]` and the mark (20 out of the brackets, 10 into them), all from three small cells
  near 0.60.  The English of the 25 rows concerned, and of one row of the second pass, was translated again
  (Sonnet, 34,462 tokens; the log shows no file outside its folder); all 26 pass the structural check.

## Limits

* "Right" means: as the working transcription.  Where an independent reader of the ink sided with the chain at six
  places in ten, a part of the marked words is right and the transcription is not.
* The rule passed its test narrowly and on 1,050 tokens.  It is a better ordering of doubt, not a better reading.
* A word is "new" against 8,000 words of transcription.  Common German words are among them; a larger body of
  labelled outlines would move them out.
* Nobody has checked the rows without transcription against the manuscript.

## Commands

```
scripts/newwords.py fit --out config/look_again_calibration_kind.json
scripts/newwords.py confirm
scripts/gaps2930.py publish ...          # as in reports/gaps2930.md; the rows are printed with the new mark
src/edition/proposals.py --readings readings_a1c --import-english ...
src/edition/build.py --readings=readings_a1c
```
