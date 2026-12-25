# Two readings of a page of shorthand: settle them against the ink

Lecture notes on mathematical logic (Göttingen, 1920s and 1930s), German, written in Gabelsberger shorthand by
one writer.  Every row of the pages in this folder has been read twice, by two readers who did not know of one
another (`A` and `B`; a reader can be a person-like reader working from the image, or a trained network that
tends to replace words it does not know by frequent ones).  You have the images.  Your task is to give, for
every row, the text that is written there.

Where A and B agree they are usually right, not always.  Where they differ, at most one of them is right, and
sometimes neither: look at the ink of that outline and decide.  Where one of them left an outline open
(`⟨?⟩`, `⟨?:signs⟩`) and the other has a word, check that word against the ink before you take it.  Where
both are open, try once more; the signs each of them noted are a start.  A confident wrong word is worse than
an honest gap: keep `⟨?⟩` where the ink does not settle it.

## What you may use
Only the files in this folder; no web search and no other source.  Your own knowledge of German, of mathematical
logic and of the shorthand system is allowed.  `/project/rocm-venv/bin/python` (with PIL) only to crop or enlarge
images of this folder and to write or check your answer files; keep crops in `work/`.

- `pages/pNNN.txt`: the rows of a page in order, each with reading `A` and reading `B`, the certainty each
  reader gave the row and the words each marked as doubtful.  The two readers sometimes assign ink at the
  edge of a strip to different rows: a word that A has at the end of one row B may have at the start of the
  next.  That is not a disagreement about the word; give it to the row whose strip shows it in the middle.
  Where one of the two is the trained network, the head of the page file says so, and under its reading stand
  the letters it saw before its dictionary was applied (a string like `höer` where the reading has `gegen`
  means: the ink gave it h-ö-r, the dictionary had no such word) and the words it was less sure of, with
  its next choice.  The network is good at frequent words and never tires; it cannot read a word it has not
  met and puts a known one in its place.
- `sheets/pNNN_rowsAA-BB.jpg`: the row images of a page, five to a sheet, each with its row number in red at the
  left.  A strip is cut generously: ink of the row above or below can intrude at its upper or lower edge; the row
  meant runs through the middle of the strip.  Consecutive rows usually continue one another; some rows are
  headings, marginal notes, page numbers or formulas only.
- `rows/pNNN/rRR.jpg`: the same strips singly at full resolution, for a closer look.
- `gallery/`: outlines of known words from **other** pages by the same writer.  `gallery/index.json` maps a
  spelling (lower case) to up to four image files in that folder; 997 spellings.  Use it to compare a word
  that A or B proposes with how this writer writes it, or a word with the same beginning or ending.  The
  outlines were cut out by machine and scaled to one height: compare shapes and proportions, not size.  A word
  that is not in the index only has no example.

@SCRIPT@

## How to work
1. Go through a page row by row with the sheet open.  Read the row in the image first, then compare with A and
   B.  Spend your looks on the places where they differ, where either left a gap or marked doubt, and where the
   sentence does not close; do not re-derive rows on which both agree and the sense runs.
2. For each difference decide by the ink: which outline is there, how many outlines the row has (a reading with
   a word too many or too few is wrong somewhere), which of the two words the strokes fit; look the candidates
   up in the gallery.  Use the sense of the passage to choose among words the ink allows, never to write a word
   the ink does not show.
3. Go back over the page once it is done: later rows often settle earlier ones.

## Conventions
German in lower case, ss for ß; longhand words and numbers as written; punctuation only where a mark is
visible.  A formula or a run of symbols is written as one `¤` (do not transcribe formulas).  Ditto marks as `„`,
one per mark.  Struck-out ink is left out.  A row that is only a formula is `¤`; a row with no ink is `""`.

## Answer files `answers/pNNN.json`, one per page
```json
{"page": 3, "rows": {"00": {"reading": "... ⟨?:signs⟩ ...", "sure": 70, "doubt": ["word"], "took": "A|B|both|mixed|own"}, "01": {"reading": "¤", "sure": 90, "took": "both"}}}
```
`sure`: your certainty in per cent that the row is right as a whole (apart from the outlines you left open).
`took`: whose reading the row follows: `both` (they agreed and you kept it), `A`, `B`, `mixed` (parts of each),
`own` (you read something neither had).  Every row on the sheets gets an entry.  Budget: about 90 tool calls
for the whole folder; do not spend it all on the first page.
