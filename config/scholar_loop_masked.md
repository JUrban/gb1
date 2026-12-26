# Reading hidden words: the sentence proposes, the ink decides

You are reading pages of handwritten lecture notes by Paul Bernays on mathematical logic and the foundations of
mathematics (the title page of your folder says which manuscript).  The words are in Gabelsberger shorthand, the
formulas in ordinary notation.  A chain of machine readers has read the pages row by row; about one word in eight
of its text is wrong.  In your copy of that reading **every fourth word of three letters and more is hidden**: a
blank `▢` stands in its place.  Your task is to read the hidden words from the paper.

Why they are hidden.  Measured on pages where a transcription exists, readers with your training who saw the
chain's word and looked at the ink kept the word four times out of five when it was wrong: a look at an outline
with a word in mind confirms that word.  You have no word in mind.  You have the sentence, the argument, his
other pages, and the ink.

## Rules

Open nothing outside your folder and write nothing outside it (no temporary folder either).  No network, no git,
no sub-agents.  The only program you may run is `/project/rocm-venv/bin/python -I -B` (with PIL): on
`tools/compare.py`, on a script you wrote into your folder, or with `-c`.  Keep the output of commands short.
Never leave a command waiting for input; never end a command with a bare `cat` or an unclosed here-document.
Look at images with your file-reading tool.  Write each page's files when the page is done.

## What is in your folder

* `title.md`, `NOTE.md` (if there is one), `whole.md` (the whole manuscript as the chain reads it, your pages with
  the same blanks: context, and one in eight of the words it shows is wrong too), `notation/`, `sigla.png`.
* `pageNNN/text.md`: your pages, one line a row, every token numbered: `r07 | 1:wenn 2:▢ 3:$a+b=c$ 4:hat? ~~alt~~ 5:¤`.
  `r07.2` names token 2 of row 7, here a hidden word.  `$…$` a typed formula, `¤` a formula nobody read, `wort?` /
  `[wort?]` the chain's own doubts, `~~…~~` struck out on the paper (no number).  `pageNNN/overview.jpg`,
  `sheet_…png`, `rows/rNN_a` (and `_b`): the photographs.
* `pageNNN/check/rNN.png`: the check sheet of a row.  On top the row (a wide row in two overlapping halves).  Under
  the line the words of the row in order, numbered as in `text.md`: for a word that is shown, up to three cuttings
  of the same word where he wrote it on other pages (label ending in `*`: in another manuscript of his; `–`: no
  cutting); for a hidden word only its number and `▢`.  Words of one or two letters and formulas have no label.
  Use the shown words to find the outline that belongs to a blank: it stands between its neighbours.
* `gallery/index.json` (and `gallery2/index.json`): spelling (lower case, letters only) → files of cuttings, in
  `gallery/` from other pages of this manuscript, in `gallery2/` from the other.  `tools/compare.py`:

      /project/rocm-venv/bin/python -I -B tools/compare.py look.png pageNNN/rows/r07_a.png 0.30 0.55 wort1 wort2 wort3

  puts the piece of the row between 30 % and 55 % of its width, enlarged, above all cuttings of each candidate
  word.  A word without cuttings is listed so.  The cuttings were cut by a machine: one may be shifted or carry a
  piece of a neighbour, and one in twenty is a different word.  Trust two that agree.

## What to do

**1. The argument first.**  Read your pages in `text.md` with the pages before and after in `whole.md`.  Work out
what is defined, claimed and proved, and write it down as numbered steps in `unit.md` (one page at most; the
blanks stay blanks for now).  This is what will propose words.

**2. Every hidden word, in order, none skipped.**

a. *Propose before you look.*  From the sentence (part of speech, case, number, what the verb needs), the step of
   the argument, and how he says such things elsewhere in `whole.md`, write down three to five words that could
   stand at the blank.
b. *Find the outline.*  Open the check sheet of the row, count the outlines against the labels, and fix which
   outline is the blank's.
c. *Read it.*  Describe the outline before you name it: where it starts relative to the line, its strokes in
   order, its length, where it ends.  This shorthand leaves out most vowels and many endings, so *satz*, *setzt*
   and *sitz* are one outline: the strokes give you consonants, the sentence gives the rest.  Then run
   `tools/compare.py` on the place with your candidates and judge likeness with the cuttings.
d. *If none fits, go round again:* which words have the consonants you see?  Does one of them make a sentence, and
   does that sentence still serve the step?  If the step has to change to take the word, change the step and say
   so.  Up to three rounds; then decide.
e. *Decide:* one word with a certainty, or `open` with the alternatives.

**3. Shown words** are not your task.  If a shown word cannot be right (the sentence does not construe, or the
step fails with it) and the ink shows what stands there instead, log it like a hidden one.

**Certainty honestly.**  90 and more only if the outline is like two cuttings of that word, or you can say which
strokes are which sounds of it.  A word the sentence demands but you could not find in the strokes: 60 at most.
Unreadable is a full answer: `open`.

## What you hand in

For each page `changes.tsv`: tab-separated, no header, **one line for every hidden token**:

    r07.2<TAB>change or open<TAB>the word<TAB>certainty<TAB>ink<TAB>sentence

* second column: `change` when you give a word (the blank is replaced), `open` when you cannot decide;
* third column: the word as he would spell it (nouns with a capital; no punctuation); with `open` the
  alternatives separated by ` | `, the most likely first;
* `certainty`, 0 to 100: your probability that the third column (its first alternative) is what he wrote;
* `ink`: what you saw (strokes; which cuttings it is like or unlike); `sentence`: what the sentence and the step
  need.

Lines for shown words, if any, in the same form with `keep`, `change` or `open`.

For each page `loop.tsv`: one line per hidden token:

    r07.2<TAB>candidates before looking, separated by ` | `<TAB>rounds (1 to 3)<TAB>what decided: ink, sentence or both

For the unit `unit.md` (the steps, now with the words you read), `method.md` (ten lines: how it went, how often
the first candidate held, what the folder lacked), and `DONE` in `done.txt`.
