# Study 188 · Reading from a parallel passage

**Three examples from the other page let the reader recover 14
of 15 indices on pages 83 and 86**, up from 6 with one example
of each digit from pages 35 and 40. The reader needed to know
which three indices occurred in the parallel passage. It could
assign their names from the ink and then read each target on its
own, including all three occurrences of 22. There was no 22 among
the examples.

This is a small retrospective test on the 1929/30 development
photographs. The passages and boxes are supplied. Their readings
are working labels. All the targets have only 1s and 2s.

## What the parallel supplies

* On [83.09](../../../edition/pages/p083.md) use the three
  complete pairs **after** the arrow, in order 11, 21, 12.
  The last 22 is clipped. The four targets precede the arrow.
* On [86.09](../../../edition/pages/p086.md) the clause expressing
  `A₁₂ ∧ A₂₁ → A₁₁` supplies 12, 21, 11. The four targets are
  the numeric pairs on 86.10–11.

In each passage the unordered set is 11, 12, 21. Assign the
three names, then compare left digits with left and right with
right. At each position average similarity to the two examples
of 1 and compare with similarity to the one example of 2. Thus
21 supplies the left 2 and 12 supplies the right 2. This lets
the same answer occur twice. [187](../187-inventory/README.md)
had to require one of each index to get all eight originals
right with the older examples.

| Target boxes | Count | Older examples | Same page | Other page |
|---|---:|---:|---:|---:|
| Two original groups | 8 | 5 | 8 | 8 |
| Remaining eligible pairs on 83 and 86 | 7 | 1 | 5 | 6 |
| Total | 15 | 6 | 13 | 14 |

Both parallel sources got all three 11s and all three 22s right.
The older examples got zero and two respectively. On 83.02 the
local examples gave 22 for 12. Both sets of examples gave 22 for
21 on 86.22. On the two further 12s on 93.05, all methods got
both right. I count those once, outside the comparison of pages.

## How much did the reader have to be told?

The [first run](plan.md) supplied all three names. In a
[follow-up](labels-plan.md) I shuffled the three examples
and supplied only the set of possible names. The reader ranked
all six assignments by summed similarities to 1 on 35.11 and
2 on 40.03a. No target scores entered that choice. It then used
the inferred names to [read the opposite photograph](parallel188.py).

| Source | Opposite targets | Correct with inferred names | Expected correct with random names |
|---|---:|---:|---:|
| 83.09 | 10 on 86 | 9 | 1.83 |
| 86.09 | 5 on 83 | 5 | 1.00 |

The reader named both trios correctly with each of the eight
denominator 2s on page 40. I expected at least one failure.
Pointing out the 11, 12 or 21 beforehand added nothing here.
Averaging over the eight denominators gave 8/8 on the opposite
originals. Averaging over the six possible namings gave 1.5/8.
These are repeated readings of the same examples. A wrong
assumption about the source inventory could propagate to every
target.

## What if we just match anonymous pairs?

Remove all names and shuffle both sides separately. Compare the
three source boxes to the four targets using the mean similarity
of corresponding halves. Each example can pick the nearest
target, keep only mutual nearest neighbors, or take part in the
best of 24 assignments to distinct targets. This last rule
presumes all three have a match.

The distinct assignment found **5/6 local links** including
both 11s and **4/6 across pages**, meeting the [prediction](plan.md). The
unmatched target was 22 on 83 and **12** on 86 with local
examples. On 86 the 12 from line 9 matched 22 on line 11
(0.664) ahead of 12 on line 10 (0.477). Opposite-page
examples left 22 out on both pages but exchanged 11 and 21
on 86. The local advantage reversed with the cut two pixels
right or with separate components (5/6 local against 6/6
across pages in both cases).

Repeat [187's substitutions](../187-inventory/plan.md).
In eight controls one target changes handwriting but keeps
its label. In 24 simulations the substitute repeats another
index. This leaves 54 queries with a match and 18 without
one. Either copy of a repeated index counts as a hit.

| Source and rule | Control hits /24 | Hits /54 | Wrong /54 | Skips /54 | False links /18 | Hits on untouched ink /54 |
|---|---:|---:|---:|---:|---:|---:|
| Same, nearest | 14 | 40 | 14 | 0 | 18 | 36 |
| Same, mutual | 13 | 38 | 9 | 7 | 7 | 34 |
| Same, distinct | 19 | 41 | 13 | 0 | 18 | 34 |
| Other, nearest | 15 | 41 | 13 | 0 | 18 | 31 |
| Other, mutual | 12 | 35 | 8 | 11 | 5 | 25 |
| Other, distinct | 18 | 43 | 11 | 0 | 18 | 33 |

With local examples mutual matching beat the planned 30 hits
but exceeded the limit of six false links. It found 25/27
available on 83 and 13/27 on 86. The substitute comes from the
opposite photograph. Of the 35 mutual hits with opposite-page
examples, ten point to the substitute itself.

## Why leave 86.22 open?

The [edition](../../../edition/pages/p086.md) describes the
second digit of `A₂₁` as a short thick stroke. In a follow-up
I held this stroke fixed and changed the cut on the **second 1
of the example 11** after the arrow on 83.09 (left coordinate
1286). The vertical cut lost 37 of its 537 ink pixels. Restoring
the full component raised its similarity to the short stroke
from 0.540 to 0.634. The other 1 gave 0.571 and the 2 gave 0.600.
The advantage of 2 over the mean for 1 changed from +0.0447
to −0.0024. That alone switched 22 to 21. All four cuts of the
target gave identical right halves. The new decision is close
to a tie.

| Split used throughout | Other page correct /15 | Same page correct /15 | Older examples /15 |
|---|---:|---:|---:|
| Primary | 14 | 13 | 6 |
| Two pixels left | 13 | 11 | 5 |
| Two pixels right | 14 | 13 | 8 |
| Components where separable | 15 | 13 | 8 |

**For Alice.** What happens when the argument predicts the wrong
trio? Replace one example by a different occurrence from that
page, including 22 and duplicates. Compare the cost on the
opposite page with same-label swaps. Can agreement between cuts
or views identify a bad source before reusing it? A mistake in a
parallel can affect many otherwise independent readings.

## Reproduce

Started at `8d5d5597`, worker through `f99f1a49`. Plans
`966c3798` and `aa05ac7a`. Use [187's environment](../187-inventory/README.md#reproduce)
with original 1929/30 development photographs. From here run

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B parallel188.py
python -B labels188.py
python -B test188.py -v
```

Use [162's boxes](../162-count/matrix.tsv), [185's cuts](../185-numbers/numbers185.py)
and cosine similarity averaged across square and aspect-preserving
gradient views. Leave ties within 1e-10 open. [Naming](labels188.py)
prints all six assignments in manuscript order for checking.
[Tests](test188.py) replay with squared distances and verify
shuffles, substitutions, ties and the single-stroke change.
No edition or benchmark changes.
