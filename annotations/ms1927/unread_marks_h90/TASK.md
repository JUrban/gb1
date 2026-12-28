# What is written at the mark?

You get rows of manuscript pages: lecture notes of a logician, of the 1920s, in Gabelsberger shorthand, with
formulas, single letters and names in ordinary longhand.  For each row another reader has typed the words and
the formulas.  At one place of each row that reader put the mark `¤`: something is written there that is not
shorthand (a formula, a letter, a name made of letters or numerals), and it was not typed.
**Your task is to type what is written at the mark.**

Some of the rows are known to us and some are not; you cannot tell which, and nothing depends on your giving
one answer rather than another.

## What is in your folder

* `rows.md`: for each row its name (like `p028_l06`), the row as typed with the one `¤`, and its pictures.
* For each row an overview (`…_overview.png`: the whole width of the page, reduced; the row is the band between
  the two black wedges at the left and right edge) and tiles (`…_tK.png`: overlapping pieces from left to
  right, enlarged twice).  The top and left edge of a tile are rulers in page coordinates.
* `notation.md`, `notation_1.png`, `notation_2.png`: ten rows of the same writer as an editor typed them.  This
  is how formulas are typed here.

## How to work

1. Find the row in the overview.  Ink above and below the band belongs to the neighbouring rows, with one
   exception: an insertion written above or below the line and led into it by a stroke, a brace or a caret
   belongs to the row, and the mark may stand for it.
2. Find the place of the mark by what is typed before and after it.  Longhand letters, brackets and arrows of
   the typed formulas are easy to find in the ink; the shorthand words are the outlines between them.  The
   mark stands where the typed row has `¤`, in the order of the row.  The typed words can be wrong in detail;
   the order of what is written counts.
3. Open the tile that shows the place and type what is written there, sign for sign, as on the notation
   sheets: German (Fraktur) capitals `\mathfrak{A}`, a bar `\overline{A}`, arrows and connectives `\to`,
   `\lor`, `\&`, an index `a_1`, an exponent `a^2`, a star `^*`, an upright stroke `\mid`; Latin letters and
   Roman numerals as they are; everything else as it looks.  Type the ink.  Do not correct or complete it, and
   do not choose a reading because it would make better mathematics.
4. If only shorthand is written at the place, answer `nothing`.  If something is written and you cannot read
   it, answer `cannot read` and say what it looks like.  Both are full answers and better than a guess.

## Hand-in

`answers.tsv`, tab-separated, no header, one line for every row of `rows.md`:

    row name<TAB>$...$ (or nothing, or cannot read)<TAB>certainty 0 to 100<TAB>where it stands (x, y in page coordinates) and what you saw

Last, `done.txt` with one line: for how many rows you typed something, how many `nothing`, how many
`cannot read`.

## In this folder: the rows above and below

`rows.md` also gives, for each row, the rows above and below it as they have been typed (words in the reading we
have, formulas in `$…$`).  Their ink is accounted for.  A formula that is typed in one of them, or elsewhere in the
row itself, is not what the mark stands for, even if it is the formula nearest to the place.  A `¤` in a
neighbouring row is that row's own place, not yours.  The typed words can be wrong in detail; the order counts.

Some of the marks in this folder stand where nothing is written that is not already typed.  If at the place of the
mark you find only shorthand, or only ink that the row or a neighbouring row already has, answer `nothing` and say
in the last column what stands there.

## In this folder: what is different from the description above

* The notebook is of 1927.  Each row has **one picture**, `NAME.png`.  Its upper part is the row's band over the
  whole width of the page, reduced: the black wedges at the left and right mark the row, and the two red ticks on
  the upper edge mark the part that is enlarged.  Its lower part is that part of the row enlarged twice, with
  rulers at the top and at the left; give the place of what you type by these rulers.
* The place of the mark was found by a program and lies in the enlarged part, most likely near its middle; it can
  be off by a word.  Find it by what is typed before and after, as described.
* In the last column of `answers.tsv` begin with the place in the rulers' numbers: for a single sign one point,
  `(x, y)`; for a formula of several signs the x of its first and of its last sign, `(x1-x2, y)`; for `nothing`
  the x of the two typed items between which you looked, `(x1-x2, y)`.
* In a typed row `◌` is another place where a formula stands unread: not yours.  `~~…~~` is text struck out on the
  paper.  `⟨…⟩` is an outline nobody read.  A `[… ?]` is a doubtful reading.
