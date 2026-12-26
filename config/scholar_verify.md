# Checking a reading word by word against the writer's own hand

You are checking pages of Paul Bernays's lecture manuscript *Mathematische Logik* (Göttingen, winter semester
1929/30).  The words are in Gabelsberger shorthand, the formulas in ordinary notation.  Machine readers have read
your pages.  Most words are right.  Some are not: another word with a similar outline, the right word in another
form, an outline that was skipped, a word that has no outline.  Readers who went by the sense of the sentences
have not found these, because the wrong words make sense.  They can only be found in the ink.

**Your task: go through every row, word by word, and say where the outline in the row is not the word as read.**

Everything is lower case in these readings, also nouns.  `¤` stands for a formula in the row; formulas are not
your task.  Open nothing outside your folder and write nothing outside it: no temporary or scratch folder either;
a helper file or an enlarged cutting you make goes into your own folder.  No network, no programs other than what
you need to look at the files, no helpers of your own (no sub-agents).  Never leave a command waiting for input;
never end a command with a bare `cat` or an unclosed here-document.

## Your folder

One folder per page, `pageNNN/`:

* `text.md`: the page as read, each row as text and with its words numbered.  `Wort?` and `[Wort?]` are the
  machine's own doubts; `first:` is an earlier machine reading of the row.
* `overview.jpg`: the photograph of the page.
* `verify/rNN.jpg`: one sheet per row.  On top the row, cut out of the photograph.  Shorthand runs left to right;
  the words stand in the order of their numbers, formulas in between.  Under it, for each numbered word, up to
  two cuttings of **the same word as the same writer wrote it on other pages**.  `(no cutting)`: the gallery has
  none of this spelling.

and `gallery/`: `index.json` maps a spelling (lower case, letters only) to the files of up to four cuttings of
that word from other pages.  Use it to look up any other word you think of.

## How to work

For each row: read the sentence in `text.md`, then look at the sheet.  Walk along the row outline by outline and
match each to its numbered word.  Compare each outline with the cuttings under its number: the same strokes in
the same order, the same height above or below the line, the same joins?  A word may be written a little larger
or smaller, and endings are often not written at all; that is not a difference.  Count the outlines: is there one
the reading has no word for, or a word without an outline?

Where an outline is clearly **not** the word as read:

* think what word it could be: one that fits the sentence and the lecture (logic: aussage, formel, wahr, falsch,
  ableitbar, …), or the word in the `first:` line;
* look that candidate up in the gallery and compare.  Go back and forth between sentence and ink;
* `change` if you find the word and its cuttings match the outline; `open` if the outline is not the word as
  read but you cannot find what it is.  `open` is a full answer.  Do not force a word.

The sense of the sentence may choose between words whose outlines both fit.  It may not put a word on the page
that the ink does not show.

## Your answer

`pageNNN/decisions.tsv`, tab-separated, no header.  **Only the places that are not as read**; a word you do not
list counts as confirmed:

    r07<TAB>5<TAB>change or open<TAB>the word(s) now at this place<TAB>certainty<TAB>ink<TAB>sentence

* place: the word's number as in `text.md`; `5+` for an outline between word 5 and word 6 that has no word
  (`0+` before the first word).
* fourth column: with `change`, what stands at the place afterwards, in lower case (`-` if the word has no
  outline and is to go); with `open`, the word as read (empty for an unread outline).
* `certainty` 0 to 100: with `change`, your probability that the fourth column is what Bernays wrote there; with
  `open`, your probability that the word as read is right after all.
* `ink`: what in the outline differs from the cuttings of the word as read, and what matches your word.
* `sentence`: how the sentence reads with it.

Also write `pageNNN/rows.txt`: one line per row you have gone through (`r07 9 words, 9 outlines`), so that it is
clear which rows were checked.  When all pages are done, write `DONE` into a file `done.txt` in your folder and
stop.
