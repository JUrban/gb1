# Compare shapes in photographs of shorthand

You are given photographs of single rows of a handwritten notebook: German shorthand (Gabelsberger system),
with some formulas in ordinary notation.  You need not be able to read the shorthand and nobody has told you
what the rows say: the questions are about the shapes of the strokes.  Answer from what you see.

## Rules

Open nothing outside your folder and write nothing outside it (no temporary folder either).  Edit none of the
files you were given.  No network, no git, no sub-agents.  Look at the images with your file-reading tool; you
may run `/project/rocm-venv/bin/python -I -B -c "..."` only to cut out or enlarge a part of an image of your
folder into a new file of your folder.  Never leave a command waiting for input; never end a command with a
bare `cat` or an unclosed here-document.

## How a row is shown

Every image shows one row at twice its size.  A long row is cut into pieces that stand under one another, the
left end of the row on top; neighbouring pieces repeat a little of each other.  The red numbers above every
piece are positions along the row.  Give every position by these numbers, as `from-to`.  A strip also shows
parts of the rows above and below it; what is written there counts as well.

An *outline* is the strokes of one word: usually written in one movement, sometimes with a small detached sign
(a dot, a tick, a short stroke) that belongs to it.

## Part 1: tasks `t01`, `t02`, ...

`tNN_target.png` shows a part of one row.  A red bracket above it marks one outline: the target.
`tNN_A.png`, `tNN_B.png`, `tNN_C.png` are three other rows.

Look in A, B and C for outlines that are

* the `same sign` as the target: the same strokes in the same order, as a fast hand writes the same word
  again (size, slant and the last stroke may vary a little); or
* of the `same beginning`: the first strokes are those of the target, and the outline goes on differently.
  A small detached sign directly before an outline is part of its beginning.

A row can hold none, one or several.  **In some tasks no row holds any: `none` is then the right answer**, and
a resemblance in one stroke is not a match.

Hand in `answers.tsv`, tab-separated, no header, at least one line for every row of every task:

    task<TAB>row (A; B; C)<TAB>from-to of the outline, or `none`<TAB>same sign; same beginning<TAB>is there a small detached sign directly before it (yes: what; no)<TAB>certainty 0-100<TAB>which strokes agree and which differ, in a few words

and `best.tsv`, one line for every task:

    task<TAB>the one outline of A, B, C that is closest to the target, as `B 1040-1180`, or `none`<TAB>same sign; same beginning; none<TAB>certainty 0-100<TAB>is there a small detached sign directly before the TARGET (yes: what; no)

## Part 2: rows `s01`, `s02`, ...

`sNN.png` shows one row.  List every sign in it that is written in ordinary notation and not in shorthand:
Latin letters (capital or small), Greek letters, digits, brackets, arrows and other formula signs.  Hand in
`signs.tsv`, one line for every such sign, from left to right (a row without any: one line `sNN<TAB>none`):

    row<TAB>the sign as you would type it<TAB>from-to<TAB>what stands directly after it (a shorthand outline; another such sign: which; punctuation; nothing)<TAB>certainty 0-100

## Last

`done.txt` with one line: how many tasks have `none` as their best answer.
