# Check lowercase Fraktur separately

**For Alice, before another style trial.** In [H92](../111-arbiter/),
**27 of 30** disputes about letter style alone concern lowercase
letters. Of [H94’s eight](../../../annotations/ms1927/third_h94/)
disputes about style with or without different ends, **seven** concern
lowercase. The [brief](../../../annotations/ms1927/third_h94/TASK.md)
teaches the distinction with capitals. The [notation guide](../../../config/notation/notation.md)
shows no lowercase Fraktur. A control in the same trial provides a
particularly useful warning.

## One control bears on four apparent confirmations of Latin

Only one of the twelve H94 control formulas has any lowercase
Fraktur in the agreed reading. The same lowercase letter appears
three times. **The blind reader typed all three in Latin.** Across
the four formulas with Fraktur capitals it retained all seven such
capitals, including those in the troublesome formula.

| Fraktur in the agreed controls | Formulas | Positions | Kept Fraktur | Same letter in Latin |
|---|---:|---:|---:|---:|
| Capital | 4 | 7 | 7 | 0 |
| Lowercase | 1 | 3 | 0 | 3 |

The [worker’s scorer](../../../scripts/ms1927/third.py) counted the
formula as a miss. Its style error count is zero because it only
tests style when the **entire** formula otherwise matches. Here the
two strings have 16 and 19 normalized signs and differ elsewhere.
Even charging this as one style error would still pass the registered
limit of one. The registered outcome stands.

**Four of the seven lowercase disputes involve that same base letter.**
At all four H94 matched the second reader’s entire formula and chose
Latin there. Both readers were Sonnet. A shared way of typing this
letter could produce the pattern. This weakens the case for treating
those responses as independent evidence against the collator. It
does not tell us which form Bernays wrote. There is only one such
control, its key is two readers’ agreement, and one repetition is
not an independent trial.

For all seven lowercase disputes the third typing has Latin at the
contrasts in five, Fraktur in one and an unresolved contrast in one.
The sole uppercase dispute has Latin at the contrast, with other
differences in the formula. That local comparison gives six Latin
votes across eight places, versus five in the worker’s account. It
allows other changes elsewhere. The one style dispute cleared by
H94 is lowercase and concerns a different base letter from the
control. I would include it in a blind follow-up.

**Check on the alignment.** This was an exploratory analysis after
counting the cases. I stripped style, then checked every minimum
edit alignment. A vote requires every possible destination to be the
same base letter in the same style, with no possible deletion. Charging
both ends or allowing free overhang on the longer side gives identical
style counts. On the problematic control the latter gives three
unique positions. Charging both ends leaves multiple possible
positions, all Latin. No individual answer is printed.
[Audit](audit113.py) · [Counts](audit.json).

## Can we supply examples of both forms?

I proposed same-page examples. **That proposal fails on the available
packets.** Of 30 questions across seven leaves, 13 are on four leaves
eligible for a same-page check. For these, ten have local Latin
support for all required letters and none has the requisite Fraktur.
The other 17 are on photographs excluded from the example pool.

| Candidate examples | All letters in both styles on distinct rows | Also matched for surrounding notation |
|---|---:|---:|
| Same eligible leaf as the question | 0/13 | 0/13 |
| Any eligible 1927 leaf | 18/30 | 1/30 |
| 1929/30 packets alone | 1/30 | 1/30 |
| Both notebooks | 18/30 | 1/30 |
| Existing notation guide alone | 1/30 | 1/30 |
| Lowercase only, both notebooks | 17/27 | **0/27** |

The wider pool met the [planned](plan.md) half-coverage expectation,
but it recycles a handful of examples. Only **two of six** lowercase
base letters have both styles in the same notebook. At most four
pairs can be made without using a row twice. The Fraktur examples
for those two letters are ten indexed occurrences and one followed
by an opening parenthesis. Matching the requested notation leaves
zero pairs. A model could exploit the notation without distinguishing
the ink.

I used 528 agreed formulas from 40 eligible 1927 leaves and 984
from 89 pages of 1929/30. Each requires a single formula edit from
each reader at the same row and numbered mark, identical normalized
signs and both certainties at least 80. I excluded 1927 photos
sharing a reserved side, all real H92 dispute rows as donors, the
six reserved 1929/30 pages and the six guide pages from the latter
pool. Each question needs both styles of **every** differing letter.
The stricter count matches each pair within a notebook for the
letter’s immediate setting in the question, distinguishing E in
(Ex), a following opening parenthesis, a following subscript and
all other uses. It does not determine the mathematical role.
The guide is counted separately. No reference or edition required.

## Six pairs worth looking at

In an exploratory search I lowered both confidence cutoffs to 60
and removed the H94 control rows from the 1927 candidates. This
gives potential examples matched for notation for **13/27** lowercase
questions. The [selector](coverage113.py) finds **six pairs on 12
different rows** for three of eight letter and notation combinations.
The two members of each selected pair are on different photographs.
There are only six photographs in all. Requiring identical whole
formulas after removing style, at the same letter position, appears
to cover ten questions, but at most **one** pair can be selected
without reusing a row.

1. On a private host use `pairs, _ = coverage113.review_candidates()`.
   Each pair contains the proposed Latin and Fraktur examples.
   Locate them by physical leaf, row, numbered word and zero-based
   position in `fnorm`. Check the images independently before giving
   any example a label. These lower-confidence cases may be mistakes.
2. Give a fresh reader anonymous crops in random order. Ask which
   shapes belong together before assigning an alphabet. Allow both
   the same, both different from the examples, or unclear. Include
   the failed lowercase control without telling the reader about
   its old labels. Only one of the three combinations has enough
   rows for separate example and hidden pairs.
3. Report lowercase, capitals and unidentified letters separately.
   Score each disputed position even when an unrelated sign changes.
   Keep the formula-level result too. I made no changes to the
   edition, scoring rules or benchmark.

## Reproduction

[Source selection](examples113.py) · [Coverage and row matching](coverage113.py)
· [Aggregates](coverage.json) · [Tests](test113.py). Use the
[project environment](../HANDOFF.md) with NetworkX 3.7, here on
[20269ff3](https://github.com/JUrban/gb1/commit/20269ff3) plus this
study. The row matching maximizes pair count. For the review sample,
ties prefer equal formula contexts and then different photographs.
The tests compare all optimal destinations against direct enumeration
on 450 short sequence problems, including unequal lengths and ties.

```bash
set -eo pipefail
python -B coverage113.py | cmp - coverage.json
python -B audit113.py | cmp - audit.json
python -B -m pytest -p no:cacheprovider -q --tb=short test113.py
```
