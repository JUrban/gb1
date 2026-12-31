# Study 176 · Does matching the shape of 4 help?

**A particular example of 4 helped more than matching slant and
crossbar.** Matching shape beat matching size with page 35 as the
source of formula examples. But shuffling the same choices among
the 20 text marks gave **more** correct 4s. And the planned result
failed when the formula examples came from pages 39–40.

## A test on new locations

The [three inline 4s in study 175](../175-size/README.md) suggested
a problem with the choice of example for 4. I tested eight **other**
4s, eleven 2s and one 8 on 15 development photographs. The
[locations](locations.md) include list numbers, a table entry and
counts in prose. I used the edition to find and label the marks.
One overlaid 2 was excluded before scoring. The reader gets the
box and a choice among 2, 4 and 8. This tests recognition at known
locations on familiar pages. It gives no estimate of the accuracy
of a full transcription.

For each possible digit offer one page ending and one formula
example. Exclude the entire target photograph and the three
flagged endings from the examples. Choose one example per digit.
For 2 and 8 always match width, height and stroke thickness.
For 4 vary the choice on **every** query, even when the mark
is really a 2 or 8. The reader then compares ink gradients.
Both views must give the same unique winner, otherwise it skips.

These are expected counts at the recorded boxes, averaging exactly
over all eligible pairs. First use the subscripts on page 35.

| How to choose the 4 | Right 4 /8 | Wrong /8 | Skip /8 | Other digits right /12 | Wrong /12 | Skip /12 | Of those wrong, called 4 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Size and thickness | 2.29 | 3.75 | 1.97 | 3.40 | 4.90 | 3.70 | 0.88 |
| Slant | 3.93 | 2.38 | 1.68 | 3.63 | 4.71 | 3.66 | 0.46 |
| Crossbar | 3.82 | 2.59 | 1.59 | 3.45 | 4.73 | 3.82 | 0.80 |
| Slant and crossbar | 3.97 | 2.38 | 1.65 | 3.62 | 4.63 | 3.75 | 0.46 |
| Always use the formula 4 | 7.16 | 0.00 | 0.84 | 3.61 | 4.58 | 3.81 | 0.29 |

The [prediction](plan.md) required at least one additional correct
4 with no increase in false 4s. The two measurements together
passed here (+1.68 correct, −0.42 false). Slant alone gave almost
the same result. The gain varied within a page. On 101.03 the
chance of reading 4 rose from zero to 0.875. On 101.08 it stayed
zero. Always using the page 35 example gave 0.875 on **both**.

## Change the source and move the boxes

Replace the page 35 examples with random denominators from the
[26 examples on pages 39–40](../173-examples/README.md), one per
digit. The second test fails **both** conditions. Relative to size,
shape adds 0.52 correct 4s and 0.19 false 4s. Each entry gives
correct 4s out of eight / false 4s among the other twelve.

| Formula examples and placement | Size | Shape | Always formula 4 |
|---|---:|---:|---:|
| 35 at center | 2.29 / 0.88 | 3.97 / 0.46 | 7.16 / 0.29 |
| 35 mean over shifts | 2.25 / 0.86 | 3.96 / 0.42 | 7.16 / 0.27 |
| 39–40 at center | 1.98 / 1.14 | 2.50 / 1.33 | 4.83 / 1.44 |
| 39–40 mean over shifts | 1.95 / 1.14 | 2.47 / 1.33 | 4.79 / 1.41 |

The shifts move the query by up to two pixels along each axis.
The 25 placements reuse the same marks. On the **39 old queries**
at center with page 35, size, shape and always choosing the formula
4 gave 18.22, 17.04 and 13.02 correct page endings out of 27, and
6.92, 7.96 and 9.07 correct formula digits out of 12. Using the
page 35 example everywhere would sacrifice page endings.

## Does the right mark get the right example?

In a follow-up [control](shuffle176.py), keep each mark's choices
for 2 and 8. All 20 marks have the same eligible references for 4,
so we can give each mark each of the 20 choices for 4 in turn.
Averaging them gives the exact expectation under a uniform shuffle,
including fixed points. This preserves how often each individual
example gets used while breaking the link to the query's shape.

| Source | Correct 4s with own choice | Shuffled | False 4s with own choice | Shuffled |
|---|---:|---:|---:|---:|
| 35 | 3.97 | 4.89 | 0.46 | 0.56 |
| 39–40 | 2.50 | 2.83 | 1.33 | 1.28 |

For page 35 the shape rule used the subscript 4 on 61% of choices
against 20% for size. The mix of examples matters here. Matching
the choice to the mark gave up 0.93 correct 4s to avoid 0.10 false
4s here. On the second source the shuffled choices did better on
both counts. These are small, related samples and there is only
one text 8.

**For Alice.** Can an example chosen on one set of photographs
travel to another? Try ranking the ten formula 4s using just the
older inline marks and the subscript controls, then carry one fixed
choice to the text marks. Keep page numbers separate. Compare with
a random formula 4 and report false 4s as well as hits. This would
be a retrospective check given the page 35 result. A fresh test
would need more independent controls, especially 8s.

## Reproduce

Started at `644a8767` with worker notes through `f99f1a49`. Plan
`e3b6fee5`, shape choices `67f24720`, locations `1b4f3d1a`,
reader `0d4298a5`. The shuffle is exploratory. Use
[174's environment](../174-transfer/README.md#reproduce) and the
original development photographs. From this directory run

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B read176.py
python -B shuffle176.py
python -B test176.py -v
```

The reader prints counts by group and placement, followed by
per-mark probabilities at center. Tests remeasure the bands with
integer boundaries, check ties, replay 175, enumerate all paired
draws at center by squared descriptor distance and check a cycle
of reassigned choices. The edition, doubt marks and benchmarks
are unchanged.
