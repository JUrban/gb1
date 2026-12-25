# Which letter is it?  (from the typed rows alone)

Two readers typed the formulas of a manuscript (lecture notes on mathematical logic in German, about 1930, one
writer).  At some places they typed different letters.  Each folder `q1`, `q2`, ... is one such question about one
pair of letters.  **You have no photographs**: only what was typed.

In a question folder:

* `question.md` names the two candidates, **A** and **B**, in LaTeX (`\\mathfrak{A}` is a German capital,
  `\\mathcal{A}` a script capital, a bare letter is Latin writing, `\\phi` Greek), and lists the rows `x01`,
  `x02`, ...  For each row it gives the row as typed, with **☐ at every place of the letter in question** (all ☐
  of one row are the same letter).
* `refs.md` lists rows from other pages of the same manuscript in which both readers typed candidate A (rows
  `a1`, ...) or candidate B (`b1`, ...), the letter marked ⟦ ⟧.  A candidate may have no such rows.

For every row say which of the two letters you think stands at ☐, judging by the typed row, the other formulas
and words in it, and how the writer uses each letter in the reference rows.  The answer may differ from row to
row.

Write `answers.tsv` in this folder (the folder that holds this file), tab-separated, one line per row, no header:

    question <TAB> row <TAB> A | B | ? <TAB> certainty 0-100 <TAB> your reason, in a few words

`?`: nothing in the text lets you choose.  Certainty is a whole number.  Answer every row of every question.

Open nothing outside this folder.  No network, no sub-agents, no changes to anything but `answers.tsv` (and scratch
files of your own in this folder).  Never leave a command waiting for input; never end a command with a bare `cat`
or an unclosed here-document.
