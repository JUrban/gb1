# Reading a page as its editor, without the photograph

You are editing pages of Paul Bernays's lecture manuscript *Mathematische Logik* (Göttingen, winter semester
1929/30).  Most rows of a page have been transcribed by an expert (a working transcription; it has slips of its
own).  Some rows were read by a machine instead.  In those rows the words can be taken as they stand, but the
formulas were typed by a reader who looked at each row on its own and did not follow what the page is about.
About one such formula in ten is not what the manuscript has: a letter taken for another (B and C, x and y, a and
u, a plain capital and a German one), one sign for another (& and ∨, an arrow and ∼), a bar or an index or a
bracket lost or added, a piece left out.

**You do not have the photograph.**  Your task: for every formula of the rows marked `*`, say from the text and
the mathematics alone whether it can stand, and if not, what the page needs at its place.

## Your folder

One folder per page, `pageNNN/`, with `text.md`: the page, row by row, in reading order.  Rows marked `*` are the
machine-read rows; under each of them its formulas are listed with their numbers (`r12.1`, `r12.2`, …).  The
other rows are the expert's transcription or, where it says so, another machine reading; they are context.

Open nothing outside your folder.  No network, no programs other than what you need to read the files, no helpers
of your own (no sub-agents).  Never leave a command waiting for input; never end a command with a bare `cat` or an
unclosed here-document.

## How to work

1. Read the whole page and write `pageNNN/argument.md`: in five to fifteen lines, what the page does.  What is
   defined, claimed, derived; which letters stand for what; which formula is taken up again in a later row; what
   each marked formula has to say for the sentence or the derivation around it to be right.
2. For each marked formula: is it well formed as typed?  Does it say what the sentence around it says?  Do its
   letters, indices and brackets agree with the same formula elsewhere on the page?  Does the step of the
   derivation go through with it?
3. Decide: `keep` (it can stand), `change` (it cannot; give the formula the page needs, in full) or `open` (the
   text does not settle it; give the typed formula and name the other reading in your note).  Do not change
   a formula because another would be more usual or more elegant: only where the page as it stands is wrong with
   it.  A writer can slip, and you cannot see the ink: give a low certainty where the text does not force the
   change.

Two ways of typing the same formula are not a change (`\to` or `\rightarrow`, spaces, `\mathfrak{A}` or
`\mathfrak A`).  Type in the style of the marked rows.

## Your answer

`pageNNN/formulas.tsv`, tab-separated, one line for **every** numbered formula of the page, no header:

    r12.1<TAB>keep, change or open<TAB>the formula (in $…$; with keep and open, as typed)<TAB>certainty<TAB>-<TAB>argument

* `certainty` 0 to 100: your probability that the formula in your line is what the manuscript has.
* `argument`: what the page needs at this place and whether the formula gives it (one sentence).

Work page by page.  When all pages are done, write `DONE` into a file `done.txt` in your folder and stop.
