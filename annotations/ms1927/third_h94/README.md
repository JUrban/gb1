# A third, blind typing of the ink where the argument had required one of two typed formulas (H94)

**At 35 long formulas of the 1927 notebook on which the collator and the second formula reader differ, and
where a reader of the argument had required one of the two (H92), a third reader who saw neither typing and
no argument typed the formula from the photograph.  It typed the printed formula sign for sign at 10 of the
34 places where the argument had required it, the second reader's at 5, and another formula at 19.  By the
rule fixed beforehand the doubt mark is taken off at those 10.  The expectation (19 to 26) failed: by this
test the ink does not bear out the argument's preference for the collator's formula.**

Program `scripts/ms1927/third.py` (`packet`, `score`, `outcome`, `apply`, `kinds`, `publish`), tests
`tests/test_third1927.py`, notebook entries "H94".  Reader: `claude-sonnet-5-6`, two sittings one after the
other; another make than the collator, the same as the second reader, which is why a typing equal to the second
changes nothing.  For each place it had the row's typed words with every formula taken out and pictures of
the row: the band reduced and the stretch with the formula enlarged 1.5 times with rulers.  No candidate, no
neighbouring row, no argument.

**Hidden controls** (12 formulas of 4 to 51 signs that the first two readers had typed alike, on pages
outside the held-back blocks, drawn by length and by letter style): 9 typed sign for sign (German letters 3
of 4, Latin capitals only 4 of 5, no capital 2 of 3); none typed with the right letters in the wrong style;
none at another place.  The three misses: a pair of brackets more around a power; three schemes of one row
typed where one was asked; four lines under one brace typed where the third line was asked.  The key stands
in the third typing without a sign changed at 10 of 12.

**Asked places.**

| what the argument had required | places | third typing = first (printed) | = second | another formula |
|---|---|---|---|---|
| the first, certainty 80 or more | 25 | 7 | 4 | 14 |
| the first, below 80 | 9 | 3 | 1 | 5 |
| the second | 1 | 0 | 1 | 0 |
| together | 35 | 10 | 6 | 19 |

On pages inside held-back blocks (21): 5, 4, 12; on other pages (14): 5, 2, 7.  Every answer lies in the
stretch asked about.

**Why so many "another": most of these disputes are not about a sign** (`third.py kinds`, written after the
first sitting's sums were seen; it enters no rule).

| what the first two typings differ in (the 34 where the argument required the first) | places | third = first | = second | other ends, no sign changed against one or both | signs changed against both |
|---|---|---|---|---|---|
| only where the formula ends; the first has more | 15 | 6 | 0 | 4 | 5 |
| signs, and one is longer | 5 | 2 | 0 | 1 | 2 |
| signs, the two as long within one sign | 6 | 1 | 1 | 1 | 3 |
| the style of letters only (German or Latin) | 6 | 1 | 3 | 0 | 2 |
| where it ends and the style of letters | 2 | 0 | 1 | 1 | 0 |

* At 15 places the second reader's typing stands inside the collator's without a sign changed: the two agree on
  every sign both typed, and the collator typed a run more.  The third typing holds the whole of the collator's
  typing at 9 of the 15: the run is ink there.
* At the 8 places with a difference of letter style the blind reader went with the Latin typing at 5 and
  with the German one at 1.  The reader of the argument had required the German one at all 8.  On the
  controls the blind reader kept the two styles apart at all 9 with a capital.  It is of the second
  reader's make, so a shared habit is not excluded; but this is the first evidence from the ink on the
  other worker's finding that the German letter is always the collator's (`advice/adviser/111-arbiter`),
  and it goes against the collator.
* At the 11 places with a difference of signs: the first 3, the second 1.

Over all 119 places of the notebook where two typed formulas differed before this round: 46 only in where
the formula ends, 30 only in the style of letters, 4 in both, 39 in signs.

**What changed in the edition.**  10 formulas are cleared in the lists; 9 doubt marks are gone from the
running text on 8 pages (the tenth formula keeps its mark because the collator itself was unsure of it).
Nothing else in the running text differs.  Each of the 21 pages concerned has a section with the three
typings of every place asked.  The English followed by program.  Places where two typed formulas differ
and nothing settled it: 119 before, 109 after (long 80 to 70).

**What it rests on.**  No key reaches these places.  The rule is that of the 1929/30 pass (third typing =
first, checked there by a look at twelve and by a later reader with photographs who kept 66 of 69).  One
reader, one model.

| file | what |
|---|---|
| `places.tsv` | every place and control: both earlier typings or the key, what the argument had required, the third typing, outcome, decision |
| `outcome.json` | the same for the build (`rebuild_edition.sh` applies it) |
| `answers_1.tsv`, `answers_2.tsv` | the answers as handed in |
| `TASK.md` | the brief |
| `summary.json`, `PROVENANCE.json` | sums; models, cost, hashes |

Cost: 220,677 tokens (111,326 + 109,351; 39 tool calls each), against about 175,000 stated.

## Added 28 Dec 2026, later the same day: the inference above was wrong (notebook H95)

Two things found after this record was written.

1. *From the other worker's audit* (`advice/adviser/113-styles`): one of the twelve controls has a lower-case
   German letter, three times, and the blind reader typed it in Latin all three times.  My scorer tests the
   style of letters only where the rest of a formula matches, so this was counted as a miss and not as a
   fault of style.  The registered outcome stands (one such fault was allowed), but "the blind reader went
   with the Latin typing at 5 of 8" says nothing about the ink while the reader types that letter in Latin
   where both earlier readers have it in German.
2. *Against the notebook's draft* (`annotations/ms1927/keyed_h95`, sums only): at the 31 places of the
   held-back blocks where the second reader typed another formula than the first, the draft has the first
   reader's formula sign for sign at 25 and the second reader's at none; of 35 letters typed in two styles it
   has the first reader's at 34.  Three places of this round have a key: the blind third typing is the
   draft's formula at none of them, the first reader's is at two.

So the sentence "the ink does not bear out the argument's preference for the collator's formula" is
withdrawn.  What the round measured is that a blind reader of the second reader's make reproduces the first
reader's formula at 10 of 34 places; where there is a key, that make is the weaker witness.  The 10 formulas
cleared here stay cleared.  Two of them, and seven more, have since turned out to be the same signs divided
differently by the two readers (H95a).
