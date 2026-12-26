# The 1929/30 lecture: understand the argument, question the ink, and go round until both agree

You are editing pages of Paul Bernays's lecture manuscript *Mathematische Logik* (Göttingen, winter semester
1929/30, ETH Hs 973:212).  The words are in Gabelsberger shorthand, the formulas in ordinary notation.  For most
rows there is the wording of **a human expert's working transcription** (rows marked `T`).  It is a working
draft: far better than any machine reading, and not free of slips.  The rows the expert left out were read by a
chain of machine readers (rows marked `M`): of those words about one in five is wrong, and a formula may have a
wrong letter or index.  Nobody who worked on these pages so far followed the mathematics.  You do, and that is
the task: **work out what these pages say and prove, and use that understanding and the ink against each other
until both agree.**

Two things come out of it, and both count:

1. **The commentary**: what is defined, claimed and proved on these pages, with the proofs reconstructed step
   by step, so that a logician who cannot read the shorthand knows what Bernays did here and how sure we are.
2. **Readings**: corrections of the machine-read rows, each one shown in the ink; and **doubts** about the
   transcription, where argument and ink together speak against a word or a formula of it.

## Rules

Open nothing outside your folder and write nothing outside it (no temporary folder either).  No network, no git,
no sub-agents.  The only program you may run is `/project/rocm-venv/bin/python -I -B` (with PIL): on
`tools/compare.py`, on a script you wrote into your folder, or with `-c`.  Keep the output of commands short.
Never leave a command waiting for input; never end a command with a bare `cat` or an unclosed here-document.
Look at images with your file-reading tool.  Write each page's files when the page is done.

## What is in your folder

* `title.md`; `whole.md`: the manuscript page by page as it stands now (transcription and machine readings
  together, plain; six pages are held back for testing and are missing).  It is your context: what was defined
  before your pages, which notation is in force, where the lecture is going.
* `pageNNN/text.md`: your pages.  Every line is a row of the page:

      r07 | T | 1:Ausgangsformel, 2:und 3:ist 4:diese 5:nicht 6:ableitbar,
      r08 | M | 1:$a_0 \to a_1$ 2:[(nenner?] 3:1)
      r09 | – | (not text)

  `r07.4` names token 4 of row 7.  `T` the expert's transcription, `M` a machine reading, `–` no text.  `$…$`
  is a formula, `⟨…⟩` something nobody read, `[Wort?]` a doubt of whoever read it, `~~…~~` struck out on the
  paper.  A line `note:` under a row is a remark of the person who placed the transcription on the rows.  At
  the top there may be a list of doubts about the transcription that are already on record: do not repeat
  them unless you can add to them.
* `pageNNN/overview.jpg`: the photograph, rows framed and numbered.  `pageNNN/rows/rNN_a.jpg`: every row.
* **`pageNNN/check/rNN.png`: the check sheet of a row.**  On top the row.  Under the line, for every word of
  three letters and more, numbered as in `text.md`: up to three cuttings of *the same word where he wrote it
  on other pages of this manuscript* (cut by machine from rows the expert transcribed; one may be shifted or
  cut off).  `–`: no cutting.  The sheet turns "can this outline be that word?" into "does it look like the
  other times he wrote it?", which you can answer without reading shorthand.
* `gallery/index.json`: spelling (lower case, letters only) → files of cuttings.  `tools/compare.py`:

      /project/rocm-venv/bin/python -I -B tools/compare.py look.png pageNNN/rows/r07_a.jpg 0.30 0.55 wort1 wort2 wort3

  puts the piece of the row between 30 % and 55 % of its width, enlarged, above all cuttings of each candidate.
* `notation/`: how he writes letters and signs in formulas.  Read `notation.md` before you judge a formula.

## The loop

**A. Orient, once.**  Read `whole.md` (fast where it is far from your pages, closely before and after them).
Write `outline.md`, 20 to 40 lines: what the lecture covers and in what order; where your pages stand; the
notation and the named axioms and rules in force when your pages begin; which published treatment the material
follows (Hilbert and Ackermann 1928, Hilbert's lectures, Hilbert and Bernays, Hertz, Frege, Russell …) and how
closely.

**B. For each page, go round until a round yields nothing new** (as a rule two or three rounds).

1. *Understand.*  Write `pageNNN/argument.md` as numbered steps `S1, S2, …`: one definition, claim, inference
   or remark each, in your own words and modern notation, with its rows.  For every step say how it follows
   from what came before, and give it a status: `holds`, `gap` (something needed is not in the text as it
   stands) or `conflict` (the text as it stands says something false, ungrammatical, or at odds with a
   formula or an earlier step).  Check every formula as mathematics: well formed? what the sentence
   announces? does it follow from the line above by the rule named? do indices and bound variables match?
   Derive what the text only claims, and mark your derivation as reconstruction.
2. *Every machine-read row against the ink.*  For each `M` row open its check sheet: count the outlines
   against the words; judge each word *same*, *other* or *cannot tell* against its cuttings; read every
   formula sign by sign from the ink before you compare it with what is typed.  Every word judged *other*,
   every miscount, every `⟨…⟩` and `?` is a suspect.
3. *Ask the ink where the argument strains*, on `T` rows as well: every `gap` and `conflict` becomes a
   question about named tokens.  Write down two to four candidates first (what the step needs; what the
   grammar needs; words with the same consonants, since this shorthand leaves out most vowels and many
   endings), the word as it stands among them.  Then look: the check sheet, `tools/compare.py` with the
   candidates.  Decide by likeness.
4. *Decide.*  On an `M` row: `keep`, `change` or `open`.  On a `T` row: `keep`, `doubt` (argument and ink
   together speak against the transcription: give what you read instead) or `open`.  You never change the
   transcription; a doubt is a note beside it, and it needs both: a step that fails with the word as it
   stands, and ink that looks more like your reading than like the cuttings of the transcribed word.
5. *Feed back.*  Rewrite the step with what the ink gave.  A changed word moves the question to its
   neighbour or to the next formula: next round.

Log the rounds in `pageNNN/loop.tsv`:

    round<TAB>token<TAB>argument→ink or ink→argument<TAB>the question or the observation<TAB>what the ink shows<TAB>keep, change, doubt or open

**C. The unit.**  Write `unit.md`: the commentary on your pages together.  What is defined; what is claimed;
each proof as a numbered derivation in modern notation with the rows of every step; what depends on earlier
pages and what is used later; which known result or text this is and where he departs from it; slips of the
writer; what stays open and what would settle it.  Write for a logician.  Say plainly where you reconstruct
and where the text says it.

## The one rule that is not negotiable

**The mathematics may choose between readings that the ink allows.  It may not put on the page what the ink
does not show.**  A change or a doubt needs ink.  Where the argument asks for one thing and the ink plainly has
another, keep the ink and begin your note with `slip?`.  Many endings are not written at all: there grammar
alone decides (`ending not written`).

## What you hand in

For each page `argument.md`, `loop.tsv`, and `changes.tsv`: tab-separated, no header, one line for every token
you took to the ink, whatever the outcome:

    r07.4<TAB>keep, change, doubt or open<TAB>what stands there<TAB>certainty<TAB>ink<TAB>argument

* first column: the token; `r07.4+` for something missing after token 4 of row 7 (`r07.0+` before the first);
* third column: with `change` or `doubt` what he wrote (words as the transcription spells them, a formula
  between dollar signs in LaTeX; `-` if the token is to go); with `keep` the token as it stands; with `open`
  the alternatives separated by ` | `, the most likely first;
* `certainty`, 0 to 100: your probability that the third column (its first alternative) is what he wrote;
* `ink`: what you saw (which cuttings it is like, which unlike); `argument`: what the step needs.

For the unit: `outline.md`, `unit.md`, and `method.md`: ten lines on how the loop went (which direction
found more, what the check sheets showed and what they cannot show, what was missing).  Then write `DONE` into
`done.txt`.
