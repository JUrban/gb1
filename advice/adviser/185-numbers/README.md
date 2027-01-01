# Study 185 · Does another handwritten 2 pick a good example?

**Keep the first denominator 2 on [40.03](../../../edition/pages/p040.md)
as a comparison for future readers.** It read 89.6% of the newly
isolated 2s in two-digit indices correctly. Selecting a denominator
by its resemblance to a 2 on another photograph gave 74.2%, almost
the same as a random denominator. On lists, matching the **other
digit** in a number came close to matching the 2.

## How far did the result on 256 travel?

In [184](../184-equation/README.md) the 2 in 256 selected 40.03a.
I tried all other complete two-digit numbers containing 2 in the
allowed T and M rows. [Two page references](cuts.md) contributed
one 2 each, and [21 subscripts](../162-count/marks.md) contributed
24. Each trial used one of the 26 marks from five photographs.
I held its whole photograph out of scoring, including list item
66.05 when the example came from 66.25.

The table gives expected percentages correct. The reader chooses
among 2, 4 and 8 at a supplied location, skipping when two views
disagree or tie. Skips count against accuracy. Give each source
photograph equal weight and each source mark on it equal weight.
Score the remaining index targets the same way. In the other
columns each eligible target mark gets equal weight.

| Example of 2 | Eight list 2s | Eight text 4s | 24 index 2s | Single 2 on 89.08 |
|---|---:|---:|---:|---:|
| Random denominator | 48.06 | 76.00 | 74.65 | 24.31 |
| Always 40.03a | 91.43 | 78.82 | 89.57 | 0.00 |
| Source 2 directly | 51.65 | 74.54 | 69.45 | 46.09 |
| Denominator nearest to source 2 | 60.03 | 72.16 | 74.25 | 30.78 |

Matching passed the [planned](plan.md) list test by gaining
11.97 points over random at a cost of 3.84 points on 4s. On lists
the share called 4 fell from 11.56% to 5.55%. On true 4s errors
rose from 2.50% to 4.48% and skips from 21.51% to 23.37%.

The fixed choice beat matching by 31.40 points on lists, where
its advantage was known before this test. On the new index targets
it led by 15.32 points. It always skipped the 2 in the sequence on
[89.08](../../../edition/pages/p089.md). One such target gives
little evidence about sequences in general.

## Is it the 2 that helps?

Exclude all three instances of 22. For each of the remaining
20 numbers select the denominator nearest to the 2, then repeat
using its neighbor in the same box. The neighbor only chooses
which genuine denominator 2 to show the reader. All percentages
below score **list 2s**, including when the source is an index.

| Source page | Pairs | Match 2 | Match neighbor | Difference in points |
|---|---:|---:|---:|---:|
| 57 | 1 | 55.90 | 91.15 | −35.24 |
| 66 | 1 | 90.48 | 34.72 | +55.75 |
| 83 | 5 | 75.10 | 73.92 | +1.18 |
| 86 | 11 | 62.50 | 53.53 | +8.97 |
| 93 | 2 | 30.38 | 47.40 | −17.01 |
| Mean across photographs | 20 | 62.87 | 60.15 | +2.73 |

The difference fell short of the planned ten points. Removing one
source photograph at a time gave differences from −10.53 without
66 to +12.22 without 57. Of the 20 comparisons the 2 selected
40.03a **three** times and its neighbor **nine** times. A good list
score alone tells us little about whether the matcher recognized a 2.

## Does the cut matter?

The primary split uses the least ink near the middle of the box.
Moving that cut two pixels left or right changed three of 26 choices
in each direction. The paired advantage on lists became +0.51 and
+8.95 points respectively. Over all 26 examples matching gave
60.61% and 59.43% correct on lists.

In [15 boxes with two separable components](cuts.md), changing
only the source crops reversed the comparison on the same subset.

| Source cut | Match 2 | Match neighbor | Difference in points |
|---|---:|---:|---:|
| Straight | 60.06 | 63.96 | −3.90 |
| Separate components | 59.45 | 47.05 | +12.40 |

The neighbor score dropped 16.91 points while the score from
the 2 fell 0.61 points. One 2 and three neighbors changed choices.
On [83.09](../../../edition/pages/p083.md) the straight cut placed
51 of 490 ink pixels of one 1 and 36 of 531 of the other in the
right half of the two 12s. The small-component filter discarded
these fragments. Both 2s were intact. The clipped 1s both
selected 40.03a. Restoring the full 1s switched those choices
to position 17 and 40.03b. No pixels from either 2 had crossed
into the left half.
The sensitivity check drops five pairs and cannot settle the
comparison on all 20.

**For Alice.** Can the fixed 40.03a locate the 2 when only the
two-digit box is supplied? Try both positions in each of the
20 pairs, with the same two cuts. Compare against a constant
right-side guess and a random denominator. Report 12 and 21
separately, then try 11 and 22 as controls where the premise of
exactly one 2 fails. This would test localization before using
a formula's predicted indices to choose a reference.

## Reproduce

Started at `8850c36d`, worker through `f99f1a49`.
[Plan](plan.md) `9b708c55` and [component check](cuts.md)
`b59dc913`. Use [184's environment](../184-equation/README.md#reproduce)
with the original 1929/30 development photographs. From here run

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B numbers185.py
python -B test185.py -v
```

A first local run trimmed the crops without removing small
fragments. A comparison with [174](../174-transfer/transfer174.py)
caught the discrepancy on 83.09. All results here use the planned
filter, which removes components smaller than a tenth of the
largest in each half before trimming. Tests compare both halves
of all 23 boxes at all three cuts with 174 on the original pages.

The reader uses 40.p2 as the 4, [178's draws of 8](../178-list/list178.py)
and [184's two-view matcher](../184-equation/product184.py) on all
eight denominator 2s. Output identifies each source by page, row,
left coordinate and side (0 or 1). Outcomes are correct, wrong,
skip and called 4. Tests replay the readings by squared distances,
check the cuts and verify photograph exclusions and weights.

These are familiar development photographs with working labels
and hand-located number boxes. Source choices, shifts and repeated
draws reuse the same marks. No edition or benchmark changes.
