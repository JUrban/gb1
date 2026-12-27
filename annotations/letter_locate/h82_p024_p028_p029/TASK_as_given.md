# Where is each letter?  Placing the letters of a formula on the page

You get strips of manuscript pages with handwritten formulas (lecture notes of a logician, about 1930), and for
each formula its *skeleton*: the formula as another reader typed it, with every variable letter replaced by a
numbered blank, □1, □2, …  Your task is to say **where on the strip the letter of each blank is written**.

You are not asked what the letter is, and you do not say it: not in the hand-in, not in a note.  Others will be
shown the letters cut out at the places you name, and will say what they are; they will see nothing else.

## What is in your folder

* `rows.md`: for each row its name (like `p122_r14`), the skeleton, the names of its tiles, and between which
  heights the row's own ink lies.
* For each row, tiles: overlapping pieces of the strip from left to right, enlarged twice.  `…_tK.png` carries
  **marks**; `…_tK_plain.png` is the same piece without them.  The top and left edge of every tile are rulers in
  page coordinates (a number every 50, a tick every 10); the plain tile also has faint lines every 50.
* A mark is a thin coloured box with a number, drawn around one connected piece of ink of about letter size.
  The number stands just above the box (odd numbers) or just below it (even numbers), in the colour of the box.
  Numbers run from left to right over the whole strip and are the same in all tiles of a row.  A strip shows ink
  of the rows above and below as well; those pieces carry marks too.

## How to work

1. Read the skeleton.  It gives the build of the formula from left to right: brackets, capital letters,
   connectives, and where the blanks stand between them.  It is another reader's typing and can be wrong in a
   detail; where the ink has something else, the ink counts.
2. Find that build in the ink of the row: go from left to right through the tiles, matching brackets and capital
   letters, and so reach each blank in its turn.  Use the plain tile to see the ink and the marked tile to name
   the place.
3. For each blank:
   * if one mark holds the body of the letter written there and nothing else of size, give its number;
   * if the letter is joined to a neighbour inside one mark, or is spread over several marks, or has no mark, give
     `-` for the mark and the page coordinates of the middle of the letter's body, read off the rulers;
   * if you cannot find the place (the ink is built differently from the skeleton, the row is cut off, the place
     is covered), give `?` and say in the note what you see there.  That is a full answer; do not guess.
4. A mark is never the answer to two blanks.  Before you hand in, go through each row once more from the left
   and check that the places you named stand in the order of the blanks.

## Hand-in

`places.tsv`, tab-separated, no header, one line for every blank of every row:

    row<TAB>blank<TAB>mark<TAB>x<TAB>y<TAB>certainty<TAB>note

`row` as in `rows.md` (`p122_r14`); `blank` the number alone; `mark` a number, `-` or `?`; `x` and `y` page
coordinates where the mark is `-`, otherwise `-`; `certainty` from 0 to 100 that this is the place of the blank;
`note` a few words or `-` (never the name of a letter).  Last, `done.txt` with one line: the number of blanks you
placed and the number you could not.

## In this folder

In the rows of this folder a blank can also stand for a capital letter, for a digit, or for a single sign that
stands between letters (a connective).  Treat it exactly like a letter: say where it is written and never what
it is.  What the skeleton still shows of the formula (brackets, arrows, bars, words) is your guide to its build.
