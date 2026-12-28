# Which of the two formulas stands in the manuscript?

You get pages of lecture notes of a logician, written in the 1920s in shorthand, as a program and several readers
have typed them: German words in lower case, formulas in `$…$` (LaTeX; `\mathfrak{A}` is a German capital,
`\overline{A}` a bar for negation, `(Ex)` "there is an x", `(x)` "for all x", `\to`, `\&`, `\vee`).  The typing
has mistakes: a word can be wrong or missing; `⟨…⟩` is an outline nobody read, `[…?]` a doubtful reading, `~~…~~`
text the writer struck out, `◌` a formula nobody typed.

At the numbered places `⟦1⟧`, `⟦2⟧`, … a formula stands in the manuscript, and two readers of the handwriting
have typed it differently.  Under each page the two typings are listed as `A` and `B`, in an order drawn at
random.  A program has typed all candidates out in one uniform way (`\overline A` for a bar over A,
`\mathfrak A`, no spaces); how a candidate is typed can differ from the typing of the same formula in the text and
says nothing.  For every place you have photographs of the manuscript.  **Say which of the two the ink has.**

## How to work (the order matters)

1. **Read the page as text first** and follow what it does: what is defined, claimed, derived; which letters
   stand for what; which formula a later row takes up again.
2. **For each place, find where exactly `A` and `B` differ**: a letter, a sign, a bar, an index, a bracket, a
   piece that one has and the other lacks, a name in German or in Latin script.  Work out what each version says
   and which one the sentence or the step needs, if it needs one.  Write down for yourself what stroke of ink
   would tell the two apart.
3. **Then look at the photograph at that spot.**  Where one typing has a sign that the other lacks, settle first
   whether there is ink at the spot at all, and whose: the row's own, the tail of a letter of the row above or
   below, an addition written above or below the line and led in by a mark, something written over or struck
   out.  Compare the stroke with the same letter or sign where both typings agree, in this row or the rows
   next to it in the picture.
4. **Go back and forth.**  If the ink does not show what the argument needs, think about the argument again; if
   the argument needs something that neither typing has, look in the ink for exactly that.
5. **Before you answer `A` or `B`, check the one you chose against the ink sign by sign**, also where the two
   typings agree, and the alphabet of every letter (a German capital typed as a Latin one is another formula).
   If the ink has your candidate but for one sign, the answer is `neither`, with the formula you see.

Where one typing only has more at an end than the other, the question is whether that ink is there, next to
the formula on the row, and reads as typed.  Whether the writer meant it as part of the same formula or as the
next one is not asked: if the ink is there and reads so, the longer typing is the one the ink has; if there is
no such ink at that end (or it belongs to another row, or is a word), the shorter one.

The rule: the mathematics tells you what to look for and may choose between readings that the ink allows.  It
may not put on the page what the ink does not show.  An answer `A` or `B` means: I saw it.

## How to answer

* `A` or `B`: the ink has this one where the two differ.  Say which stroke decides it.
* `either`: the photograph does not decide (the stroke can be read both ways, the spot is not in the pictures,
  or the two differ only in the way of typing).  Say in the last column what the argument would prefer, if
  anything.  **This is a full answer, and a wrong choice costs far more than an `either`.**
* `neither`: the ink has another formula than both.  Then type, in the fourth column, the formula you see.

Some of the places are known to us and some are not; you cannot tell which.  Do not guess which reader is the
better one.  The two typings of a place can both be wrong, and one of them can be much longer than the other
(one reader may have taken in a neighbouring formula, or left the end off).  The text between the places is
not certain either.

## In your folder

* `pages.md`: the pages in order, row by row (`l07:` is row 7 of the page; `+l07:` is a row that was written on
  another page and belongs here by the writer's mark).  Before and after some pages a few rows of the neighbouring
  page are given for the context; they hold no places.  The candidates stand under each page, and with each place
  the names of its pictures.
* `placeNNN_1.png`, …: the pictures of place NNN.  First the band of the row over the whole width of the page,
  reduced (black arrowheads at both ends mark the row; red ticks at the top mark the stretch enlarged below);
  then that stretch enlarged in tiles with rulers in the page's own pixels.  The formula asked for lies in that
  stretch, between the words typed next to it.  The pictures show a little of the rows above and below.
* `notation.md` with `notation_1.png`, `notation_2.png`: rows of the same writer from another manuscript and how
  an editor typed their formulas (his plain and German capitals, bars, arrows, brackets).

Open nothing outside your folder and write nothing outside it: no temporary or scratch folder either; a helper
file or an enlarged cutting you make goes into your own folder.  No network, no programs other than what you need
to look at the files, no helpers of your own (no sub-agents).  Never leave a command waiting for input; never end
a command with a bare `cat` or an unclosed here-document.

## Hand-in

`answers.tsv`, tab-separated, no header, one line for every place:

    number<TAB>A, B, either or neither<TAB>certainty 0 to 100<TAB>for neither: the formula you see, else -<TAB>where the two differ; what the ink shows there (with the ruler's x); what the argument says

Last, `done.txt` with one line: how many `A`, `B`, `either`, `neither`.
