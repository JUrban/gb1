# Note on these pages (lecture manuscript 1929/30)

Each row of `text.md` carries a mark.  `T`: the row is from an expert's working transcription of the shorthand; it
is good, and it is a working draft.  `M`: the transcription has nothing for this row, and the text is a machine
reading; expect errors.  `–`: not text.

The transcription is never changed.  A repair on a `T` row is therefore entered as a `doubt` (it needs both: a
claim that fails by calculation with the formula as transcribed, and ink that shows the other reading); a repair on
an `M` row as a `change`.  At the top of a page there may be a list of doubts already on record: do not repeat them.

Six pages of the manuscript are held back and are in no folder (25, 45, 64, 85, 91, 113); `whole.md` has a gap
there.  Signs: `\seq` and `\to` are both his implication arrow, `\overline` the negation bar, `\sim` equivalence,
`\mathfrak` letters stand for arbitrary formulas, `\vert` is the stroke of incompatibility where he uses it.

## Formulas nobody read

Some formulas of your pages stand in `text.md` as `¤`: they were left unread.  They are part of your task, and for
them the order of work is this.

1. Before you look at the ink of the row, work out from the argument what the formula has to do in its place (a
   premise, the result of a step, an instance of a rule, the example a sentence announces, a line of a table) and,
   wherever a program can do it, compute the candidates that fit.  This is a ledger line of kind `reading`; its
   note says how many candidates pass (one, a few, a family, or "the calculation says nothing here").
2. Then read the ink of the row sign by sign (`pageNNN/rows/`, enlarged where needed) and say which candidate it
   shows, or that it shows none of them.  The ink decides what is entered: if it shows a formula the calculation
   refutes, enter what the ink shows and let the ledger say that the page fails there.
3. Enter the formula in `pageNNN/changes.tsv` under its token: decision `change`, the formula in the TeX of the
   page text between dollar signs, your certainty that it is sign for sign what the ink has, what the ink shows,
   the ledger line.

`done.txt` gets a second line: unread formulas on your pages, read, left unread.
