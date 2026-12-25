# Which letter is it?

Two readers typed the formulas of a manuscript from photographs (lecture notes on mathematical logic in German,
about 1930, one writer; the prose is in shorthand, the formulas in ordinary writing).  At some places they typed
different letters.  Each folder `q1`, `q2`, ... is one such question about one pair of letters.

In a question folder:

* `question.md` names the two candidates, **A** and **B**, in LaTeX (`\mathfrak{A}` is a German capital as this
  writer forms it by hand, `\mathcal{A}` a script capital, a bare letter is Latin writing, `\phi` Greek), and lists
  the rows `x01`, `x02`, ...  For each row it gives the row as typed, with **☐ at every place of the letter in
  question** (all ☐ of one row are the same letter).  The German words of a row are typed from shorthand; they only
  help you to find the formulas.
* `rows/x01_a.png` (and `x01_b.png` when the row is wide: two overlapping halves) show the row, enlarged.
* `refs.md` lists reference rows `a1`, `a2`, ... for candidate A and `b1`, ... for B, with images `refs/a1.png`:
  rows **from other pages of the same manuscript in which both readers typed that letter**; in the typed text the
  letter is marked ⟦ ⟧.  A candidate may have no reference rows: then it stands nowhere where the readers agree.

For every row decide **from the ink** which letter stands at ☐.  Find the sign in the row image, compare it with the
signs marked in the reference rows of both candidates, and look whether the same sign stands in a word written out
in ordinary letters in the row.  The answer may differ from row to row: both letters can occur in the manuscript.
Do not decide by what the mathematics would want, or by which letter is more usual in logic.  A reference row was
typed by readers and can be wrong; if a reference contradicts the others, say so.

Write `answers.tsv` in this folder (the folder that holds this file), tab-separated, one line per row, no header:

    question <TAB> row <TAB> A | B | other | ? <TAB> certainty 0-100 <TAB> what you saw, in a few words

`other`: the sign is neither candidate (name the letter in the last column).  `?`: it cannot be told.  Certainty is
how sure you are of this row's answer.  Answer every row of every question.

Open nothing outside this folder.  No network, no sub-agents, no changes to anything but `answers.tsv` (and scratch
files of your own in this folder).  Never leave a command waiting for input; never end a command with a bare `cat`
or an unclosed here-document.
