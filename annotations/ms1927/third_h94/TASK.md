# Type one formula of a row, sign for sign

The rows are from a notebook on mathematical logic of the 1920s, written in German: shorthand, some longhand,
and formulas.  In each row below, one formula has been taken out of the typed text and `¤` stands in its place.
**Type that formula as the ink has it.**  Nobody's earlier typing of it is shown to you, and none is in this folder.

## Files

* `rows.md`: the places in order.  For each: its name, the row as typed with its formulas taken out, and the names
  of its pictures.
* The pictures `NAME_1.png`, `NAME_2.png`, ...  The first begins with the row's band over the whole width of the
  page, reduced: black wedges at the left and right mark the row, and two red ticks on the upper edge mark the
  stretch that is enlarged.  Then that stretch enlarged, in one tile or several from left to right, which
  overlap a little.  Each tile has rulers at the top and at the left in the numbers of the page; faint blue lines
  every 50 are part of the rulers, not of the page.
* `notation.md`, `notation_1.png`, `notation_2.png`: see the next section.


## The writer's two alphabets: `notation_1.png`, `notation_2.png`, `notation.md`

Before you start, study the two sheets `notation_1.png` and `notation_2.png` beside `notation.md`.  They show
ten rows of the same writer from another notebook (N1 to N10), and `notation.md` gives each of them as an
editor typed it.  The writer uses two alphabets for the capital letters of formulas: a German hand, typed
`\mathfrak{A}`, and a Latin script, typed plain `A`.  Both are cursive and have loops, and a page may use
only one of them, so do not judge by how ornate a letter looks: compare it with the sheets.  A letter drawn
in the manner of those typed `\mathfrak{…}` there is typed `\mathfrak{…}`; a letter drawn in the manner of
those typed plain is typed plain; say in the last column when you could not tell.  The sheets also show how
the arrow, the bar, `\&`, `\vee`, indices and `(Ex)` look in this hand.  They are examples of notation only:
the rows asked about here are other rows.

## The typed row

It is there so that you find the place; you need not read the shorthand, and a typed word can be wrong.  `¤` is
the formula asked for.  `◌` is another formula of the row: not yours.  `~~...~~` is text struck out on the paper.
`⟨...⟩` is an outline nobody read.  `[... ?]` is a doubtful word.  The formula asked for is everything of the
formula that stands at `¤`, between the typed item before it and the one after it; where `¤` is all there is in
the row, the whole row is the formula.  The enlarged stretch was cut by a program between the neighbouring typed
words and holds the formula; a word of the neighbours, or another formula, may show at its ends.

## How to type

As in `notation.md`: German capitals `\mathfrak{A}` and Latin script capitals plain `A`, as the section on the
two alphabets says; a bar over something `\overline{...}` as far as
the bar reaches, a line under something `\underline{...}`, `\to`, `\lor`, `\&`, `\sim`, `(x)`, `(Ex)`,
indices `_1`, `_{\nu}`, dots `\dots`.  Two formulas side by side with a wide gap: `\quad` between them.

Take your time.  Go bracket by bracket and letter by letter.  Count the opening and the closing brackets as they
stand on the paper and do not balance them yourself.  Look at every bar and how far it reaches, at every index
and stroke.  Compare each capital with the notation sheets.  Where a letter could be one of two (a small Latin
letter against another, a Latin capital against a German one, a letter against a Greek one), type the likelier
one and name the other in the last column.  **Do not correct or complete the mathematics: if the paper has a
slip, type the slip.**  Signs struck out on the paper are left out; say so in the last column.

## What to hand in

`answers.tsv` in this folder, tab-separated, no header, one line for every place of `rows.md`:

    NAME <TAB> $...$ <TAB> certainty 0-100 <TAB> (x1-x2, y) what was hard, which letters could be another

The answer is the formula between dollar signs, or `cannot read`, or `nothing` if no formula stands there.  The
last column begins with the place by the rulers: the x of the first and of the last sign you typed and a y of the
row.  The certainty is your chance that every sign is as on the paper.  Then write `done.txt` with the number of
lines.
