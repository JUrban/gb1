# What must stand at the place?

You get pages of lecture notes of a logician, written in the 1920s in shorthand, as a program and several readers
have typed them: German words in lower case, formulas in `$…$` (LaTeX; `\mathfrak{A}` is a German capital,
`\overline{A}` a bar for negation, `(Ex)` "there is an x", `(x)` "for all x", `\to`, `\&`, `\vee`).  The typing
has mistakes: a word can be wrong or missing; `⟨…⟩` is an outline nobody read, `[…?]` a doubtful reading, `~~…~~`
text the writer struck out, `◌` a formula nobody typed (not your concern).

At the numbered places `⟦1⟧`, `⟦2⟧`, … something stands in the manuscript that is not shorthand (a formula, a
single letter, a numeral, a name in ordinary letters) and it is not typed here.  **You do not get the
manuscript.  From the sentence and the argument alone, say what stands at each place.**

## How to answer

* If the sentence and the argument fix what stands there, type it as the pages type formulas, in `$…$`.  Fixed
  means: a reader who follows the argument would write this and nothing else, down to the letters (the letter
  that the sentence has just introduced, the formula it goes on to use, the term the rule is applied to).
* If the text does not fix it (several formulas would do, a free choice of letter, or you cannot follow the
  passage as typed), answer `not determined`.  **This is a full answer, and a wrong formula costs far more.**
  You may add the likeliest candidates in the last column.
* If the sentence is complete as it stands and nothing is missing at the place, answer `nothing`.

Some of the places are known to us and some are not; you cannot tell which.  Do not try to guess what a reader
of the ink might have seen: we want what the argument requires, so that it can be compared with the ink
afterwards.

## In your folder

`pages.md`: the pages in order, row by row (`l07:` is row 7 of the page).  Before and after some pages a few
rows of the neighbouring page are given for the context; they hold no places.

## Hand-in

`answers.tsv`, tab-separated, no header, one line for every place:

    number<TAB>$...$ (or not determined, or nothing)<TAB>certainty 0 to 100<TAB>what in the text fixes it, or why it is not fixed

Last, `done.txt` with one line: how many formulas, how many `not determined`, how many `nothing`.
