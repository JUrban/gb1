# Two readings of one place: which does the ink show?

You are looking at single places in handwritten lecture notes by Paul Bernays.  The words are in Gabelsberger
shorthand, the formulas in ordinary notation.  For each place two readers disagree, and you are given both
readings, **A** and **B**, in an order chosen by a coin.  Sometimes one of them is certainly right and the other a
plausible mistake; sometimes nobody knows.  Both readings were made by readers who found them to make sense, so
**sense decides nothing here**.  Your one question for every item: *which of the two does the ink show?*

## Rules

Open nothing outside your folder and write nothing outside it (no temporary folder either).  No network, no git,
no sub-agents.  The only program you may run is `/project/rocm-venv/bin/python -I -B` (with PIL): on
`tools/compare.py`, on a script you wrote into your folder, or with `-c`.  Keep the output of
commands short.  Never leave a command waiting for input; never end a command with a bare `cat` or an unclosed
here-document.  Look at images with your file-reading tool.

## What is in your folder

* `items.tsv`: one line an item: `item<TAB>kind<TAB>A<TAB>B<TAB>the row as read, the place marked ⟦?⟧`.
  The row is given so that you can find the place by its neighbours; it may contain other errors.
  Kinds: `word` (A and B are two words for one outline); `missing` (one of A and B is `–`: nothing stands at the
  mark; the other says a word or a formula stands there that the row as read leaves out); `formula` (A and B are
  two typings of the formula at the mark, between dollar signs).
* `items/iNNNN.png`: the picture of the item.  On top the row of the photograph (a wide row in two overlapping
  halves).  Under the line, for a `word` or `missing` item, a line for A and a line for B with cuttings of that
  word from *other* pages, where the folder has any (none: no cutting exists; that says nothing against the
  word).  The cuttings were cut by a machine: one may be shifted or carry a piece of a neighbour, and one in
  twenty is a different word.  Trust two that agree.
* `items/iNNNN_a.png` (and `iNNNN_b.png` for a wide row): the pieces of the row by themselves, for enlarging.
* `gallery/index.json`: spelling (lower case, letters only) → files of cuttings in `gallery/`, from pages that an
  expert has read (the pages of your items are left out).  `tools/compare.py`:

      /project/rocm-venv/bin/python -I -B tools/compare.py look.png items/i0123_a.png 0.30 0.55 wort1 wort2 wort3

  puts the piece of the row between 30 % and 55 % of its width, enlarged, above the cuttings of each word you
  name.  Use it where A or B has no cutting of its own: look up words that share a part with it (the same
  beginning, the same ending) with a line of Python on the index.
* `notation/`: how he writes letters and signs in formulas (`notation.md` and two pictures).  Read it before the
  first formula item.

## What to do, for each item in order

1. Find the place: count the outlines of the row against the words of the row as read, and fix which outline (or
   which gap, for `missing`) is the place.  If the count does not come out, say so.
2. Describe the outline before you compare: where it starts relative to the line, its strokes in order, its
   length, where it ends.  This shorthand leaves out most vowels and many endings.
3. Compare with the cuttings of A and of B: same strokes in the same order, same position on the line, same
   length?  Where a word has no cutting, ask which strokes of the outline would be which sounds of that word.
   Enlarge the place when the picture is too small.  Where A and B differ only in an ending, look at how he
   writes each ending in two or three other words, and whether the outline has such a stroke at its end; this
   shorthand often writes no ending at all, and then the answer is `cannot tell`.
4. For a formula: read the signs at the place one by one from the ink (letters, indices, bars, brackets, dots),
   then see which typing has them.  For `missing`: is there ink at the mark that the row as read does not
   account for, and can it be what the other reading says?
5. Answer `A`, `B`, `neither` (the ink shows something else: say what) or `cannot tell`.

Do not ask which reading makes the better sentence.  If you notice that you prefer one for its sense, look again.

## What you hand in

`answers.tsv`: tab-separated, no header, one line for every item of `items.tsv`, in its order:

    i0123<TAB>A, B, neither or cannot tell<TAB>certainty<TAB>ink

* `certainty`, 0 to 100: your probability that the answer in the second column is right;
* `ink`: what you saw that decides it (which strokes; like which cuttings and unlike which).

Then `method.md` (five lines: how it went, what kind of item was hard, what the folder lacked) and `DONE` in
`done.txt`.
