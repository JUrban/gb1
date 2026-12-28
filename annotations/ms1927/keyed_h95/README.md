# The notebook's draft as judge of the formula disputes, by kind (H95, 28 Dec 2026)

No reader.  Two things in one entry of `notes/NOTEBOOK.md` (H95), both registered before they were counted.

## a. The same signs, divided differently

The other worker replayed the two readers' edits (`advice/adviser/112-boundaries`) and found rows where the
second reader had typed the collator's whole formula, in order, but as two formulas: one at the formula mark
and one inserted after it.  The comparator paired only the formulas at the mark and printed a doubt that no
sign bears.  `scripts/ms1927/formula_check.py` (`group`, `divided`) now joins the formula at a mark with the
unmarked formulas that follow it directly in the list, on either side, and counts the place as one reading
where the whole is the same sign for sign, letter styles included.

| | their replay | this code, written apart from it |
|---|---|---|
| places | 10 | 10 |
| pages | 6 | 6 |
| long | 9 | 9 |
| second reader typed the pieces / first reader did | 8 / 2 | 8 / 2 |
| cleared before by the third typing (H94) | 2 | 2 |
| doubt marks gone from the running text | 7 expected | 7 |

Each of the six pages says how many such places it has.  `GB_SAME_DIVIDED=0` builds the pages as before.

## b. Whose formula does the draft have

The notebook has a draft transcription for fifteen blocks that are held back from all development.
`scripts/ms1927/keyed.py` (the evaluator; sums only, never a formula) pairs formulas of the collated lists
with formulas of the draft and counts, at every place where the second reader typed another formula than the
first, what the two differ in and whose formula the draft has.  [`sums.json`](sums.json) has every count.

| paired with the draft | formulas | the draft has the first reader's, sign for sign | the second reader's | neither | nearer the first / the second / as near |
|---|---|---|---|---|---|
| two readings the same, four or more signs | 48 | 37 | | 11 | |
| two readings the same, shorter | 41 | 39 | | 2 | |
| **the second reader typed another, four or more signs** | 12 | **9** | **0** | 3 | 12 / 0 / 0 |
| the second reader typed another, shorter | 19 | 16 | 0 | 3 | 18 / 0 / 1 |

By what the two typings differ in (all lengths): **the style of letters alone 26, where the formula ends 2,
both 3, a sign 0.**  No place where the two readers differ in a sign has a key.

*Letter style, letter by letter* (26 places, 35 letters typed in two styles): the draft has the first
reader's letter at **34**, the second reader's at **0**, and one letter is not in the draft's formula.

| blocks | places | letters | who typed the German letter | the draft has the first reader's |
|---|---|---|---|---|
| nine later blocks (pages of the main folder) | 5 | 6 | the first reader, at all 6 | 6 of 6: German |
| six early blocks (pages 12 to 21) | 21 | 29 | the second reader, at all 29 | 28 of 28 found: Latin |

So the second reader (`claude-sonnet-5-6`) misses German letters on the later pages and types German
letters that are not there on the early ones, and the first reader (`claude-opus-5-6`) has the draft's
letter both ways.  *The limit, as registered:* on the six early blocks the draft has no German letter in
any of its 89 paired formulas, and neither has the first reader, so "the draft has Latin there" is the
weaker half: it says two witnesses against one, not that the draft told the two alphabets apart on those
pages.  On the later blocks it did: 40 German letters in the draft's formulas, 41 in the first reader's,
33 of them at the same place of formulas of the same length.

*Where the formula ends* (5 places, 3 of them also in style): the draft has the first reader's formula at
4 and a third formula at 1.  The second reader typed more at 4 of the 5: the draft has the shorter formula at
3 of those and the third one at 1.

*The reader of the argument (H92)* required the first reading at all 9 of its places that have a key: the
draft has it sign for sign at 8 and is nearer to it at the ninth.
*The blind third typing (H94)* stands at 3 keyed places: it is the draft's formula at none; the first
reader's is at 2.

## The rule, and what was done

Registered: at least 20 keyed places that differ in letter style alone; of the letters the draft has there,
85 % or more in the first reader's style and 10 % or fewer in the second's.  Found: 26 places, 34 of 34,
0.  **Met.**  [`outcome.json`](outcome.json) is written by `scripts/ms1927/style_rule.py outcome` from the
sums; `style_rule.py apply` (a stage of `rebuild_edition.sh`, which opens no transcription) marks the
formulas of four or more signs whose second reading has the same signs in another style of letters, and
they are printed plain: 21 on 7 pages, of which 15 were plain already (a third look at the letter, or the
third typing) and **6 are new**.  The page's table still shows both readings and says what they differ in.

| in the 92 pages of the main folder | before | after a | after b |
|---|---|---|---|
| long formulas where two typings differ and nothing settled it | 70 | 63 | **57** |
| of them: where it ends / a sign / letter style / ends and style | 33 / 29 / 6 / 2 | 26 / 29 / 6 / 2 | 26 / 29 / 0 / 2 |
| doubt marks on formulas in the running text | 183 | 176 | 172 |

Checked by program: the running text of the 10 changed pages and `text.md` are the same as before but for
doubt marks on formulas; none is new.  The English followed by program on every page (110 of 110).
The eighteen earlier pages (`edition/ms1927/earlier_pages`) were written out on 26 Dec with the collation
code of that day and are not built again; their marks stay as they are.

### How directly the six newly plain formulas are covered (asked by the other worker, note 116)

The rule was registered on the pooled count.  Taken apart:

| keyed letters typed in two alphabets | letters | the draft has the first reader's |
|---|---|---|
| lower case, German typed by the first reader (later blocks) | 6 | 6 |
| capitals, German typed by the second reader (early blocks) | 29 | 28, one not in the draft's formula |
| capitals, German typed by the first reader | 0 | no key on this notebook |

Of the six long formulas the rule newly prints plain, **two are themselves paired with the draft** (one
photograph; three lower-case letters, the draft has the first reader's at all three; the draft is the first
reader's formula sign for sign at one of the two).  The other four have no key of their own, and the three
capitals among their letters lie in the one cell that has none on this notebook.  For that cell the evidence
is from elsewhere: on a keyed page of the 1929/30 manuscript the same second reader typed nine German capitals
as Latin (notebook H12), which is why its alphabet has not counted for short formulas since then.  The 15
formulas that were plain already owe it to a third look at the letter in the photograph, not to this rule.
No formula of a place divided differently (part a) is paired with the draft.

## What it changes in the earlier rounds

* H94 concluded that "the ink does not bear out the argument's preference for the collator's formula".
  That inference was wrong.  The blind third reader was of the second reader's make, and where there is a
  key that make is the weaker witness: never the draft's formula against the first reader's, in 31 places.
  The 10 formulas H94 cleared stay cleared (two makes typed the same formula).
* H92's reader of the argument was right at every place that has a key (9 of 9 nearer, 8 sign for sign).
  Its list is still not applied: the keyed places are all letter style or ends, none is a sign.
* The sentence of the edition's README that a marked formula "is more likely wrong than right in at
  least one symbol" came from eight pages of the 1929/30 manuscript.  On this notebook the draft has the
  marked long formula at 9 of 12 and the unmarked at 37 of 48: the mark, as it was, told nothing apart
  here, because it was mostly letter style and ends.

## Not known

Nothing here says who is right where the two readers differ in a sign (29 long places) or in where the
formula ends beyond five small cases (26 long places).  The draft is a transcription, not the ink (H13).
Fifteen blocks, 31 places.
