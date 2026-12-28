# What stands beyond the mark?

You get rows of manuscript pages: lecture notes of a logician, about 1930, in Gabelsberger shorthand, with
formulas, single letters and names in ordinary longhand.  The pictures of these pages were cut a little too
narrow, and a row can run on beyond the cut.  For each row you get one picture from a wider cut, with the old
edge marked, and the row as another reader typed it from the narrow picture, without its end (where the mark
is at the left: without its beginning).
**Your task is to type what is written on this row beyond the mark.**

Some of the rows are known to us and some are not; you cannot tell which, and nothing depends on your giving
one answer rather than another.

## What is in your folder

* `rows.md`: for each row its name (like `e07`), the side the mark is on, the typed part of the row, and the
  name of its picture.
* `eNN.png`, one picture a row.  Its upper part shows the band of the row across the page, reduced, as far as
  130 pixels beyond the mark.  Its lower part shows the place enlarged twice.  The mark is a short red stroke
  at the top and at the bottom of the band; the old edge runs straight between the two.  It is not drawn
  through the row, so that it hides no ink.
* `notation.md`, `notation_1.png`, `notation_2.png`: ten rows of the same writer as an editor typed them.  This
  is how formulas are typed here.

## How to work

1. The row is the writing in the middle of the band.  Ink at the upper and lower rim of the band belongs to
   the rows above and below.
2. Find the mark and look at what is written on the row on its far side: to the right of it where `rows.md`
   says the row's end is beyond the mark, to the left of it where the row's beginning is.  Use the typed part
   of the row only to find your place and to see how this writer's letters look.
3. Type what is written there, sign for sign, as on the notation sheets: German (Fraktur) capitals
   `\mathfrak{A}`, a bar `\overline{A}`, arrows and connectives `\to`, `\lor`, `\&`, an index `a_1`, brackets
   as they are.  Begin with the sign the old edge runs through, if it runs through one.  **Type the ink.**
   Count brackets by their strokes, not by what the formula needs: if two closing brackets are written, type
   two.  Do not complete a formula and do not correct it.
4. If what is written beyond the mark is shorthand, answer `shorthand`; you need not read it.  If nothing is
   written beyond the mark that belongs to this row (bare paper, the table, another sheet, ink of another
   row), answer `nothing`.  If something is written and you cannot read it, answer `cannot read` and say what
   it looks like.  All three are full answers and better than a guess.
5. Say whose ink it is that lies beyond the mark: `row` (it continues this row), `other row` (it belongs to
   the row above or below), `facing page` (the end or beginning of a row of the other leaf, across the fold),
   `number` (a page number, with or without an arc around it), `other sheet` (writing or a label on a sheet
   lying behind or beside this one), `-` if there is no ink there.

## Hand-in

`answers.tsv`, tab-separated, no header, one line for every row of `rows.md`:

    row name<TAB>$...$ (or shorthand, nothing, cannot read)<TAB>whose ink<TAB>certainty 0 to 100<TAB>what you saw

Last, `done.txt` with one line: for how many rows you typed something, how many `shorthand`, `nothing`,
`cannot read`.
