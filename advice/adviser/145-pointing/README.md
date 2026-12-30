# Study 145 · Can the scholar point at just three examples?

**Keep a wide view when a letter's position is uncertain.** On 147
Bernays diagram letters with three simulated answers, a wide view
centred automatically on the ink got **82** right. A narrow reader
using the three hand points and automatically finding letter bodies
elsewhere got **86**. Moving each point by at most two half-scale
pixels gave an average of **82** over 125 placements. Only seven
matched the 86. Pointing at the three examples alone while leaving
the other letters at fixed offsets hurt both readers.

[Plan before scoring](plan.md) · [Earlier result](../144-centre/README.md)
· Worker through [H113](../../../notes/NOTEBOOK.md), revision
[f99f1a49](https://github.com/JUrban/gb1/commit/f99f1a49).

## Hold the questions fixed

Start from the same 157 term positions on three photographs of
1929/30, pages 47–51. Ask about 47.16a right (M), 49.16a left (S)
and 51.11b left (A), chosen by the full-window rule in 144. Simulate
the archived name for each, then reread the manuscript with all
three examples. Use 144's same 147 recipients, omitting the union
of all ten sites it asked about. **Only 99 of the 147 can be right**
with these replies. B and P are missing. The full and narrow windows
are 45 and 21 columns wide at half scale. Scores count agreement on
letter names, ignoring complement bars.

| Where the examples come from | Where to look for other letters | Full /147 | Narrow /147 |
|---|---|---:|---:|
| Fixed offsets | Fixed offsets | 79 | 69 |
| Three hand points | Fixed offsets | 75 | 62 |
| Fixed offsets | Hand points | 81 | 73 |
| Hand points | Hand points | 85 | 92 |
| Ink average | Ink average | **82** | 70 |
| Three hand points | Ink average | 79 | 76 |
| Component boxes | Component boxes | 82 | 79 |
| Three hand points | Component boxes | 81 | **86** |

The rows with hand points on the other letters are diagnostics that
require extensive human help. A separate [three-point reader](compare145.py)
takes only the example names and x coordinates, the supplied sites and
the ink masks. Its answers matched the full replay exactly.

* Switching the narrow reader from offsets to three points with
  boxes fixed 23 and broke six. Excluding every row containing a
  question leaves 135 letters, with 18 fixes and six harms. Of those
  135, the M example supplied 40 correct and 17 wrong names, S supplied
  23 correct and 35 wrong, A supplied 14 correct and six wrong.
* Against the automatic wide reader centred on the ink, the same
  narrow setup fixed 12 and broke eight. By photograph the changes
  were +7/−2, +3/−3 and +2/−3. The gain came from the first photograph.
* Each of the [two archived readers](../139-one-example/README.md)
  could supply S and A. Their lookup did not cover M on the list
  page. Charge for the missing reply and the 86 drops to **43**,
  tying the automatic wide reader under the same restriction.
  The three names and the earlier hand positions are separate
  inputs. No new reader supplied both in this experiment.

## Why the 86 is fragile

After scoring I checked which example mattered. In half-size pixels,
the automatic boxes placed M, S, A at (250, 276, 850). The earlier
[marks](../144-centre/clicks.txt) were (251, 276, 852). With narrow
windows and boxes at the targets, changing only M raised 79 to 83.
Changing only A gave 84. Changing both gave 86. S stayed put.

The [sensitivity check](jitter145.py) independently shifts each of
the three hand points by every integer in a small range. Each triple
of shifts applies to all targets. Target positions stay automatic.
The last column averages each example's similarity over all its
positions **before** choosing a name.

| Reader and target method | Shift radius | Choices | Mean /147 | Min–max | Average similarities first |
|---|---:|---:|---:|---:|---:|
| Narrow, boxes | 2 | 125 | 81.99 | 71–86 | 84 |
| Narrow, boxes | 5 | 1,331 | 71.62 | 30–86 | 81 |
| Full, ink average | 2 | 125 | 79.68 | 77–84 | 81 |
| Full, ink average | 5 | 1,331 | 79.02 | 73–85 | 82 |

These ranges test sensitivity to placement. We have no estimate of
how a second scholar would actually distribute their clicks.

## How much depends on asking for M, S and A?

Enumerate all **122,264** choices of one letter per photograph
(31 × 68 × 58). Each trial excludes exactly its own three examples,
so the denominator changes to **154**. The second column of scores
restricts the same computation to the 2,160 choices with the original
three names in order. This restriction uses labels for analysis only.
Each cell is a mean number correct. The same three photos recur in
every trial.

| Reader, targets, examples | All choices /154 | M, S, A /154 |
|---|---:|---:|
| Full, offsets, offsets | 63.327 | 76.358 |
| Full, offsets, three points | 66.416 | 80.844 |
| Full, ink average, ink average | 68.506 | 83.211 |
| Full, ink average, three points | **69.735** | 86.239 |
| Full, boxes, three points | 69.308 | 87.353 |
| Narrow, offsets, offsets | 52.040 | 58.856 |
| Narrow, offsets, three points | 56.254 | 65.082 |
| Narrow, boxes, boxes | 63.614 | 77.897 |
| Narrow, boxes, three points | 69.486 | **88.291** |

Adding the three points to the narrow reader with boxes fixed 8.41
and spoiled 2.54 letters on average. That helped 63,553 triples,
tied 34,960 and hurt 23,751. The loss from supplying three points at
fixed offsets in the original trial also reversed on average.

A direct comparison across widths followed the planned sweep. With
three points, narrow plus boxes beat full plus ink average on 44,877
triples, tied on 15,568 and lost on 61,819. Restricted to M, S and A
the counts were 1,165 wins, 127 ties and 868 losses. This explains
why a single set of replies is a poor guide to choosing the crop.

## What the locator can do

The new method searches a wider window for a connected ink component
near each approximate letter. It takes the horizontal midpoint of
the winning box, falling back to mean ink x on 13 of 157 sites.
The [plan](plan.md) gives dimensions and ranking. Original offsets,
mean ink x and boxes missed the hand marks by 7.03, 4.54 and 5.31
half-scale pixels on average. The y positions never moved.

In a separate comparison, supply **all** labeled positions from other
photos. Full and narrow got 129 and 103 of 157 at offsets, 138 and
121 at the ink average, 134 and 126 at boxes, 148 and 150 with hand
points everywhere. The extra examples change the task substantially.

## Next test for Alice

On new development diagrams, have two readers independently point
at and name the same three examples. Give each the actual site and
a way to pass. Freeze the wide ink-average baseline. Compare it with
the narrow box reader averaging over ±2 columns at the examples.
Report how often an earlier formula changes when only the clicker
changes. Before resolving an H113 doubt, check that both readers
found the same occurrence. All tests here assume known connectives
and approximate positions on familiar pages. They cannot justify
removing an uncertainty mark.

## Reproduce

Use [132's environment](../132-proof-bars/README.md#reproduce) from
this directory. [Fixed comparisons](point145.py) and [enumeration](triples145.py)
run together in the first command after the export. The scripts read local
photos and write no images.

```sh
export OPENBLAS_NUM_THREADS=1
python -B compare145.py
python -B jitter145.py
python -B test145.py
```
