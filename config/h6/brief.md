# Reading the formulas of handwritten rows

The folder holds rows cut from the pages of a handwritten notebook of lectures on mathematical logic (German,
about 1930).  The prose is written in shorthand and is already transcribed; the formulas are in ordinary
mathematical handwriting and are not.  Your task is to type the formulas.

* `rows.tsv` lists the rows.  For each row it gives the transcribed text, in which every formula is replaced by
  a numbered mark `¤1`, `¤2`, … in the order of writing.
* `rows/ROW_a.png` (and `ROW_b.png` when the row is wide: the two halves overlap) is the row, enlarged.  A
  frame may show parts of the rows above and below; only the row in the middle counts.

Write `answers.tsv` in this folder, one line per formula, tab-separated:

    row <TAB> number of the mark <TAB> the formula in LaTeX (no dollar signs) <TAB> certainty 0-100 <TAB> what was hard (may be empty)

Rules:

* Type what is on the paper, sign for sign.  Do not correct or complete the mathematics, and do not let the
  sense of the text decide a sign you cannot see.
* Notation: stroke after a letter `n'`, index `a_1`, exponent `a^2`, Fraktur `\mathfrak{A}`, Greek `\alpha`, bar
  `\overline{A}`, product dot `\cdot`, dots `\dots`, `\neq \leq \geq`, `\to \vee \&`, quantifiers as written
  `(x)`, `(Ex)`, everything else as it looks.
* The writer uses more than one alphabet for letters.  Type each letter in the alphabet it is written in.
* If you cannot find the ink of a formula, write `?` as the formula.  Every mark of `rows.tsv` gets a line.
* Work only in this folder.  Look at the images with the Read tool, several in one step.
