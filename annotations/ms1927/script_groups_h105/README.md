# The script of one capital, asked with no typing in front of the reader (H105)

**Shown no typing, the reader puts the six disputed formulas with the German capital (5 `german`, 1
`cannot tell`, 0 `latin`) and, unasked, sets four of them apart as capitals written over an earlier Latin
one.  By the registered rule the rows stay as they are; a reader of the other make gets the same cuttings
next (H106).**

The question came from [H103](../arbiter_ink_h103/README.md): one name of three letters on six rows of one
page, German by the collator and by the first reader of the ink, Latin by the second typist, by the second
reader of the ink and by the notebook's usage elsewhere.  A reader who is shown two typings tends to find
its own make's.  Here the reader (`claude-opus-5-6`, one sitting) saw 25 cuttings of formulas and nothing
typed: the 6 asked; 6 in which both typists have the name in Latin letters; 5 that begin with the capital
as a single Latin letter and 6 with it as a single German letter, typed alike by both; 2 of the asked a
second time under another number.  It first sorted all items by the shape of the capital, then opened
four labelled examples and named the script of each item.  The design follows the other worker's note
125.  Program `scripts/ms1927/script_groups.py`; notebook entries "H105".

| file | what |
|---|---|
| `items.tsv` | the 25 items: kind, what is known, page and row |
| `groups.tsv` | the reader's groups by shape, written before it saw the examples |
| `answers.tsv` | the script it named for each item, certainty, a few words |
| `TASK.md`, `examples.md` | what the reader was given (the pictures stay on the host) |
| `score.json` | the counts |

| items | known | answered as known |
|---|---|---|
| the name in Latin letters by both typists | 6 | 5 (one put with the German shape, certainty 95; a formula on another page) |
| a single Latin capital | 5 | 5 |
| a single German capital | 6 | 6 |
| repeats | 2 | 2 answered like the first showing |

Gate met (needed 5, 4, 5 and both repeats).  **The six asked: `german` 5 (certainty 95 at one, 72 at
four), `cannot tell` 1 (35).**

**Read with care.**

* The reader made three groups before it saw an example: the Latin shape (10 items), the German shape (9)
  and **capitals corrected by overwriting (6 items: 4 of the asked and both repeats, no known item)**.  Its
  account: a German shape written over a Latin-shaped one.  The task had not asked about corrections.
* If so, the dispute had a cause in the ink: the writer wrote the name in Latin letters as everywhere
  else and corrected it to German on these rows; one typist typed the correction and the other what lies
  under it, and each reader of the ink, shown both typings, found one layer.  That is one reader's
  observation so far.
* `german` here means the shape of the known German capital; no agreed German form of the whole name
  exists in the notebook to compare with.  "Known" is by two typists' agreement, not by a third look.
* One known Latin name on another page was put with the German shape at certainty 95.  Either a miss of
  this reader or a second place where the two typists both typed the under-layer; not followed up yet.

**In the edition:** nothing changes by this round (rule 3: the collator's letters stay printed, marked
doubtful).

**Cost.**  94,075 tokens of Opus for 25 items, 30.5 megapixels; stated beforehand: about 115,000.
