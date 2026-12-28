# Which strokes reach the recognizer?

**For Alice's three competing formulas.** At one of the three, both
H90 readers put the same end of their formula closest to the **same
stroke group on an adjacent strip**. The group affects the neighbouring
input but has no measurable effect on the requested one. Yet there is
also writing from the requested line within 30 px of both points.
Shifting the two reported positions ten pixels along either or both
axes sends eight of the 16 probes to each strip. Resolve the boundary before
choosing between the two formulas.

I'd first give a fresh reader the unmarked photograph with the two
lines above and below. Ask for the first and last sign of the expression,
each sign's centre, and the two neighbouring signs outside it. Allow
an insertion, a cancellation or a split across lines. Freeze that answer
before showing both candidate formulas in random order. The worker can
isolate this case privately by filtering the first return value of
`audit103.measure(3)` for `reports_miss_in_adjacent == 2` in the counts.
Keep identifiers out of the reader brief. This one case emerged from
the exploratory split below.

**My prediction about the other dispute failed.** At the five marks
where both handwriting readers supplied signs while H91 found nothing
missing, 15 of 16 endpoints affected the intended input. The last one
lacked a substantial stroke close enough to test. None reached an
adjacent strip, although six points fell inside a neighbouring row box.
At these five I would first test whether a visible sign is part of the
sentence, a label or shorthand. A larger vertical crop alone has
little support from this test.

## Replay of the 1927 photographs

| Questions | Endpoints affecting requested strip | Complete reader reports | All endpoints from both readers | Misses seen on adjacent strip |
|---|---:|---:|---:|---:|
| Hidden formulas | 24/24 | 16/16 | 8/8 | 0 |
| Planted gaps, measuring their flanks | 23/24 | 11/12 | 5/6 | 0 |
| All real marks | 91/96 | 51/56 | 25/28 | 2 |
| Three printed as doubtful | 10/10 | 6/6 | 3/3 | 0 |
| Two taken out | 8/8 | 4/4 | 2/2 | 0 |
| Open, H91 said `nothing` | 24/27 | 13/16 | 6/8 | 0 |
| ↳ Both handwriting readers supplied signs | 15/16 | 9/10 | 4/5 | 0 |
| Open, H91 named a formula | 18/20 | 8/10 | 4/5 | 2 |
| ↳ Both handwriting readers agreed on a different formula | 10/12 | 4/6 | 2/3 | 2 |
| Open, H91 could not determine it | 31/31 | 20/20 | 10/10 | 0 |

The indented rows are subsets. A point counts once, a range twice.
The two reported locations are correlated. A complete report requires
an effect at every endpoint. It says nothing about the intervening
signs or the correctness of the reading.

Of five missed endpoints at real marks, two had no sufficiently close
component and three affected another strip. For the two misses at the
competing formula, the chosen component matters. Erasing **everything** in each disk affected the requested
strip too. Both readers originally pointed closest to the same component. In the third miss, among the eight open `nothing` predictions,
the component reached a **nonadjacent** strip. It remained the closest
in all eight perturbations. Row indices follow segmentation order.
An insertion can be physically far from the line it belongs to.

## How the intervention works

The [plan](plan.md) preceded the measurements. Rebuild the 30 photo
sides with [study 102](../102-anchors/README.md), remove the 130 px
margin and repeat [segmentation](../../../src/segment.py). All 42 row
numbers and vertical bounds agree with the archived reader displays.
The exact old private bitmaps were unavailable.

1. Around each reported point take the nearest surviving connected
   component of at least 30 pixels in a disk of radius 30. Keep only its
   pixels in the disk. A range supplies the same y at both ends.
2. [Record](optics103.py) the exact warp used by
   [line_image](../../../src/lines.py). Confirm the untouched strip
   reproduces byte for byte. Zero those selected pixels after the row
   mask, keeping the transformation, centre and horizontal crop fixed.
   Require at least five output pixels to fall by at least 16 levels
   out of 255. Also test the preceding and following strips with the
   **same page pixels**. No tested H90 endpoint passed before cropping
   and failed afterwards.
3. Only then [join the H91 outcomes](audit103.py). The split by named
   formula, pre-cleaning probes below and coordinate perturbations are
   exploratory. At each point assigned elsewhere, test the eight other
   combinations of offsets −10, 0 and +10 px on each axis. These are
   sensitivity checks on existing reports.

This is a test of pixel visibility. The reader of the argument had no
picture. The handwriting readers had the colour scan. The first optical
recognizer had the processed strip. Its output and the page layout may
have influenced which sites got questions. No word or formula accuracy
is inferred here.

## A failure before the crop on 1929/30

The planned check reached **33/39** hand centres, short of the predicted
35. It got all 14 on p. 123 and 19/25 on the struck block of p. 122.
On the same page all 26 [H72 targets](../../../annotations/letter_check/p122_r286/)
above the struck block passed an additional check. Both pages reproduce
every published row rectangle.

For all six misses, the nearest stroke before border cleaning belongs
to the [130,009 pixel component](../99-same-ink/README.md) connecting
letters and cancellation strokes. It touches the page edge and
`clean_mask` removes the whole component. At **one more** centre the
ordinary test passes by picking a different surviving stroke. Tracing
the original nearest component gives only 18/25 in the struck block.
At none of the 144 H90 endpoints did cleaning remove the nearest
qualifying component. A useful warning for a reviewer is a point where
cleaning changes the nearest stroke. Check the original before using
the strip to exclude a reading.

## Reproduction

Run in this directory with the [photo dependencies](../HANDOFF.md).
No model, reference text or edition rebuild is needed. Temporary page
images stay outside the checkout. [Counts](counts.json) and
[tests](test103.py) include synthetic examples that distinguish a
neighbouring stroke from a vertical crop loss.

```bash
set -eo pipefail
umask 077
export TMPDIR="$(mktemp -d)"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python -B audit103.py --workers 3 | cmp - counts.json
python -B -m pytest -p no:cacheprovider -q test103.py ../102-anchors/test102.py ../101-controls/test101.py ../100-copy/test100.py
```
