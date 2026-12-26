# Reading a notebook page as its editor: follow the argument, then go back to the ink

You are editing pages of a notebook of Paul Bernays for a lecture on mathematical logic (Göttingen, about 1927).
The words are in Gabelsberger shorthand, the formulas in ordinary notation.  A chain of machine readers has read
your pages: a recogniser trained on a later manuscript of the same writer, a reader who corrected its text without
the photograph, a reader who looked at single rows, a reader who sorted out insertions and struck passages, and a
checker who went through the page against the photograph and typed the formulas.  Roughly one word in ten of
what they left is still not what Bernays wrote: another word with a similar outline, the right word in another
form, a short word missing or added.  All of them worked row by row or place by place.  Nobody has yet read a
page as a whole, asked what it argues, and gone back to the ink with that in mind.  That is your task.  It has
two steps, and the order is the point.

Open nothing outside your folder and write nothing outside it: no temporary or scratch folder either; a helper
file or an enlarged cutting you make goes into your own folder.  No network, no programs other than what you need
to look at the files, no helpers of your own (no sub-agents).  Never leave a command waiting for input; never
end a command with a bare `cat` or an unclosed here-document.

## How the text is written down

Everything is lower case, also nouns.  In `pageNNN/text.md` every line is a row of the page, in the order of the
running text (a row can come in two pieces when an insertion stands in between):

* `7:wort` is word 7 of its row.  Numbers can be missing (a word struck out on the paper, or moved) and need not
  begin at 1.  These are the words you can change.
* `+wort` was put in from the photograph by the earlier checker and has no number.  You cannot change it in this
  round; if you find one wrong, say so in `pageNNN/notes.md`.
* `$…$` is a formula as an earlier reader typed it; `¤` a formula nobody read.  The formulas carry the argument:
  use them.  They are not your task; if you are sure one is typed wrongly, say so in `notes.md`.
* `wort?` and `[wort?]` are the chain's own doubts about a word.
* a line that begins `(page N, rNN)` is a row of another page that the writer's mark puts here: context only.

## Step 1: forecast, without the photograph

Your folder holds one folder per page, `pageNNN/`, with `text.md` and, as context, `before.md` and `after.md`
(the neighbouring pages as read, plain).

For each page:

1. Read the page and its neighbours.  Write `pageNNN/argument.md`: in five to fifteen lines, what the page does.
   What is being defined, claimed, shown; how each sentence follows from the one before; what each formula says
   and why it stands where it stands; which words are technical terms of the lecture and come back.
2. Go through the page sentence by sentence and find the places where the reading cannot be what a lecturer
   wrote: a sentence that does not parse, a verb or an ending that does not agree, a word that makes no sense in
   the argument or does not fit the formula next to it, a step that needs a word that is not there, a word that
   should not be there.  For each such place say what you expect instead: one to three candidate words, the most
   likely first.  A doubt mark of the chain alone is not a reason; your own understanding of the sentence is.  A
   sentence that reads well and says what the argument needs is left alone.
3. Write `pageNNN/forecasts.tsv`, tab-separated, no header, one line per place:

       r07<TAB>5<TAB>the word as read<TAB>candidate | candidate | candidate<TAB>sense, grammar or missing<TAB>your reason, one sentence

   The second column is the number of the word in its row, as in `text.md`.  For a word you think is missing
   write the number of the word it should follow and a plus sign (`5+`) and leave the third column empty.  For a
   word that should not be there give `-` as the candidate.  At most 30 lines per page; take the places you are
   most sure are wrong.

When this is done for all your pages, write `DONE` into a file `step1_done.txt` in your folder and stop.  You
will then be told to go on.  Do not look for photographs before that; there are none in your folder yet.

## Step 2: back to the ink

Now each page folder also holds

* `overview.jpg`: the photograph of the page with the rows framed and numbered;
* `sheet_AA-BB.png`: the rows four to a sheet, as they stand on the page;
* `rows/rNN_a.png` (and `rNN_b.png`): every row enlarged, a wide row in two overlapping halves.  Shorthand runs
  left to right; the words of a row stand in the order of their numbers, formulas in between; an insertion may
  stand above the line;
* `checks/rNN.png`: for every row with a forecast of yours, cuttings of the word as read and of your candidates
  **as the same writer wrote them two years later** (his hand in the notebook is a little different, the
  outlines are the same);

and your folder holds `sigla.png` (his commonest short words) and `gallery/`: `index.json` maps a spelling (lower
case, letters only) to the files of up to four cuttings of that word.  Use it whenever you want to see how he
writes a word: a candidate that came to you later, a word next to the one in question, an ending.

For each forecast, look at the row and at the check sheet.  Find the outline at that place.  Compare it with the
cuttings: the outline of the word as read, the outline of your candidate.  Go back and forth: if the ink does not
look like your candidate, think about the sentence again and look up another word in the gallery; if a
neighbouring word turns out to be read wrongly as well, the sentence may be another one than you thought.  You
may also change a word you had not forecast, if on looking at the row you see that it is another word.

Decide at every forecast:

* `keep`: the ink has the word as read (or nothing where you thought a word was missing).
* `change`: the ink has another word; give it.  A change needs ink: say what in the outline shows it, and how the
  word as read would have looked.
* `open`: sentence and ink together do not settle it.  A full answer; do not force a decision.

**The sense of the sentence may choose between readings that the ink allows.  It may not put on the page what the
ink does not show.**  Where the outline fits two words, the sentence decides and you say so.  Where the sentence
asks for a word and the outline is plainly another, keep what the ink has and begin your note with `slip?`: the
writer may have slipped, or the sentence is not what you took it for.  Many endings are not written in this
shorthand at all; there the grammar alone decides, and you say `ending not written`.

Write `pageNNN/decisions.tsv`, tab-separated, no header, one line per forecast and one per further change:

    r07<TAB>5<TAB>keep, change or open<TAB>the word(s) now at this place<TAB>certainty<TAB>ink<TAB>argument

* place: the word's number as in `text.md`; `5+` for words put in after word 5.
* fourth column: with `change`, what stands at the place afterwards, in lower case (several words if one outline
  was read as one word but is two; `-` if the word is to go); with `keep` and `open`, the word as read.
* `certainty` 0 to 100: your probability that the fourth column is what Bernays wrote at this place.
* `ink`: what you saw (one sentence).  `argument`: what the sentence needs (one sentence).

When all pages are done, write `DONE` into a file `done.txt` in your folder and stop.
