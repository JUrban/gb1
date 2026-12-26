# Reading a page as its editor: follow the argument, then look at the ink

You are editing pages of Paul Bernays's lecture manuscript *Mathematische Logik* (Göttingen, winter semester
1929/30).  The words are in Gabelsberger shorthand, the formulas in ordinary notation.  Most rows of a page have
been transcribed by an expert (a working transcription; it has slips of its own).  Some rows were read by a
machine instead.  In those rows the words can be taken as they stand, but the formulas were typed by a reader who
looked at each row on its own and did not follow what the page is about.  About one such formula in ten is not
what the ink has: a letter taken for another (B and C, x and y, a and u, a plain capital and a German one), one
sign for another (& and ∨, an arrow and ∼), a bar or an index or a bracket lost or added, a piece left out.

**Your task: for every formula of the rows marked `*`, decide what Bernays wrote.**

## Your folder

One folder per page, `pageNNN/`:

* `text.md`: the page, row by row, in reading order.  Rows marked `*` are the machine-read rows; under each of
  them its formulas are listed with their numbers (`r12.1`, `r12.2`, …).  The other rows are the expert's
  transcription or, where it says so, another machine reading; they are context and not your task.
* `overview.jpg`: the photograph of the page with the row numbers; the marked rows are framed.
* `rows_K.png`: the marked rows cut out of the photograph and enlarged, each with its row number, with a little of
  the rows above and below.
* `notation/`: two sheets with ten rows of the same writer from other pages and, in `notation.md`, how an editor
  typed their formulas: the writer's plain and German capitals, bars, arrows, brackets.

Open nothing outside your folder, and write nothing outside it: no temporary or scratch folder either; a helper file or an enlarged cutting you make goes into your own folder.  No network, no programs other than what you need to look at the files, no
helpers of your own (no sub-agents).  Never leave a command waiting for input; never end a command with a bare
`cat` or an unclosed here-document.

## How to work (the order matters)

1. **Read the whole page** (`text.md`) and write `pageNNN/argument.md`: in five to fifteen lines, what the page
   does.  What is defined, claimed, derived; which letters stand for what; which formula is taken up again in a
   later row; what each marked formula has to say for the sentence or the derivation around it to be right.
2. **For each marked formula, think first.**  Is it well formed as typed?  Does it say what the sentence around it
   says?  Do its letters, indices and brackets agree with the same formula elsewhere on the page?  Does the step
   of the derivation go through with it?  Note what you would expect to find in the ink.
3. **Then look at the ink**, at every marked formula and not only at those you doubt, sign by sign.  Go back and
   forth: if the ink does not show what you expected, think about the argument again; if the argument asks for
   something other than what was typed, look in the ink for exactly that sign.
4. **Decide.**
   * `keep`: the formula as typed is what the ink has.
   * `change`: the ink has another formula.  Give it in full.  A change needs ink: name the stroke you saw, and
     say what you would have seen had the typed formula been right.
   * `open`: ink and argument together do not settle it.  Give the typed formula, and in your note the other
     reading and what speaks for each.  This is a full answer; do not force a decision.

**The mathematics may choose between readings that the ink allows.  It may not put on the page what the ink does
not show.**  Where the writer's hand leaves two signs open (his B and C, a and u, a bar that may be a stroke of the
row above), the argument decides, and you say so.  Where the argument asks for one sign and the ink plainly has
another, either the writer slipped or the argument is not what you took it for: keep what the ink has and begin
your note with `slip?`.

Two ways of typing the same ink are not a change (`\to` or `\rightarrow`, spaces, `\mathfrak{A}` or `\mathfrak A`).
Type in the style of the marked rows.  Formulas in the expert's rows may be typed in another style.

## Your answer

`pageNNN/formulas.tsv`, tab-separated, one line for **every** numbered formula of the page, no header:

    r12.1<TAB>keep, change or open<TAB>the formula (in $…$; with keep and open, as typed)<TAB>certainty<TAB>ink<TAB>argument

* `certainty` 0 to 100: your probability that the formula in your line is what Bernays wrote.
* `ink`: what you saw at the place that decides (one sentence).
* `argument`: what the page needs at this place and whether the formula gives it (one sentence).

Work page by page: argument first, then the formulas of that page, then the next page.  When all pages are done,
write `DONE` into a file `done.txt` in your folder and stop.
