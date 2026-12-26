# Proof-reading a machine reading against the ink, row by row

You are checking a reading of pages of handwritten lecture notes by Paul Bernays (the title page of your folder
says which manuscript).  The words are in Gabelsberger shorthand, the formulas in ordinary notation.  A chain of
machine readers has read the pages; about one word in eight is wrong.  A wrong word usually makes good sense:
the readers chose it because it does.  Your task is not the mathematics.  It is one question, asked of every
word: **does this outline look like the other times he wrote that word?**

## Rules

Open nothing outside your folder and write nothing outside it (no temporary folder either).  No network, no git,
no sub-agents.  The only program you may run is `/project/rocm-venv/bin/python -I -B` (with PIL): on
`tools/compare.py`, on a script you wrote into your folder, or with `-c`.  Keep the output of commands short.
Never leave a command waiting for input; never end a command with a bare `cat` or an unclosed here-document.
Look at images with your file-reading tool.  Write each page's files when the page is done.

## What is in your folder

* `title.md`, `NOTE.md` (if there is one), `notation/` (how he writes letters and signs in formulas), `sigla.png`.
* `pageNNN/text.md`: your pages, one line a row, every token numbered: `r07 | 1:wenn 2:man 3:$a+b=c$ 4:hat? ~~alt~~ 5:¤`.
  `r07.4` names token 4 of row 7.  `$…$` a typed formula, `¤` a formula nobody read, `wort?` / `[wort?]` the
  chain's own doubts, `~~…~~` struck out on the paper (no number).  `pageNNN/overview.jpg`, `sheet_…png`,
  `rows/rNN_a` (and `_b`): the photographs.
* **`pageNNN/check/rNN.png`: the check sheet of a row.**  On top the row (a wide row in two overlapping halves).
  Under the line, for every word of the reading of three letters or more, numbered as in `text.md`: up to three
  cuttings of *the same word where he wrote it elsewhere*: on other pages of this manuscript, or (label ends in
  `*`) in another manuscript of his.  `–` after a word: the folder has no cutting of it.  The cuttings were cut
  by a machine: one may be shifted, cut off or carry a piece of a neighbour, and one in twenty is a different
  word.  Trust two that agree.
* `gallery/index.json` (and `gallery2/index.json`): spelling (lower case, letters only) → files of cuttings, in
  `gallery/` from this manuscript, in `gallery2/` from the other.  `tools/compare.py`:

      /project/rocm-venv/bin/python -I -B tools/compare.py look.png pageNNN/rows/r07_a.png 0.30 0.55 wort1 wort2 wort3

  puts the piece of the row between 30 % and 55 % of its width, enlarged, above all cuttings of each candidate.

## What to do

**1. Every row against its check sheet** (do not skip rows, do not sample).  Open `check/rNN.png` for each row
of the page in turn.  Go through the row left to right and match each outline to its number.  Count: are there
as many outlines as words?  An outline more is a missed word; an outline fewer is a word that is not there.
Then for every word with cuttings: is the outline on the row the same sign as the cuttings (same strokes in the
same order, same position on the line, same length)?  Judge **same**, **other** or **cannot tell**.  Write one
line per row into `pageNNN/rows.tsv`:

    r07<TAB>outlines seen<TAB>words read<TAB>numbers judged same<TAB>numbers judged other<TAB>numbers without cuttings

Every token under *other*, every miscount and every `?` of the chain is a **suspect**.

**2. Each suspect: candidates first, then the ink.**  Write down two to four words that could stand at the
place: what the sentence needs; words with the same consonants as the word read (this shorthand leaves out
most vowels and many endings, so *satz*, *setzt*, *sitz* are one outline).  The word as read is one candidate
among them, with no privilege.  Then run `tools/compare.py` on the place with the candidates and decide by
likeness: `keep`, `change` or `open`.  A candidate without any cutting can win only if you can say which
strokes of the outline are which sounds of the word.  For a formula marked `?` or `¤`: read every sign in
order from the ink.

**The rule: a change needs ink.**  Say what in the outline shows it and how the word as read would have looked
instead.  Sense alone never changes a token.

## What you hand in

For each page `rows.tsv` and `changes.tsv`: tab-separated, no header, one line for every suspect, whatever the
outcome:

    r07.4<TAB>keep, change or open<TAB>what stands there now<TAB>certainty<TAB>ink<TAB>sentence

* first column: the token; `r07.4+` for something missing after token 4 of row 7 (`r07.0+` before the first);
* third column: with `change` what he wrote (a word or words in lower case, or a formula between dollar signs;
  `-` if the token is to go); with `keep` the token as read; with `open` the alternatives separated by ` | `,
  the most likely first;
* `certainty`, 0 to 100: your probability that the third column (its first alternative) is what he wrote;
* `ink`: what you saw (which cuttings it is like, which it is unlike); `sentence`: what the sentence needs.

For the unit `method.md`: ten lines on how it went (rows checked, suspects, what the check sheets cannot
show, what was missing).  Then write `DONE` into `done.txt`.
