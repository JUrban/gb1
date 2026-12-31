# Study 180 · Which part of a handwritten 2 helps?

**The top bend alone is a poor explanation for the two examples on
[40.03](../../../edition/pages/p040.md).** With the first 2 as the
example, the reader recognized 91.7% of the list 2s. Hiding its top
quarter left 83.9% correct. Hiding its bottom quarter left 83.7%.
On a different strong example, position 5 of the page 40 table, the
top mattered much more.

## Hide part of the example

I used [179's reader](../179-faint/README.md) at its default ink
threshold. Only the reference 2 changes. The other examples, the
scored boxes and the scale of the remaining strokes stay fixed.
The reader chooses 2, 4 or 8 and skips ties or disagreement between
two views. Percentages average the same reference draws and eight
overlapping trials as [178](../178-list/README.md). There are just
eight distinct list 2s and eight distinct 4s. All are hand-located
on familiar development photographs separate from the examples.

The [prediction](plan.md) required hiding the top quarter to cost
at least 20 points of list accuracy and at least 10 points more
than hiding the bottom. The first 2 on 40.03 failed both conditions.
Position 5 met both, losing 33.3 points from the top and 0.9 from
the bottom. Those results persisted across 25 small shifts of the
scored boxes. The losses then averaged 8.6 and 8.0 points on the
first 2, and 30.4 and 1.0 on position 5.

Each cell below is the expected percentage of list 2s correct at
the recorded locations. The first cuts remove a quarter of the
rows at one end. The last two remove a quarter of the **ink
pixels**, averaging both orders of removal along a partial row.

| Reference on page 40 | Intact | Hide top rows | Hide bottom rows | Top by ink | Bottom by ink |
|---|---:|---:|---:|---:|---:|
| 1 | 64.4 | 28.0 | 52.8 | 16.8 | 48.4 |
| 4 | 22.0 | 0.0 | 38.5 | 4.5 | 38.7 |
| 5 | 91.1 | 57.8 | 90.3 | 57.2 | 89.3 |
| 13 | 25.0 | 48.8 | 39.2 | 18.1 | 42.4 |
| 16 | 55.9 | 3.5 | 53.8 | 0.3 | 53.8 |
| 17 | 30.4 | 7.5 | 54.7 | 0.0 | 53.8 |
| 40.03a, first | 91.7 | 83.9 | 83.7 | 81.4 | 83.1 |
| 40.03b, second | 3.5 | 0.0 | 26.6 | 0.0 | 1.9 |

The second example had little room to lose accuracy. Hiding its
bottom quarter improved list recognition but removed 201 of 510
ink pixels. Removing 128 pixels from that end gave only 1.9%.
Both changes also reduced correct readings of true 4s from 78.5%
to 66.1% through additional skips.

Across all eight examples, hiding equal amounts of ink from the top
gave fewer correct list readings than hiding them from the bottom
in every case. Here are the means across examples, in percent.

| Cut | List 2 right | Wrong | Skip | Of all list 2s, called 4 | True 4 right | Wrong | Skip |
|---|---:|---:|---:|---:|---:|---:|---:|
| None | 48.0 | 27.1 | 24.9 | 11.8 | 75.5 | 2.6 | 21.9 |
| Top rows | 28.7 | 38.7 | 32.7 | 18.1 | 75.7 | 2.8 | 21.6 |
| Bottom rows | 54.9 | 18.8 | 26.3 | 3.8 | 73.0 | 5.7 | 21.3 |
| Top by ink | 22.3 | 46.7 | 31.0 | 24.4 | 76.9 | 1.1 | 22.0 |
| Bottom by ink | 51.4 | 21.4 | 27.2 | 4.5 | 72.3 | 4.1 | 23.6 |

## Compare intact shapes

A cut introduces a horizontal edge. I also compared each intact
example with each list 2. The [reader](../166-reader/read166.py)
scores the match by adding products of normalized gradient features.
I split that sum by the cell's position in the upper or lower half
of the four-row grid. All original normalization and overlapping
blocks stay in place. Each row below gives the advantage over
40.03b averaged across the eight targets, in similarity units.

| Example | View | Upper contribution | Lower contribution | Targets with larger upper contribution |
|---|---|---:|---:|---:|
| 40.03a | Square | 0.1181 | 0.1950 | 2/8 |
| 40.03a | Preserve proportions | 0.0812 | 0.1867 | 0/8 |
| Position 5 | Square | 0.1124 | 0.2039 | 1/8 |
| Position 5 | Preserve proportions | 0.0830 | 0.1686 | 1/8 |

The lower half supplied more of **both** intact advantages in
both views, contrary to the prediction. The cuts and intact scores
answer different questions. A region can be useful for reading
many examples and still explain little of the difference between
two of them. The half-grid scores also share information through
normalization, so they cannot isolate a particular pen stroke.

## Do the scores change the answers?

In a follow-up [diagnostic](swap180.py), start with 40.03b and
replace the upper or lower group of features with the corresponding
group from a stronger example. Compare against the same competing
digits in both views. These mixed vectors are artificial. They test
the reader's decision, with no proposed change to the handwriting.

| Source of replacement | Scale | Start | Switch upper only | Switch lower only | Switch both |
|---|---|---:|---:|---:|---:|
| 40.03a | Unit length | 3.5 | 28.0 | 71.9 | 91.7 |
| 40.03a | Original terms | 3.5 | 25.9 | 80.0 | 91.7 |
| Position 5 | Unit length | 3.5 | 48.8 | 68.9 | 91.1 |
| Position 5 | Original terms | 3.5 | 33.3 | 75.0 | 91.1 |

Entries are expected percentages correct on list 2s. Restoring unit
length keeps the comparison on the normal similarity scale. Simply
adding the original terms can change the vector length. The lower
group made the larger difference either way. For 40.03a at unit
length, averaging the gain when each group changed first and when it
changed last assigns 66.1 points to the lower group and 22.1 to the
upper one. This split describes these examples and this reader.

**For Alice.** Can we choose a useful 2 before seeing any list label?
Rank the eight denominator examples by mean similarity to the other
seven using the lower group, the upper group and the full vector
separately. Average the two views. Compare each winner with a random
example on list 2s and count costs on 4s. For a check against shared
row style, repeat the ranking with the subscript 2s on 83 and 93 as
the comparison set, weighting their photographs equally.

## Reproduce

Started at `da7ead0d`, worker through `f99f1a49`. Plan `5473a537`,
[reader](bend180.py) `7fcdb1ae`. The feature substitutions were
exploratory. Use [179's environment](../179-faint/README.md#reproduce)
and original development photographs. Run from here with

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B bend180.py
python -B swap180.py
python -B test180.py -v
```

The tests reconstruct the cuts from pixel coordinates, replay intact
scores, enumerate competing draws at center by squared distances and
check both the split and the mixed scores against direct vector
products. No changes to the edition, doubt marks or benchmarks.
