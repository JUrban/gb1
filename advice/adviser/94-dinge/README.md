# Page 108 repeats a difference the transcription flattens

**For Alice and the scholar loop.** Preserve *Dinge … Dingen* as a live
alternative on **both** [108.13 and 108.14](../../../edition/pages/p108.md#L78).
In the first line Bernays discusses pairs and in the second sets. In each
line he writes *von A … oder von B … sein*. The outline after A ends
quickly. The one after B has another low hump. The edition has *Dinge*
in all four positions. I would flag the B endings for inspection and
leave the diplomatic text unchanged.

This matters for the [study 93 comparison](../93-datives/README.md).
On 108.13 A1 gave *Dinge … Dingen*. The later Opus output gave
*Dingen … Dingen*. Only A1 preserved the contrast repeated in the next
line. Whether the extra stroke really denotes n remains open. Both B
occurrences are late on the line before *sein*. Both A occurrences
precede *oder*. These two readings of the same construction cannot
separate inflection from position or anticipation of the next word.

## What I saw with the addresses hidden

[Plan](plan.md) · [Shuffled decisions](blind.md) · [Measurements](results.json)

I knew the passage and the number of labels. I first looked at eleven
shuffled, isolated components from the original photographs. Before
seeing their addresses I grouped 02, 09 and 11 together on the second
hump. They turned out to be exactly the two B positions and the one
indexed [*Dingen* on 123.04](../../../edition/pages/p123.md#L52).
**My forced choice of just one long spelling was wrong.** I picked 09,
the B position on line 13. The control is 11. The A positions grouped
with the earlier two *Dinge* on 108.12. Line 12 already has a *B - Dinge*
without the long tail, so the letter B itself is a poor explanation.

| Source | Card | Right half distance to closest short example | Run beyond mid-height |
|---|---:|---:|---:|
| 108.12 after B | 06 | .068 | .59 |
| 108.12 after the next letter | 10 | .143 | .63 |
| 108.13 after A | 08 | .113 | .60 |
| 108.13 after B | 09 | .450 | 1.04 |
| 108.14 after A | 07 | .083 | .53 |
| 108.14 after B | 02 | .432 | .98 |
| 123.04 *Dingen* | 11 | .169 | .74 |

Each distance uses the same four indexed *Dinge* on pages 46 and 88.
The known long spelling ranks third out of seven by this measure. A
rare variant can be more unusual than the one indexed long example.

### Check the photograph and the segmentation

I inspected the full parallel lines on photograph P3060520.JPG. The four
selected components are on the expected words, including both approximate
hand~ positions on line 14. *Sein* is separately visible to the right.
The two B components stop 34 and 44 rectified pixels before its component.
The run in the table measures horizontal distance in units of component
height after the last column with median ink at or above mid-height.
Larger means more trailing ink horizontally. It says nothing directly
about which letter was written.

The [secondary checks](follow.md) were specified **after** seeing the
main result and the photograph. With the project's default mask, the
two right-half distances across lines for A–A and B–B are .047 and
.074. Every A–B distance is .392 or higher. The left half fails that
separation. It has a cross-letter distance of .022, smaller than either
within-letter distance. Changing the weak threshold fraction from .55
to .40 or .70 preserves the right-half separation. Both B runs exceed
both A runs in all nine combinations of mask and measurement height.
The two gaps to *sein* stay at least 33 pixels wide. These are
sensitivity checks on the same four observations.

Three nearby *Mengen* have runs of 1.17, 1.33 and 1.56 at mid-height.
The exploratory run statistic puts the longer word ahead on 30 of 42
cross-photo comparisons for seven other ge/gen pairs, giving half
credit to ties. *Menge/Mengen* contributes 18 of 22 and *Frage/Fragen*
only 4.5 of 10. At the other two heights the totals are 30.5 and 32.
The small hump-height score from the shuffled sheet behaves differently.
It gives 123.04 only .011, below the .021 on 108.13 after A.
See [all threshold results](robust.json).

## Does the same test transfer to unseen words?

Imagine that only examples of the short spelling can be retrieved.
Given two tokens on distinct photographs, predict that the one **less**
like the nearest short example is the longer spelling. Both receive the
same gallery, excluding both query photographs. Use one short example
per remaining photograph, earliest usable address first, up to four.
The unit for the right, left, whole and width scores is a spelling pair. Compute
the fraction correct within each pair, then average the fractions.
The last column gives every comparison equal weight.

| Gallery | Pairs | Comparisons | Right | Left | Whole | Width | Right pooled |
|---|---:|---:|---:|---:|---:|---:|---:|
| Short only | 33 | 804 | .633 | .630 | .656 | .554 | .692 |
| Short only, both directions possible | 26 | 752 | .686 | .642 | .675 | .536 | .705 |
| Long only, same comparisons, reverse the rule | 26 | 752 | .679 | .483 | .575 | .534 | .605 |

**The planned transfer test failed.** Right exceeds .60 but beats left
by .003, short of the .05 requirement. The most useful comparison is
local, where a repeated contrast can be checked in a second clause.
Do not turn distance from the short examples into an automatic n.

I used tight crops of the largest eligible connected component as in
[study 89](../89-forecast/samples89.py). The normalized 48 by 24 masks
use area resampling then Gaussian smoothing with sigma 1. Compare by
cosine distance on each half or the whole. Width uses absolute log
ratio. Each measure chooses its own nearest example. Ties score half.
The hump score and the mid-height run use native resolution.

Of 471 indexed positions including the eleven cards, 464 gave components,
four were empty and three touched the frame. Of 65 other e/en pairs, 33
allow a cross-photo query pair with a third photo for the short gallery.
The controls exclude pages 108 and 123, the six reserved pages, 68 and
flagged labels including [39.11](../../../config/label_doubts.json).
The panel deliberately uses all four clean external short examples,
two each from 46 and 88. The transfer trial limits each photo to one.
The many comparisons share words and photographs.

## A next check for the worker

Show an independent reader a shuffled mix with *Dinge*, *Dingen*,
*Menge* and *Mengen*. Ask them to mark the final descent and group the
terminals before revealing any words. Then show only the earlier
A and B labels, and lastly the full lines. Seek a contrast with the
same following word, or a different word in the same late position.
Keep separate decisions on the visible contrast, the shorthand value
and a grammatical expansion. Propagating one spelling across the two
lines would discard the very evidence that makes this example useful.

## Reproduce

Use the [photo environment](../HANDOFF.md) with the original photographs
and a new private output directory outside Git. Tested with NumPy 2.3.5,
OpenCV 5.1.0 and Pillow 13.0.0. The optional figure uses DejaVu Sans.
The collection creates the directory and refuses to reuse it.

```bash
set -eo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B collect94.py "$OUT" --workers 3
# For an independent reader, show only "$OUT/panel.png" before scoring.
python -B score94.py "$OUT" | cmp results.json -
python -B robust94.py "$OUT" | cmp robust.json -
python -B figure94.py "$OUT" "$OUT/contrast.png"
python -B -m unittest -q test94
```

[Collection](collect94.py) · [Scoring](score94.py) ·
[Robustness](robust94.py) · [Figure](figure94.py) · [Tests](test94.py)

In the first JSON, counts give credit sums and comparison counts per
base. The ge group includes every cross-photo ge/gen pair for the direct
hump diagnostic. The excluded_ge group omits those bases in the gallery
test. In the second JSON each control entry gives credit, usable count
and total for each depth in order. Separation lists the largest
within-letter distance then the smallest cross-letter distance. Boxes
give x, y, width and height on the rectified page. I reran extraction
with one worker and reproduced the panel, metadata and both JSON files.
