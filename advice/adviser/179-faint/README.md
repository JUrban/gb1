# Study 179 · Faint ink in the second half on 40.03

**Lowering the ink threshold did not rescue the second 2.** The
[edition](../../../edition/pages/p040.md) notes that its top is faint.
I varied only the extraction of the reference digit. The first 2 on
that line gave **88.9–91.7%** correct on list 2s across seven settings.
The second gave **0–3.5%**. None of these settings closed the gap.

These percentages measure how useful the two examples were for
reading **other** digits. Both halves on 40.03 have agreeing readings.
This experiment gives no reason to change either transcription.

## Where the extra ink went

The [ink routine](../../../src/ink.py) finds dark pixels above a
high threshold and follows connected strokes down to a lower one.
On the rectified page the thresholds were 0.3686 and 0.2027 in local
darkness units. The [plan](plan.md) called for multiplying both by
0.75 and gaining at least 25 points on list 2s with the second example.
It lost 3.47 points. Changing just the upper 15 rows of its 31-row
[box](../173-examples/examples.tsv) gained only 0.17 points.

| Example and change | Ink pixels top / bottom | List 2 right % | Wrong % | Skip % | Of all list 2s, called 4 % | True 4 right % | Wrong % | Skip % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| First, default | 267 / 366 | 91.67 | 6.94 | 1.39 | 0 | 78.45 | 1.10 | 20.44 |
| First, both at 75% | 290 / 383 | 90.97 | 7.64 | 1.39 | 0 | 78.45 | 1.10 | 20.44 |
| Second, default | 176 / 334 | 3.47 | 64.06 | 32.47 | 35.42 | 78.45 | 1.10 | 20.44 |
| Second, both at 75% | 199 / 352 | 0 | 68.75 | 31.25 | 40.10 | 71.83 | 1.10 | 27.07 |
| Second, top only | 199 / 334 | 3.65 | 65.28 | 31.08 | 36.63 | 71.83 | 1.10 | 27.07 |
| Second, bottom only | 176 / 352 | 0 | 67.53 | 32.47 | 38.89 | 78.45 | 1.10 | 20.44 |

Counts are after removal of small components in the original frame.
In **all eight** boxes, lowering only the high threshold left the raw
mask unchanged. Lowering only the low threshold gave exactly the same
mask as lowering both. The extra pixels were already connected to
strong ink at the relaxed low cutoff.

In the photograph the upper part of the second 2 looks like a faint
diagonal below the fraction bar. The standard mask already contains
a diagonal reaching the top edge of the box. The crop leaves open
whether part of the stroke is lost beyond that edge. In an exploratory
[contact check](contact179.py), I followed the main lower component
with eight-way connectivity into a window extending 12 rows above the
box. At the default threshold it reaches two pixels on the first row
and none above. At 87.5% and below it joins the bar. At 75% this
connects five pixels on the first row to 313 above. The first 2
never joins the bar in this window. Pixels above the box were always
excluded from recognition. Following the whole connected component
would risk importing the bar.

## All eight examples

Expected percent of list 2s read correctly at the recorded boxes.
Column headings multiply both thresholds. The numbered positions
are [173's table indices](../173-examples/README.md) on page 40.

| Reference | 50% | 62.5% | 75% | 87.5% | Default | 112.5% | 125% |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | 27.6 | 43.9 | 52.1 | 62.5 | 64.4 | 64.4 | 64.4 |
| 4 | 16.3 | 22.0 | 7.8 | 13.4 | 22.0 | 32.5 | 41.0 |
| 5 | 67.4 | 90.3 | 89.2 | 91.1 | 91.1 | 89.6 | 89.9 |
| 13 | 22.4 | 22.7 | 32.1 | 33.2 | 25.0 | 44.1 | 44.1 |
| 16 | 55.4 | 55.7 | 56.6 | 56.6 | 55.9 | 56.2 | 39.8 |
| 17 | 11.1 | 20.8 | 25.0 | 24.3 | 30.4 | 16.0 | 30.6 |
| 40.03a | 91.3 | 91.3 | 91.0 | 88.9 | 91.7 | 91.7 | 89.4 |
| 40.03b | 0.0 | 0.0 | 0.0 | 0.0 | 3.5 | 0.0 | 0.0 |

At 75% six of eight examples lost accuracy. Mean list accuracy fell
from 48.0% to 44.2%. Averaging 25 placements of the scored boxes,
the change was 48.7% to 44.0%. For the two examples on 40.03
the list accuracy at default and 75% repeated to two decimals under
that averaging. True 4 errors fell on average from 2.64% to 1.06%,
entirely because position 17 improved. True 4 skips rose from 21.9%
to 24.7%.

## Scope and next check

I kept [178's scoring](../178-list/sources178.py), including equal
weight for its eight overlapping trials, the fixed 4 from position 2
and the same draws of 8. The scored set contains just eight list 2s
and eight 4s on familiar development photos with supplied locations.
The examples on 40.03 were chosen for their extreme results. The
reader can answer 2, 4, 8 or skip. The edition and benchmarks
are unchanged.

**For Alice.** The first 2 bends back at the top where the second
shows a diagonal. Does that bend help the reader recognize other
list 2s? Try hiding the top quarter of each of the eight reference
digits, with a bottom-quarter control. Keep the original frame
during resizing to separate losing a stroke from rescaling the
rest. Report whether 40.03a loses more than 40.03b and whether the
same pattern holds for position 5, the other strong example.

## Reproduce

Started at `5b59b29b`, worker through `f99f1a49`, plan `052c11de`,
reader `72bee97c`. Use [178's environment](../178-list/README.md#reproduce)
and development photographs. From this directory run

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B faint179.py
python -B contact179.py
python -B test179.py -v
```

The reader prints ink counts and all outcomes for every setting.
The tests independently propagate the thresholds with SciPy, check
the half-box substitutions, replay 178 and enumerate reference draws
using squared distances for all 88 centered comparisons and all shifts
of the main pair at default and 75%.
