# Which of the two formulas does the argument require?

You get pages of a lecture on mathematical logic of 1929/30, typed from a manuscript in shorthand: German words,
formulas in `$…$` (LaTeX; `\mathfrak A` is a German capital, `\overline A` a bar for negation, `(Ex)` "there is an
x", `(x)` "for all x", `\to`, `\&`, `\vee`, `\sim` between two formulas "equivalent").  Rows marked `r07:` were typed by a transcriber; rows marked `m07:`
are rows the transcriber left out, as a program and two readers typed them: less certain (`[…?]` is a doubtful
reading, `⟨…⟩` an outline nobody read, `¤` a formula nobody typed, `[…]` a gap).  Any typing can have a slip.

At the numbered places `⟦1⟧`, `⟦2⟧`, … a formula stands in the manuscript, and it has been typed in two ways.
Under each page the two typings are listed as `A` and `B`, in an order drawn at random.  A program has typed all
formulas out in one uniform way (`\overline A` for a bar over A, `\mathfrak A`, no spaces); how a formula is typed
says nothing.  **You do not get the manuscript.  From the sentence and the argument alone, say which of the two
the writer needs at the place.**

## How to answer

* `A` or `B`: the sentence and the argument require this one and rule the other out: a reader who follows the
  argument would write this one (the letter the sentence has just introduced, the formula the next step uses,
  the term the rule is applied to, the formula that makes the statement true).
* `either`: the argument does not decide.  Both would do; or the two differ only in the way of writing (a
  bracket that changes nothing, a line under a formula, dots written out, a word typed letter by letter); or you
  cannot follow the passage as typed.  **This is a full answer, and a wrong choice costs far more than an
  `either`.**
* `neither`: the argument rules out both.  Then give, in the fourth column, the formula it requires.

Some of the places are known to us and some are not; you cannot tell which.  Do not try to guess what the ink
looks like or who typed which; we want what the argument requires.  The two typings of a place can both be
wrong.  The text between the places is not certain either: do not let one doubtful word decide a place.

## In your folder

`pages.md`: the pages in order, row by row.  Before and after some pages a few rows of the neighbouring page are
given for the context; a place of that page shows there with its number.  The candidates stand under the page a
place belongs to.

## Hand-in

`answers.tsv`, tab-separated, no header, one line for every place:

    number<TAB>A, B, either or neither<TAB>certainty 0 to 100<TAB>for neither: the formula required, else -<TAB>what in the text decides it, or why it is not decided

Last, `done.txt` with one line: how many `A`, `B`, `either`, `neither`.
