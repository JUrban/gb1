# Two typed formulas at one place of the 1927 notebook, before a reader who has the argument and the photograph (H99)

> **Checked on 28 Dec 2026 by a reader of the other make** (`claude-sonnet-5-6`, [H103](../arbiter_ink_h103/README.md)): of the 18 places this round decided, 10 confirmed, 2 left undecided by that reader, **6 taken back: the one name on six rows, whose alphabet is open again**.  The numbers below are the round's own; what the edition prints today is the round's outcome without the places taken back.

**Applied.  By the rule fixed beforehand the reader counts: 12 long formulas are now printed plain (the
reader found the first reading in the ink with certainty 80 or more), 6 print the second reading, as
doubtful, and 11 stay as they were.**

Where the collator and the second formula reader typed different formulas at one place, each formula has
one reader of the ink behind it.  A reader of the argument without pictures could only rank them (H92:
63 for the collator, 1 for the second reader, 63 undecided), and a blind third typing agreed with the
printed formula at 10 of 34 (H94).  This round puts the two halves together: one reader
(`claude-opus-5-6`, two sittings one after the other) had the typed pages, both typings as `A` and `B` in
an order drawn at random and in one uniform typing, and enlarged photographs of every place.  The brief
(`TASK.md`) fixes the order of work: read the page; find where exactly the two differ and which stroke
would tell them apart; look at that spot, first whether ink stands there and whose it is; go back and
forth.  `A` or `B` means "I saw it"; `either` that the photograph does not decide; `neither` that the ink
has another formula, typed by the reader.  Asked: the 29 long formulas whose typings differ in a sign (23)
or in the alphabet of one name (6 rows of one page) and that nothing had settled.  The 28 that differ in
where the formula ends were not asked.  Program `scripts/ms1927/arbiter.py` (`--ink`), notebook entries
"H99".

| file | what |
|---|---|
| `places.tsv` | the 49 places: the 29 asked and 20 hidden controls, with both candidates and, for controls, the true one |
| `opus_1/pages.md`, `opus_2/pages.md`, `TASK.md` | the text the reader had (10 and 9 pages); the 58 pictures stay on the host |
| `opus_1/answers.tsv`, `opus_2/answers.tsv` | the answers as handed in, with what the reader saw |
| `outcome.json` | for each place the two readings, the answer and what follows |
| `check.json` | the formula score over the blocks with a held-back transcription, before and after, in sums |
| `PROVENANCE.json` | model, cost, chain, departures, hashes |

**Hidden controls** (formulas two readers typed alike, beside a wrong one; the reader cannot tell them
from the work).

| control | places | chose one | the true one | |
|---|---|---|---|---|
| one or two real changes of up to three signs | 8 | 7 | 7 | at one it said `neither` (below) |
| a run added or dropped at an end | 2 | 2 | 2 | |
| another formula of the page | 3 | 3 | 3 | |
| one letter in the other alphabet | 4 | 4 | 4 | true letter German 2 of 2, Latin 2 of 2 |
| both candidates wrong | 3 | 1 | | said `neither` at 2, took one at 1 (below) |

Rule: chooses at 13 or more of the 17 with a true candidate, the true one at 90 % or more, takes a wrong
one at no more than 1 of the 3 where both are wrong.  Met: 16 chosen, 16 true, 1 taken.  The margin on the
last count is nil.

*The two controls not answered as built* (both on pages that are open to the host, both in the second
sitting).  (1) Page 85, row 8, both wrong: one candidate was the row's formula with its first German
capital typed as a Latin one.  The reader described the ink rightly, three German capitals, and still
chose that candidate with certainty 98: it matched the row and did not check the candidate letter by
letter.  A real fault, of the kind that matters wherever the two typings are far apart.  (2) Page 89,
row 24: the reader said `neither` and typed the formula with another German capital at all three places
where the collator and the second reader both typed the German A, because the three letters carry a small
stroke at the top right that the German A of page 85 lacks.  The photograph shows the stroke.  The control's
"truth" is two readers' agreement, and here a third reader with the page before it contradicts both; the
edition prints the agreed letter, and the place is noted as open in the notebook.

**What the reader found at the 29 places.**

| the two typings differ in | places | first reading (the collator's) | of them with certainty 80 or more | second reading | `either` | `neither` |
|---|---|---|---|---|---|---|
| a sign: one sign differs | 3 | 1 | 1 | 0 | 2 | 0 |
| a sign: two or three | 17 | 7 | 4 | 5 | 4 | 1 |
| a sign: four or more | 3 | 2 | 1 | 1 | 0 | 0 |
| the alphabet of one name (six rows of one page) | 6 | 6 | 6 | 0 | 0 | 0 |
| **all** | **29** | **16** | **12** | **6** | **6** | **1** |

Certainty: first reading, median 87.5 (four under 80); second reading, median 90 (none under 80);
`either`, median 47.5.  On pages inside held-back blocks (14 places): first 8, second 2, either 3,
neither 1; on the others (15): first 8, second 4, either 3.

**Read with care.**

* **At a sign the second reader's formula is in the ink at 6 of the 16 places decided.**  Without the
  photograph the argument had sided with the collator 63 to 1.  The collator typed with the page's text
  before it, so a reader of the text agrees with it; only the ink gives the second reader its due.  The
  doubt mark at a sign dispute was right to stand, and at these 17 places still open it stands.
* **The name on six rows is in German letters**, as the collator typed it, at all six rows (certainty 85
  to 92).  This is one decision, not six, and it was acted on only because the reader chose the true
  alphabet at 4 of 4 alphabet controls, in both directions.  It agrees with what the notebook's draft
  showed for single letters (H95: the first reader's letter at 34 of 35 typed in two alphabets).
* **The two sittings differ.**  The first (15 sign places): first 5, second 4, `either` 6; all 10 of its
  controls right.  The second (8 sign places and the six rows of the name): first 11, second 2,
  `neither` 1, no `either` at all; 8 of 10 controls as built.  One model and one brief gave a cautious and
  a decisive sitting, and the decisive one made the control fault described above.  Nine of the twelve
  marks taken off come from it (six of them the name).
* **No key reaches these places.**  The draft transcription of this notebook pairs with none of the 29
  (`keyed.py`: no cell), and the formula score over the held-back blocks is the same in every sum before
  and after (`check.json`).  The controls and the reader's own account of the stroke are all there is; the
  reader is of the collator's make, and a stroke this make misreads can be misread twice.
* A reader of another make has not looked.  Every answer is in the page files, with what follows from it.

**In the edition** (`edition/ms1927`): 19 page files change, 13 of them only by doubt marks; doubt marks
on formulas in the running text 172 → 161 (one of the twelve keeps its mark, because the collator's own
certainty there is under 80); long formulas the two readers typed differently and nothing settled: 57 →
45 (where it ends 26, a sign 17, ends and alphabet 2); at 6 of the 17 the second reading is now the one
printed, as doubtful.  The English followed by program on every changed page.

**Cost.**  257,777 tokens (130,432 and 127,345) for 49 places with 58 pictures, 68.7 megapixels; stated
beforehand: about 230,000.  Both sittings made enlarged cuttings of their own.
