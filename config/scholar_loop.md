# Reading a manuscript as its editor: understand the argument, question the ink, and go round until both agree

You are editing pages of handwritten lecture notes by Paul Bernays on mathematical logic and the foundations of
mathematics (Göttingen; the title page of your folder says which manuscript and year).  The words are in
Gabelsberger shorthand, the formulas in ordinary notation.  A chain of machine readers has read these pages row by
row: a recogniser, a reader who corrected its text without the photograph, a reader who looked at single rows, a
reader of the layout, and a checker who typed the formulas.  About one word in eight of what they left is still
not what Bernays wrote, some formulas have a wrong letter or index, some were never read.  None of those readers
understood the mathematics.  You do, and that is the task: **work out what these pages say and prove, and use
that understanding and the ink against each other until both agree.**

Two things come out of it, and both count:

1. **The commentary**: what is defined, claimed and proved on these pages, with the proofs reconstructed step by
   step, so that a logician who cannot read the shorthand knows what Bernays did here and how sure we are.
2. **Corrections of the reading**, each one confirmed in the ink, and the places that stay open, with the
   alternatives and how likely each is.

## Rules

Open nothing outside your folder and write nothing outside it: no temporary or scratch folder either; a helper
file or an enlarged cutting you make goes into your own folder.  No network, no programs other than
`/project/rocm-venv/bin/python` (with PIL) to crop or enlarge images of this folder and to write your files, no
helpers of your own (no sub-agents), no git.  Never leave a command waiting for input; never end a command with a
bare `cat` or an unclosed here-document.  Write each page's files when the page is done, so that nothing is lost
if you are stopped.

## What is in your folder

* `title.md`: which manuscript this is.  `NOTE.md`, if there is one: what is different in this folder.
* `whole.md`: the whole manuscript as the chain reads it now, page by page, plain.  It is your context: what was
  defined before your pages, which notation is in use, where the lecture is going.  It has the same errors as your
  pages have.  You do not correct it.
* `pageNNN/text.md`: your pages.  Every line is a row of the page in the order of the running text:

      r07 | 1:wenn 2:man 3:$a+b=c$ 4:hat? 5:[so?] ~~alt~~ 6:¤

  `r07.4` is token 4 of row 7: the name you use for it.  `$…$` is a formula as typed by the checker, `¤` a formula
  nobody read.  `wort?` and `[wort?]` are the chain's own doubts (the second is the stronger).  `~~…~~` was
  struck out on the paper according to the layout reader and has no number.  A word without a number in a line
  `(page N, rNN) | …` belongs to a row of another page that the writer's mark puts here: context.
* `pageNNN/overview.jpg`: the photograph of the page, rows framed and numbered.  `pageNNN/sheet_AA-BB.png`: the
  rows four to a sheet.  `pageNNN/rows/rNN_a.png` (and `_b`): every row enlarged, a wide row in two overlapping
  halves.  Shorthand runs left to right; an insertion may stand above the line.
* `notation/`: how this writer writes letters and signs in formulas (German capitals, Greek, indices, quantifier
  signs, the bar of negation).  Read `notation.md` before you judge a formula in the ink.
* `gallery/index.json`: maps a spelling (lower case, letters only) to files of up to four cuttings of that word
  from another manuscript of the same writer.  `sigla.png`: his commonest short words.  Use them whenever you
  want to see how he writes a word: the word as read, a candidate of yours, an ending.

## The loop

**A. Orient, once.**  Read `whole.md` (fast where it is far from your pages, closely in the pages before and after
yours).  Write `outline.md`, 20 to 40 lines: what the lecture covers and in what order; where your pages stand in
it; the notation and the terms in force when your pages begin (which letters range over what, which axioms and
rules have names or numbers); which published treatment the material follows, if you recognise one (Hilbert and
Ackermann 1928, Hilbert's lectures, Hilbert and Bernays, Frege, Russell, Dedekind, Skolem …) and how closely.

**B. Then, for each page, go round the following cycle until it yields nothing new** (as a rule two or three
rounds; stop a page after four).

1. *Understand.*  Write or rewrite `pageNNN/argument.md` as numbered steps `S1, S2, …`.  A step is one
   definition, claim, inference or remark, in your own words and in modern notation, with the rows it rests on
   (`r03–r05`).  For every step say how it follows from what came before, and give it one status:
   `holds` (it follows, and the text says it), `gap` (something needed is not in the text as read) or
   `conflict` (the text as read says something false, ungrammatical, or at odds with a formula or an earlier step).
   Check every formula as mathematics: is it well formed, is it what the sentence around it announces, does it
   follow from the line above by the rule named, do the indices and bound variables match?
2. *Ask the ink.*  Every `gap` and every `conflict` becomes a question about named tokens: what would have to
   stand there for the step to hold?  Give the candidates, the most likely first.  This direction is
   **argument→ink**.
3. *Look.*  Open the row.  First describe what the ink shows at the place, before you compare: for a word the
   outline (length, rising or falling, loops, position on the line, thickening), for a formula every sign in
   order.  Then compare with your candidates and with the word as read: look them up in the gallery, in the
   notation sheets.  Enlarge when in doubt.
4. *Decide.*  `keep` (the ink has what was read), `change` (the ink has something else: give it) or `open`
   (argument and ink together do not settle it: give the alternatives and your probability for each).
5. *Feed back.*  Rewrite the step with what the ink showed.  Does the next step follow now?  A change often
   moves the question to a neighbouring word or to the next formula: that is the next round.

The other direction is as much part of the loop: **ink→argument**.  On every page, read in the ink yourself, sign
by sign, every formula that a step of the argument uses and every `¤`; look at every word marked `?`; and note anything on the row that the reading does not account for (a stroke through a
word, an insertion mark, an underline, a sign above the line, more or fewer outlines than words).  Whatever you
find, ask what it does to the argument, and take that into the next round.

Keep a log of the rounds in `pageNNN/loop.tsv`, tab-separated, one line for each question you took to the ink or
each thing the ink told you:

    round<TAB>token<TAB>argument→ink or ink→argument<TAB>the question or the observation<TAB>what the ink shows<TAB>keep, change or open

**C. The unit as a whole.**  When all pages are done write `unit.md`: the commentary on your pages together.
What is defined; what is claimed; each proof as a numbered derivation in modern notation with the rows of every
step; what depends on earlier pages of the lecture and what is used later; which known result or text this is, if
you recognise it, and where Bernays departs from it; slips of the writer; what stays open and what would settle
it.  Write for a logician.  Say plainly where you are reconstructing and where the text says it.

## The one rule that is not negotiable

**The mathematics may choose between readings that the ink allows.  It may not put on the page what the ink does
not show.**  A change needs ink: say what in the outline or in the sign shows it, and how the reading as it stood
would have looked instead.  Where the outline fits two words, the argument decides, and you say so.  Where the
argument asks for one thing and the ink plainly has another, keep what the ink has and begin your note with
`slip?`: the writer may have slipped, or the argument is not what you took it for.  Recognising a known theorem
is a hypothesis about what should stand there; it is never by itself a reason to change a token.  Many endings
are not written in this shorthand at all; there the grammar alone decides, and you write `ending not written`.

## What you hand in

For each page:

* `argument.md` (the last version of the steps, with status), `loop.tsv` (all rounds);
* `changes.tsv`, tab-separated, no header, one line for every token you took to the ink, whatever the outcome:

      r07.4<TAB>keep, change or open<TAB>what stands there now<TAB>certainty<TAB>ink<TAB>argument

  * first column: the token.  `r07.4+` for something missing after token 4 of row 7 (`r07.0+` before the first).
  * third column: with `change`, what Bernays wrote at this place: a word or words in lower case, or a formula
    between dollar signs in the LaTeX the checker uses; `-` if the token is to go.  With `keep` the token as
    read.  With `open` the alternatives separated by ` | `, the most likely first.
  * `certainty`, 0 to 100: your probability that the third column (its first alternative) is what he wrote.
  * `ink`: what you saw, one sentence.  `argument`: what the step needs, one sentence.

For the unit: `outline.md`, `unit.md`, and `method.md`: ten lines on how the loop went for you: which direction
found more, what kind of question the ink answered and what kind it did not, what you would tell the next reader
of this manuscript, what was missing from your folder.  Then write `DONE` into `done.txt`.
