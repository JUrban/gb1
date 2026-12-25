# Which of two letters is written in the row?

Two readers typed the formulas of a manuscript from photographs (lecture notes on mathematical logic in German,
about 1930, one writer; the prose is in shorthand, the formulas in ordinary writing).  At some places they typed
different letters.  Each folder `q1`, `q2`, ... is one such question about one pair of letters.

In a question folder:

* `question.md` names the two candidates, **A** and **B**, in LaTeX (`\mathfrak{A}` is a German capital as this
  writer forms it by hand, `\mathcal{A}` a script capital, a bare letter is Latin writing, `\phi` Greek), and lists
  the rows `x01`, `x02`, ... with the number of places.  **You are not given what the readers typed in these rows.**
  In each row one of the two candidates is written in a formula, at that number of places, and the other candidate
  is not written in the row at all; which one, is the question.
* `rows/x01_a.png` (and `x01_b.png` when the row is wide: two overlapping halves) show the row, enlarged.  A row
  can also hold shorthand, other letters and other formulas.
* `refs.md` lists reference rows `a1`, `a2`, ... for candidate A and `b1`, ... for B, with images `refs/a1.png`:
  rows **from other pages of the same manuscript in which both readers typed that letter**; in the typed text of a
  reference row the letter is marked ⟦ ⟧, so that you can find it in the image and see how this writer forms it.
  A candidate may have no reference rows: then it stands nowhere where the readers agree.

For every row decide **from the ink** which of the two letters is written in it.  Learn the two forms from the
reference rows, then look through the formulas of the row for a sign of either form.  The answer may differ from
row to row: both letters can occur in the manuscript.  Do not decide by which letter is more usual in logic.  A
reference row was typed by readers and can be wrong; if a reference contradicts the others, say so.

Write `answers.tsv` in this folder (the folder that holds this file), tab-separated, one line per row, no header:

    question <TAB> row <TAB> A | B | other | ? <TAB> certainty 0-100 <TAB> what you saw, in a few words

`other`: the row holds neither candidate (say which sign you take to be meant).  `?`: it cannot be told.
Certainty is a whole number: how sure you are of this row's answer.  Answer every row of every question.

Open nothing outside this folder.  No network, no sub-agents, no changes to anything but `answers.tsv` (and scratch
files of your own in this folder).  Never leave a command waiting for input; never end a command with a bare `cat`
or an unclosed here-document.
