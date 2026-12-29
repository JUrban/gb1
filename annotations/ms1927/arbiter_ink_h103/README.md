# A reader of the other make over the places H99 and H100 decided (H103)

> **29 Dec 2026 (H107):** two of the 26 confirmed places (page 80 row 15, page 89 row 11) were two typings of the same signs, divided differently; both makes chose the typing that covers the ink, and printing it beside the collator's next token put that ink into the text twice.  They are now counted as one reading and printed once.  Two makes agreeing on a choice does not show that the choice was the right question.

**26 of the 35 decisions confirmed, 2 left undecided by this reader, 7 taken back: the one name on six
rows whose alphabet H99 had settled, and one formula end of H100.**

[H99](../arbiter_ink_h99/README.md) and [H100](../arbiter_ink_h100/README.md) each had one reader
(`claude-opus-5-6`) with the typed pages and enlarged photographs decide between two typings of a formula.
Here a reader of the other make (`claude-sonnet-5-6`, two sittings one after the other) got the 35 places
those rounds had decided, in the same way: same stage, same brief, the same kind of pictures, the two
typings in an order drawn anew, 20 fresh hidden controls.  The packet was built from the lists as they were
before the two rounds, so nothing in it shows what the first reader of the ink had answered, and the reader
was not told that the places were decided.  Registered before the run (notebook, H103) with this rule:
**a decision stands where this reader chooses the same typing or says `either`; it is taken back where it
chooses the other typing or says `neither`.**  Taken back means the place is printed as before H99, the
first reading as doubtful with the second listed.  The round adds no decision.

| file | what |
|---|---|
| `confirm.json` | for each of the 35 places: the earlier decision, this reader's choice and certainty, and what follows; **this is the file the edition's rebuild reads** |
| `places.tsv` | the 55 places of the round: the 35 asked and 20 hidden controls, with both candidates and, for controls, the true one |
| `sonnet_1/`, `sonnet_2/`, `TASK.md` | the text the reader had and its answers as handed in; the 64 pictures stay on the host |
| `outcome.json` | this reader's answers under the rule of H99 and H100, for the record; not applied |
| `PROVENANCE.json` | model, cost, chain, hashes |
| `name_h104/` | two counts with no reader made afterwards (H104): the name in the draft, and the name on the other pages of the notebook |

**Hidden controls.**  By the program 19 of 20: the true formula at 16 of 16 (three real changes 6 of 6, a
run added at an end refused 3 of 3, a run cut off restored 3 of 3, another formula 2 of 2, alphabet 2 of
2), `neither` at 3 of the 4 places where both candidates were wrong.  At the fourth the reader took a
candidate; I looked at that control (a page outside the held-back blocks): the made-up candidate is the
row's formula with a brace put before it, and the row is a label under a brace drawn in the ink.  A control
built wrongly by chance, counted against the reader all the same.  Both sittings count (9 and 10 of 10).

**The 35 places.**

| | places | confirmed | `either` (stands) | taken back |
|---|---|---|---|---|
| H99, a sign | 12 | 10 | 2 | 0 |
| H99, the alphabet of one name on six rows | 6 | 0 | 0 | 6 |
| H100, where the formula ends | 17 | 16 | 0 | 1 |
| **all** | **35** | **26** | **2** | **7** |
| earlier decision: first reading printed plain | 21 | 12 | 2 | 7 |
| earlier decision: second reading printed | 14 | 14 | 0 | 0 |
| the first reader's certainty 80 to 89 | 12 | 5 | 2 | 5 |
| the first reader's certainty 90 or more | 23 | 21 | 0 | 2 |

This reader's certainty: median 92 where it confirms, 75 where it contradicts (72 to 85), 40 at the two
`either`.  At the places that differ at an end it chose the longer typing at 17 of 17.

**Read with care.**

* **At a sign and at an end the two makes agree: 26 of the 27 places both decided.**  That is the part of
  the stage that now rests on two makes.
* **At the alphabet of the one name they differ on every row.**  The first reader of the ink found the
  collator's German letter six times (certainty 85 to 92); this reader found the second formula reader's
  Latin letter six times (72 to 85).  The collator is of the first reader's make and the second formula
  reader of this one's, and each reader of the ink passed its alphabet controls (4 of 4, 2 of 2).  So on
  this letter form each make sees what its own make typed, and controls that swap the alphabet of other
  letters do not test it.  H99's "printed plain" on those six rows was more than one reader's eye could
  carry; the rows are doubtful again.  The question needs another instrument: cuttings of the letter
  grouped by shape before any letter is named (the other worker's advice in note 125), or a human reader.
* **Counted afterwards with no reader** (H104, `name_h104/`): the notebook's draft has not typed these
  rows, so no key speaks.  But the same name stands in 10 other formulas of the notebook, one of them on
  the same page, and there both typists have it in Latin letters; the collator's German typing is confined
  to these six rows of one page.  So the German reading that H99 printed plain is the outlier in the
  notebook's own usage, and the first reader of the ink, of the collator's make, had confirmed it six
  times.  Which letter the ink has is still open; a round that shows no typing of either make is next.
* All seven contradictions go from the first reading to the second, none the other way.  Six of the seven
  are one name, so these are two decisions, too few to call a habit of the make; it is listed so that a
  later round can count it.
* The 2 `either` leave their decisions standing; the page tables say that the second make did not decide.
* What agreement here is worth: two makes on the same pictures, the same two candidates and the same brief
  are not independent readers.  No key reaches any of the 35 places.

**In the edition** (`edition/ms1927`): seven formulas are marked doubtful again (doubt marks on formulas
in the running text 152 → 159; long formulas two readers typed differently and nothing settled 36 → 43:
where it ends 19, a sign 17, the alphabet of the one name 6, ends and alphabet 1).  The 30 pages with a
place of either round say in their tables what the second make chose.  The English followed by program.

**Cost.**  260,550 tokens of Sonnet (145,765 and 114,785) for 55 places with 64 pictures, 78.4
megapixels; stated beforehand: about 270,000.  In money about half of H100.
