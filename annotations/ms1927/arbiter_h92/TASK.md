# Which of the two formulas does the argument require?

You get pages of lecture notes of a logician, written in the 1920s in shorthand, as a program and several readers
have typed them: German words in lower case, formulas in `$…$` (LaTeX; `\mathfrak{A}` is a German capital,
`\overline{A}` a bar for negation, `(Ex)` "there is an x", `(x)` "for all x", `\to`, `\&`, `\vee`).  The typing
has mistakes: a word can be wrong or missing; `⟨…⟩` is an outline nobody read, `[…?]` a doubtful reading, `~~…~~`
text the writer struck out, `◌` a formula nobody typed.

At the numbered places `⟦1⟧`, `⟦2⟧`, … a formula stands in the manuscript, and two readers of the handwriting
have typed it differently.  Under each page the two typings are listed as `A` and `B`, in an order drawn at
random.  A program has typed all candidates out in one uniform way (`\overline A` for a bar over A,
`\mathfrak A`, no spaces); how a candidate is typed can differ from the typing of the same formula in the text and
says nothing.  **You do not get the manuscript.  From the sentence and the argument alone, say which of the two
the writer needs at the place.**

## How to answer

* `A` or `B`: the sentence and the argument require this one and rule the other out: a reader who follows the
  argument would write this one (the letter the sentence has just introduced, the formula the next step uses,
  the term the rule is applied to, the formula that makes the statement true).
* `either`: the argument does not decide.  Both would do; or the two differ only in the way of writing (a
  bracket, an argument such as `(x)` written out or left off, a dot, a letter where either letter is a free
  choice); or you cannot follow the passage as typed.  **This is a full answer, and a wrong choice costs far more
  than an `either`.**
* `neither`: the argument rules out both.  Then give, in the fourth column, the formula it requires.

Some of the places are known to us and some are not; you cannot tell which.  Do not try to guess what the ink
looks like or which reader is the better one; we want what the argument requires.  The two typings of a place can
both be wrong, and one of them can be much longer than the other (one reader may have taken in a neighbouring
formula, or left the end off).  The text between the places is not certain either: do not let one doubtful word
decide a place.

## In your folder

`pages.md`: the pages in order, row by row (`l07:` is row 7 of the page; `+l07:` is a row that was written on
another page and belongs here by the writer's mark).  Before and after some pages a few rows of the neighbouring
page are given for the context; they hold no places.  The candidates stand under each page.

## Hand-in

`answers.tsv`, tab-separated, no header, one line for every place:

    number<TAB>A, B, either or neither<TAB>certainty 0 to 100<TAB>for neither: the formula required, else -<TAB>what in the text decides it, or why it is not decided

Last, `done.txt` with one line: how many `A`, `B`, `either`, `neither`.
