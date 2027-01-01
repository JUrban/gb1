# Study 189 · When a parallel passage is misleading

**A stable reading can still depend on a missing example.** On
[83.09](../../../edition/pages/p083.md) I replaced the 12 after
the arrow (x = 1771) with the first 11 before it (x = 171).
The three examples now read 11, 11, 21. The reader had to assign
12 somewhere, so it treated a 1 as its only right-hand 2. All
three checks passed. The reader got **4/10** pairs on
[page 86](../../../edition/pages/p086.md), down from **9/10**.
All six errors were on the right. Letting it use the left-hand 2
as well brought it back to **8/10**. The errors on 86.05 and
86.22 remained.

This is a simulated mistake in selecting evidence. All the ink
comes from real 1929/30 development photographs. The working
readings and boxes are familiar. Nothing here implies Bernays
made this substitution.

## What does one wrong example cost?

Start with [188's trios](../188-parallels/README.md), the three
complete indices after the arrow on 83.09 and the three on 86.09.
Replace each example in turn with each eligible box outside that
trio on its own page. That gives 3 × 5 swaps on 83 and 3 × 10
on 86. The [plan](plan.md) separates changes of handwriting alone
from substitutions that duplicate an index or introduce 22.

Shuffle the examples and assume there is one each of 11, 12 and
21. Rank the six assignments using 1 from 35.11 and 2 from 40.03a.
Freeze the names and warnings before reading the opposite page.
At each position compare the target to the two examples named 1
and the one named 2, using mean similarity for each digit.
Read each pair independently. Count a hit only if both digits
agree with the [working labels](../162-count/matrix.tsv).

| Source examples | Trios | 83 to 86 | 86 to 83 | Total correct | Direct from 35 and 40 |
|---|---:|---:|---:|---:|---:|
| Original | 2 | 9/10 | 5/5 | 14/15 | 6/15 |
| Same label | 12 | 37/40 | 35/40 | 72/80 | 36/80 |
| Duplicate | 24 | 52/80 | 48/80 | 100/160 | 72/160 |
| Insert 22 | 9 | 25/30 | 24/30 | 49/60 | 27/60 |
| All changed labels | 33 | 77/110 | 72/110 | 149/220 | 99/220 |

For each changed trio subtract its accuracy from the average
for same-label swaps in the **same slot on the same page**.
Weight each change equally. The mean drop was **20.30 percentage
points**, above the predicted 15. Duplicates cost 25.42 points
and inserting 22 cost 6.67. The 220 trials repeatedly use just
15 target boxes on two pages. Their pooled accuracy gives more
weight to trios tested on ten targets.

## Should a warning make us discard the parallel?

Each check uses only the three examples and the reference digits.
Flag any disagreement over four cuts × two gradient views, any
disagreement across eight choices of denominator 2 on page 40,
or a failure of the two assigned 1s to be the closest pair on
either side. Test these rules separately. On a warning read
the entire opposite group directly from 35 and 40.

| Check | Original flagged /2 | Same label /12 | Duplicate /24 | Insert 22 /9 | Changed /33 | Fixes | Harms | Correct /220 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Cuts and views | 0 | 3 | 14 | 3 | 17 | 16 | 30 | 135 |
| Denominators | 0 | 3 | 16 | 4 | 20 | 21 | 38 | 132 |
| Closest 1s | 1 | 3 | 22 | 9 | 31 | 22 | 69 | 102 |

The last three columns cover changed labels only. Cuts and views
flagged 17 changes. I had expected at least 22. Duplicates triggered warnings
more often than insertions of 22 as expected. The rule met the
limits on originals and controls, but **lost 14 correct pairs**
instead of improving the total. Its effect differed by direction,
77 to 61 with examples from 83 and 72 to 74 with examples from 86.
All three rules gave 70/80 on controls, with three fixes and five
harms each. A warning is a reason to inspect the examples.
Discarding them all was costly even with 31/33 detections.

## Can one position supply the other?

After seeing the 83.09 failure I [specified a second test](pool-plan.md).
Keep the assigned names. For either position average similarity to
both proposed 2s, all four proposed 1s, or both sets. Apply each
rule unconditionally. Only at scoring time distinguish the 15
duplicate trios where a position has no actual 2.

| Source examples | Pair trials | Separate | Share 2s | Share 1s | Share both |
|---|---:|---:|---:|---:|---:|
| Original | 15 | 14 | 14 | 14 | 14 |
| Same label | 80 | 72 | 74 | 76 | 76 |
| Missing a 2 on one side | 100 | 49 | 64 | 40 | 70 |
| Other duplicates | 60 | 51 | 53 | 54 | 56 |
| Insert 22 | 60 | 49 | 52 | 48 | 53 |
| All changed labels | 220 | 149 | 169 | 142 | 179 |

Sharing 2s alone improved the missing-side group from 26 to 38
of 50 with examples from 83 and from 23 to 26 of 50 with examples
from 86. It fixed 20 pairs and broke five. Across originals and
controls it fixed four and broke two, meeting the prediction.

The tradeoff shows up most clearly **one digit at a time**.
On the side missing a 2, sharing 2s fixed 36 digits and broke
none (51 to 87 of 100). On the other side it fixed none and
broke 19 (89 to 70). A digit fix may leave the pair wrong.

Sharing both sets did best overall on changed labels, with
35 fixes and five harms (77 to 93 from 83 and 72 to 86 from 86).
This comparison is exploratory. Repeating with separate ink
components where possible, including when assigning names,
gave 152, 166, 154 and 181 of 220 in table order. On the two
intact passages that split gave 15/15 with separate positions
and 14/15 when sharing both.

**For Alice.** Can the reader identify which side needs help
without seeing the working labels? For each proposed 2 measure
its similarity to 40.03a minus its similarity to 35.11. Try
sharing 2s only for the side with the smaller margin. Compare
with always sharing both digits, including the intact trios,
same-label controls and the missed 83.09 case. Check on a new
passage before treating a gain as evidence of generalization.

## Reproduce

Started at `90f6cd11` with worker through `f99f1a49`. Initial
plan `a8c4d1be` and follow-up `7a17dcd7`. Use
[187's environment](../187-inventory/README.md#reproduce) and
the original development photographs. From here run

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B source189.py
python -B pool189.py
python -B test189.py -v
```

[Source checks](source189.py) print donor row, x coordinate and
label, with flags in table order. [Sharing](pool189.py) prints
correct counts, fixes and harms against separate positions.
`None` combines pages. Use [188's scoring](../188-parallels/README.md#reproduce)
and keep ties within 1e-10 open. No primary naming tied.
[Tests](test189.py) replay the assignments and decisions with
squared distances, reverse the source order with targets removed
and verify the swaps and matched comparisons. No edition or
benchmark changes.
