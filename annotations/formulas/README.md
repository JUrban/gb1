# Formula transcriptions made from the images (not from the expert transcription)

One file per page, `pNNN.tsv`, tab-separated, one row per segmented manuscript line
(line numbers as in `data/lines/pNNN.json` / the overlay `edition/facsimile/pNNN_lines.jpg`):

    line  kind  content  conf  note

* `kind`: `S` shorthand only, `F` formula(s)/symbols only, `M` shorthand mixed with formulas,
  `X` not text (page number, rule, bleed-through, stray mark).
* `content`: the line from left to right.  Shorthand words are NOT read here: every stretch
  of shorthand is written as `~` (one `~` per stretch, however many words).  Everything in
  ordinary mathematical notation or longhand (formulas, single letters, numerals, Roman
  numerals, longhand words) is transcribed, each formula as `$…$` in LaTeX.
* `conf`: H (every symbol clear), M (one or two symbols doubtful), L (largely guessed -
  describe in the note), per line.
* `note`: doubts (`second letter could be B or R`), struck-out parts, layout (proof figure,
  brace, arrow), bleed-through.

LaTeX conventions (those of the expert transcription `PB-MathLog27-30.tex`):
`\seq` implication arrow (→), `\&` conjunction, `\lor` disjunction, `\sim` equivalence,
`\overline{A}` negation bar, `(x)` universal and `(Ex)` existential quantifier,
`\frA \frB …` German (Fraktur) capitals, `\Phi \Psi \varphi` Greek, `\neq`, `\dots`,
`\varepsilon` for the membership sign.  A struck-out formula: `\cancel{…}`.
A proof figure (premises above a horizontal line, conclusion below) is written
`\frac{premise_1 \quad premise_2}{conclusion}`.  Do not "correct" what Bernays wrote.
