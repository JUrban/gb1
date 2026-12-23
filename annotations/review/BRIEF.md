# Brief: visual review of machine readings against known outlines

You check a machine reading of one line of a Gabelsberger shorthand manuscript (Paul Bernays,
lecture notes on mathematical logic, 1929/30) **by comparing shapes**.  You do not need to read
Gabelsberger shorthand, and you must not guess words from the meaning of the sentence.

## What a review sheet shows

`data/<review folder>/pNNN/lLL.png`, one sheet per manuscript line (a long line is split over
`lLL_a.png`, `lLL_b.png`, …, each with the whole line on top):

1. the colour crop of the line (it can include parts of the lines above and below);
2. the cleaned line image; under it coloured bars with numbers 1, 2, 3, … show the stretch of
   the line that the recogniser assigns to each token of its reading.  The bars come from the
   recogniser and can be off by part of a word, especially where the reading is wrong.  The
   cleaned image sometimes loses ink that the colour crop shows;
3. one row per token that can be compared (tokens that are a formula, punctuation, or a word
   without any known outline have a number on the line but **no row**; give no verdict for them).
   A row shows, from left to right:
   * a framed, enlarged crop of **the ink at this position**;
   * the proposed word ("reading", with the recogniser's raw score) and up to three **known
     outlines** of it: crops of the same word from lines of the manuscript that an expert has
     transcribed (ids like `p041_l11_w00`), enlarged by the same factor;
   * up to two other candidates with their known outlines ("n-best" = another reading the
     recogniser considered, "optical" = a word that fits the ink at this position when no
     language model is used).  "no known outline" means the manuscript has no transcribed
     example of that word.

   The faint horizontal line through every crop marks the middle of the height-normalised line,
   so the height and position of an outline relative to it can be compared between the ink and
   the known outlines (several short words differ only in that).

The crops are cut automatically; a crop can include a bit of a neighbouring word or a
punctuation mark, or be cut short.  Outlines of the same word vary in size and slant; what
identifies a word is the sequence of strokes (shape, direction, loops, relative height, position
relative to the writing line, thick/thin).

## What to do

For every position that has a row, compare the ink at that position with the known
outlines of the proposed word and of the other candidates, and give a verdict:

| verdict | meaning |
|---|---|
| `same` | the ink is clearly the same outline as the known outlines of the proposed word |
| `similar` | probably the same outline (small differences, crop boundaries, or another candidate of the row has outlines you cannot tell apart from these) |
| `different` | the ink is clearly not the outline of the proposed word |
| `struck` | the ink at this position is struck out or overwritten |
| `formula` | the ink at this position is a formula or longhand symbols, not shorthand |
| `unclear` | cannot tell (stretch misplaced, ink too faint or lost, known outlines inconsistent with each other) |

If the known outlines of another candidate of the row match the ink better than those of the
proposed word, write that candidate in the column `better` (only words shown in the row; never
a word of your own).  If the ink at a position clearly
contains more outlines than the reading accounts for, or the stretch covers only part of an
outline, say so in `note`.

Judge the shapes only.  A candidate is not better because it would make a better sentence.
Be strict with `same`: it should mean that you would be surprised to be wrong.

## Output

Every page folder holds `template.tsv` with one row per position to review (`line` = the number
in the sheet's file name, `pos` = the number of the position on the line, `reading` = the
proposed word).  Copy it, fill the columns `verdict`, `better`, `note`, and write the result to
the output file you were given.  Keep the header and the rows as they are:

```
page	line	pos	reading	verdict	better	note
89	7	2	logischen	same		
89	7	9	menge	similar		
```

## Rules

* Open only the review sheets and templates of your pages and this brief.  Do **not** open any other file of
  the project (no transcriptions, no edition pages, no reading files, no notes) — the point of
  the exercise is an independent visual check.
* Look at every sheet yourself (Read tool on the PNG).  If a sheet is too small to judge a
  detail, you may crop and enlarge parts of the PNG with Python (PIL) into your scratch folder.
* Do not edit any project file other than your output TSV.
