# Where does the formula end?  Two typings of the 1927 notebook before a reader with the argument and the photograph (H100)

> **29 Dec 2026 (H107):** two of the eight longer second readings this round printed (page 80 row 15, page 89 row 11) repeated ink that the collator's row already had: the two typists had typed the same signs and divided them differently, with a comma or a list label between (found by the other worker, `advice/adviser/126-borders`).  The comparison of the two typings now sees that; at four of this round's 28 places there is nothing to choose any more and the outcome is not applied (2 printed second readings, 2 that had stayed as they were).  The reader's answers there were right: the longer typing does cover what is in the ink.  The check for such doubles (`extra_runs`) had looked at the next token only.

> **Checked on 28 Dec 2026 by a reader of the other make** (`claude-sonnet-5-6`, [H103](../arbiter_ink_h103/README.md)): of the 17 places this round decided, 16 confirmed, **1 taken back**.  The numbers below are the round's own; what the edition prints today is the round's outcome without the places taken back.

**Applied.  Both sittings passed all their hidden controls.  9 long formulas are now printed plain (the
reader found the first reading in the ink with certainty 80 or more), 8 print the second reading, as
doubtful, and 11 stay as they were.**

The 28 long formulas whose two typings differ only in where the formula ends (26) or in that and the
alphabet of a letter (2), and that nothing had settled, went before the stage of
[H99](../arbiter_ink_h99/README.md): one reader (`claude-opus-5-6`, two sittings one after the other) with
the typed pages, both typings as `A` and `B` in an order drawn at random, and enlarged photographs of each
place.  The brief (`TASK.md`) is H99's with two additions: a last check of the chosen candidate against
the ink sign by sign, and a paragraph on ends (the question is whether the ink of the extra run is there,
next to the formula, and reads as typed; not whether the writer meant one formula or two).  Program
`scripts/ms1927/arbiter.py`, notebook entries "H100".

| file | what |
|---|---|
| `places.tsv` | the 48 places: the 28 asked and 20 hidden controls, with both candidates and, for controls, the true one |
| `opus_1/pages.md`, `opus_2/pages.md`, `TASK.md` | the text the reader had (11 and 7 pages); the 57 pictures stay on the host |
| `opus_1/answers.tsv`, `opus_2/answers.tsv` | the answers as handed in, with what the reader saw |
| `outcome.json` | for each place the two readings, the answer and what follows |
| `check.json` | the formula score over the blocks with a held-back transcription, before and after, in sums |
| `PROVENANCE.json` | model, cost, chain, departures, hashes |
| `keyed_h101/` | a check with no reader made afterwards (H101): the same question where there is a key, the transcribed rows of 1929/30; two scripts and their sums |

**Hidden controls**, dealt evenly to the two sittings, each sitting gated by itself (at most one of its
ten answered wrongly).

| control | places | answered as built |
|---|---|---|
| a run added at an end (ink that is not there) | 5 | 5 |
| a run cut at an end (ink left off) | 5 | 5 |
| one or two real changes of up to three signs | 3 | 3 |
| another formula of the page | 1 | 1 |
| one letter in the other alphabet | 2 | 2 |
| both candidates wrong | 4 | 4 (`neither`) |

20 of 20, 10 of 10 in each sitting; certainty at the controls: median 95, lowest 72.

**What the reader found at the 28 places.**

| | places | first reading | of them with certainty 80 or more | second reading | of them 80 or more | `either` | `neither` |
|---|---|---|---|---|---|---|---|
| the first reading is the longer | 13 | 11 | 8 | 0 | 0 | 2 | 0 |
| the second reading is the longer | 15 | 2 | 1 | 12 | 10 | 0 | 1 |
| **all** | **28** | **13** | **9** | **12** | **10** | **2** | **1** |

By what the longer typing has more (signs of the uniform typing): one sign, 7 places (first 3, second 3,
`either` 1; only 2 of the 6 with certainty 80 or more); two or three, 9 (first 2, second 6, `neither`
1); four to nine, 2 (one each); ten or more, 10 (first 7, second 2, `either` 1).  Pages inside held-back
blocks, 9 places: first 4, second 4, `either` 1.  Sittings: first 6 and 7, second 7 and 5; one `either`
each.

**Read with care.**

* **Where the two readers differ only at an end, the longer typing is the one in the ink at 23 of the 25
  places decided.**  Each reader was the longer one about as often (13 and 15), and whoever typed more was
  nearly always confirmed: readers of this hand leave ink off; they seldom put in what is not there.  The
  controls say the reader does not simply prefer the longer candidate: it refused all five runs that were
  not in the ink.
* **What the controls do not test:** ink that is there but belongs to something else (a word, the next
  formula, the row below).  A made run is absent from the photograph, which is the easy case.  The reader
  chose the shorter typing twice, so it can; how often it should have is not measured.  At the one place
  the notebook's draft transcription reaches, the reader chose the shorter typing and the draft has it.
* **Of the 15 extra runs of the ten second readings chosen with certainty 80 or more, 8 stand at the row's
  edge, where the first reading has nothing; 5 beside a word; 2 beside a formula that shares half or more
  of the run's signs.**  Those two were not printed: the longer formula would have put the same ink into
  the text twice (a check by program made after scoring, a departure from the registered rule on the
  cautious side; the rule alone gives 10 printed).  The eight at a row's edge fit what the edge audit of
  the photographs showed: line ends that the first reader's picture cut short.
* **The same question where there is a key** (H101, `keyed_h101/`, no reader): on the transcribed rows of
  1929/30 two blind formula readers typed 242 and 139 keyed formulas of four or more symbols.  At an end
  they left ink off 13 and 10 times; where they have more than the key (8 places, the same for both) it is
  a bracket the transcription lacks at seven and a conclusion typed as the lower part of a fraction at
  one: no added ink at all.  Where the two differ and one typing is a run inside the other (13 places),
  the key has the longer at 11, neither at 2, the shorter at 0.  The caution the keys support is the
  boundary, where a reader places the ends without a mark: the 1927 draft has the shorter typing at 3 of
  the 5 keyed end disputes of that notebook.
* The one-sign differences are the uncertain ones: of six decided, two reach certainty 80.
* No key reaches these places but the one; the reader is of the first reader's make; no reader of another
  make has looked.  Every answer is in the page files.

**In the edition** (`edition/ms1927`): 18 page files change, 12 of them only by doubt marks; doubt marks
on formulas in the running text 161 → 152; long formulas the two readers typed differently and nothing
settled: 45 → 36 (a sign 17, where it ends 18, ends and alphabet 1).  Seven pages now carry the sections
of both rounds.  The English followed by program on every changed page.

**Cost.**  226,942 tokens (116,683 and 110,259) for 48 places with 57 pictures, 73.1 megapixels; stated
beforehand: about 275,000.
