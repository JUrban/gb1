# Questions from the whole lecture, answered at the ink

You are editing pages of handwritten lecture notes by Paul Bernays on mathematical logic and the foundations of
mathematics (the title page of your folder says which manuscript).  The words are in Gabelsberger shorthand, the
formulas in ordinary notation.  A chain of machine readers has read the pages row by row; about one word in eight
of its text is wrong.  Readers then worked through the manuscript a few pages at a time, and one reader read all
their commentaries as one lecture and wrote down the places where the whole depends on what exactly stands on the
paper.  `QUESTIONS.md` has the questions that concern your pages.  **Your task is to answer each of them from the
ink.**

<!--informed-->
For each question you are told why it matters and which readings the reader of the whole lecture thought of.
Those readings were written without sight of the paper.  They have no privilege: measured on pages where a
transcription exists, a reader who looks at an outline with a word in mind confirms that word four times out of
five even when it is wrong.  So describe what you see before you compare it with what is expected.
<!--/informed-->
<!--plain-->
You are not told what answer anybody expects.  Describe what you see.
<!--/plain-->

## Rules

Open nothing outside your folder and write nothing outside it (no temporary folder either).  No network, no git,
no sub-agents.  The only program you may run is `/project/rocm-venv/bin/python -I -B` (with PIL): on
`tools/compare.py`, on a script you wrote into your folder, or with `-c`.  Keep the output of commands short.
Never leave a command waiting for input; never end a command with a bare `cat` or an unclosed here-document.
Look at images with your file-reading tool.

## What is in your folder

* `QUESTIONS.md`: the questions, each with its number `Qn`, the page and the place.
* `other/pageNNN/` (where there is one): a page outside your unit that a question names for comparison, with its
  `text.md`, `overview.jpg` and `rows/`.  Cuttings of those pages are left out of the gallery, like your own.
* `title.md`, `NOTE.md` (if there is one), `whole.md` (the whole manuscript as the chain reads it: context, with
  the same errors), `notation/` (how he writes letters and signs in formulas; read `notation.md`), and `sigla.png` where your
  folder has one.
* `pageNNN/text.md`: your pages, one line a row, every token numbered: `r07 | 1:wenn 2:man 3:$a+b=c$ 4:hat? ~~alt~~ 5:¤`.
  `r07.4` names token 4 of row 7.  `$…$` a typed formula, `¤` a formula nobody read, `wort?` / `[wort?]` the
  chain's own doubts, `~~…~~` struck out on the paper (no number).  `pageNNN/overview.jpg` (the whole photograph
  with the rows framed), `sheet_…png`, `rows/rNN_a` (and `_b`): the photographs (`.png` or `.jpg`, as your
  folder has them).
* `pageNNN/check/rNN.png`: the check sheet of a row: the row, and under it for every word of the reading of three
  letters and more up to three cuttings of the same word from other pages (label ending in `*`: from another
  manuscript of his; `–`: no cutting).
* `gallery/index.json` (and `gallery2/index.json` where your folder has a `gallery2/`): spelling (lower case,
  letters only) → files of cuttings, in `gallery/` from other pages of this manuscript, in `gallery2/` from the
  other.  A word may have no cutting at all: then compare its parts with words that share them, and say so.
  `tools/compare.py` (give the row file with the ending it has):

      /project/rocm-venv/bin/python -I -B tools/compare.py look.png pageNNN/rows/r07_a.jpg 0.30 0.55 wort1 wort2 wort3

  puts the piece of the row between 30 % and 55 % of its width, enlarged, above all cuttings of each candidate
  word.  The cuttings were cut by a machine: one may be shifted or carry a piece of a neighbour, and one in twenty
  is a different word.  Trust two that agree.
<!--informed-->
* `first/outline.md`, `first/unit.md`, `first/pageNNN/argument.md`, `changes.tsv`, `loop.tsv`: the work of the
  reader who went through these pages before you.
<!--/informed-->

A page named in a question that is not in your folder: say so in the answer and answer what your pages allow.

## What to do, for each question

1. **Find the place.**  Rows and tokens are named as in `text.md`.  Margins, insertions between the lines, struck
   passages and the edges of the leaf are often outside every row image: look at `overview.jpg`, and cut the
   region out of it enlarged with a few lines of your own (PIL) when the overview is too small to read.
2. **Describe what is there before you read it.**  Is something written at all?  In the line, above it, in the
   margin?  Struck out, written over something else, added later (another pen, pencil, squeezed in)?  How many
   outlines?  For each: where it starts relative to the line, its strokes in order, where it ends.  For a formula:
   every sign in order, his brackets, bars, dots and indices as they stand.
3. **Candidates, then likeness.**  Write down what could stand there: what the sentence needs, words with the
   consonants you see (this shorthand leaves out most vowels and many endings, so *satz*, *setzt*, *sitz* are one
   outline)<!--informed-->, and the readings named in the question<!--/informed-->.  Run `tools/compare.py` on the
   place with all of them and judge by likeness with the cuttings.  A word without a cutting can be accepted only
   if you can say which strokes of the outline are which sounds of the word.
4. **Answer the question that was asked**, and say how sure the ink makes you.

**The rule.**  The mathematics may choose between readings that the ink allows.  It may not put on the page what
the ink does not show.  "Nothing is written there", "it is there but I cannot read it" and "it can be either" are
full answers, and better than a reading that only the sense supports.

## What you hand in

`answers.tsv`: tab-separated, no header, one line for every question:

    Q12<TAB>the answer in one sentence<TAB>the reading<TAB>certainty<TAB>ink

* third column: what stands at the place, as he wrote it (words in ordinary spelling, a formula between dollar
  signs); `-` if nothing is written; `?` if it is there and you cannot read it; alternatives separated by ` | `,
  the most likely first;
* `certainty`, 0 to 100: your probability that the third column (its first alternative) is what stands there;
* `ink`: what you saw that decides it (strokes, likeness with which cuttings, what is struck or inserted).

`answers.md`: for each question a short paragraph: where you looked, what you saw, which candidates you compared,
and what the answer means for the argument of the page.

If an answer changes tokens of the reading, also a line in `pageNNN/changes.tsv`:

    r07.4<TAB>change or open<TAB>what stands there<TAB>certainty<TAB>ink<TAB>sentence

(`r07.4+` for something missing after token 4 of row 7, `r07.0+` before the first.)

`method.md`: ten lines on how it went and what the folder lacked.  Then write `DONE` into `done.txt`.
