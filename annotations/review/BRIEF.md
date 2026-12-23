# Brief: visual review of machine readings against known outlines

You check a machine reading of one line of a Gabelsberger shorthand manuscript (Paul Bernays,
lecture notes on mathematical logic, 1929/30) **by comparing shapes**.  You do not need to read
Gabelsberger shorthand, and you must not guess words from the meaning of the sentence.

## What a review sheet shows

`data/<review folder>/pNNN/lLL.png`, one sheet per manuscript line:

1. the colour crop of the line;
2. the cleaned line image; under it coloured bars with numbers 1, 2, 3, … mark where the
   recogniser places each token of its reading (the bars come from the recogniser and can be
   off by part of a word, especially where the reading is wrong);
3. one row per number: the proposed word ("reading", with the recogniser's raw score), then up
   to three other candidates ("n-best" = other readings the recogniser considered, "optical" =
   words that fit the ink at this position best when no language model is used).  Next to each
   candidate are up to three **known outlines** of that word: crops of the same word from
   lines of the manuscript that an expert has transcribed (ids like `p041_l11_w00`).
   "no known outline" means the manuscript has no transcribed example of that word;
   "formula" (¤) marks a stretch that the recogniser takes for a formula; "punctuation" has no outline.

The crops are cut automatically; a crop can include a bit of a neighbouring word or a
punctuation mark, or be cut short.  Outlines of the same word vary in size and slant; what
identifies a word is the sequence of strokes (shape, direction, loops, relative height, position
relative to the writing line, thick/thin).

## What to do

For every numbered position of every sheet, compare the ink at that position with the known
outlines of the proposed word and of the other candidates, and give a verdict:

| verdict | meaning |
|---|---|
| `same` | the ink is clearly the same outline as the known outlines of the proposed word |
| `similar` | probably the same outline (small differences, or the crop boundaries make it hard to be sure) |
| `different` | the ink is clearly not the outline of the proposed word |
| `noex` | no known outline is shown for the proposed word, so it cannot be compared |
| `unclear` | cannot tell (bar misplaced, ink too faint, exemplars inconsistent with each other) |
| `formula` | the position is marked as a formula (¤) and the ink there is indeed a formula / longhand symbols |
| `notformula` | the position is marked as a formula but the ink is shorthand |
| `punct` | punctuation-only token (say `punct` if a matching mark is visible, `different` if clearly none) |

If another candidate of the row matches the ink better than the proposed word, write that
candidate in the column `better` (only words shown on the sheet; never a word of your own).
If the ink at a position clearly contains more outlines than the reading accounts for (a word
is missing in the reading), say so in `note`.

Judge the shapes only.  A candidate is not better because it would make a better sentence.
Be strict with `same`: it should mean that you would be surprised to be wrong.

## Output

One TSV file (tab-separated, with this header), one row per numbered position:

```
page	line	pos	reading	verdict	better	note
89	7	2	logischen	same		
89	7	9	menge	similar		
```

## Rules

* Open only the review sheets of your pages and this brief.  Do **not** open any other file of
  the project (no transcriptions, no edition pages, no reading files, no notes) — the point of
  the exercise is an independent visual check.
* Look at every sheet yourself (Read tool on the PNG).  If a sheet is too small to judge a
  detail, you may crop and enlarge parts of the PNG with Python (PIL) into your scratch folder.
* Do not edit any project file other than your output TSV.
