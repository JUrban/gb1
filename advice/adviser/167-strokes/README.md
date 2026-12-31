# Study 167 · When a digit touches its neighbor

**Keep the original numeral crop for the premise lists.** Looking
outside the box to decide which strokes belong to the numeral can
discard part of the numeral itself. On [35.19](../../../edition/pages/p035.md#L166)
the 1 of 10 connects to the preceding premise symbol in the binary
image. The rule dropped the 1 at every placement. A simpler cleanup
inside the box helped on a different problem, the fractions on page 40.

## What counted as part of a digit?

Start with the same hand-marked boxes in all four trials. Change only
the query images. The readers, examples, proof rules and keys stay fixed.

* **Box** takes all the ink in the rectangle.
* **Small** drops each connected piece with fewer than one tenth as
  many pixels as the largest piece inside the rectangle.
* **Outside** looks beyond the rectangle by its longer side in each
  direction. Keep the portion inside for each connected piece with
  more than half its ink inside.
* **Complete**, the primary test, also restores the parts of those
  pieces that extend beyond the rectangle.

All use eight neighbors for connectivity and trim the blank edges
afterward. Outside and Complete revert to Box if nothing qualifies.
This happened on 0/350 subscript crops and 150/1,100 fraction digit
crops. The outer window lets the program follow ink into adjacent
symbols. It has no information about what those symbols mean.

## Page 35 · Premise lists

Read all 14 references with [160's loop check](../160-terminal/README.md)
and allow one premise to differ from the proof. The two left columns
give exact readings per 100 simulated changes. As in [165](../165-numeral/README.md),
average over donors within each change and over 25 placements.
The right columns pool both resizings across two intact controls and
one actual manuscript. Every trial reuses the same 14 marks.

| Query | Square | Keep aspect | Intact /100 | Actual /50 |
|---|---:|---:|---:|---:|
| Box | **95.44** | **96.56** | 92 | **50** |
| Small | 94.64 | 94.16 | 92 | 46 |
| Outside | 78.80 | 87.90 | 41 | 46 |
| Complete | 77.20 | 83.02 | 8 | 46 |

Complete fixed 1.56 and spoiled 19.80 simulated readings with square
crops. With aspect preserved the figures were 1.18 and 14.72. Two
checks after scoring help explain these losses.

* **The 10 on line 19.** At center the component containing the 1 has
  455 of 2,858 pixels inside the box. All 506 pixels of the other
  component are inside. With square crops, Complete reads the final
  9, 10 as 8, 9 on all 50 intact settings. Restoring just the original
  score vector for the handwritten 10 brings 0/50 to 48/50. With
  aspect preserved it leaves 8/50 unchanged. In that case 41 of
  the 42 failures instead read a handwritten 6 as 8.
* **The 7 on line 20.** Small repaired six intact readings and broke
  six others, hidden by the unchanged total. At offsets (−2, −2)
  and (−1, −2) it removed six or four pixels beside the 7. All three
  treatments then gave **2, 6, 8, 9** in both resizings. The manuscript
  has **2, 7, 8, 9** and the proof needs **2, 6, 7, 8**. Restoring just
  the 7's original scores in Small recovered all four actual readings.

## What if only the second reader gets the cleaned crop?

I repeated [166's isolated comparison](../166-reader/README.md) with
one centered example per numeral from the definitions and one from
page numbers. Out of 350 presentations, Box gave 131 correct agreements
and four mistaken agreements. **Small changed only those four joint
answers**, all from 10 to a pass on the same 8. Outside and Complete
had 122 and 125 correct agreements respectively and zero wrong ones.
Both lost all nine agreements on the genuine 10. Across all methods
the readers always agreed on the 11 and never agreed on the 1, 4 or 3.

In an exploratory replay I kept the original Box proof scores and
used Small only for 166's question where the leading lists first
differ. Requiring the same numeral from both sets and allowing
“neither” gave 96.40 and 96.64 on the changes, 92/100 intact and
50/50 actual. This still misses **every** intact repair.

## Page 40 · Fractions on a different photograph

Compare each numerator and denominator with [158's examples](../158-index/README.md)
from page 39 and pick the highest scoring of seven possible fractions.
Score a hit only when both digits match. Exclude both disputed
positions. No argument or return-arrow information enters this test.

| Query | Center, square | Mean, square | Center, keep aspect | Mean, keep aspect |
|---|---:|---:|---:|---:|
| Box | 13.00 | 12.52 | 12.51 | 12.21 |
| Small | **15.83** | **15.74** | **15.10** | **15.18** |
| Outside | 15.72 | 15.69 | 14.01 | 14.29 |
| Complete | 13.06 | 13.39 | 12.46 | 12.93 |

These are averages out of **22 fractions** over 72 choices of one
example per digit. Mean also averages all 25 placements. Small fixed
3.44 and spoiled 0.23 with square crops, or fixed 3.14 and spoiled
0.17 with aspect preserved. In a follow-up comparison within each
example set, all 72 improved on average under each resizing. At the
center alone, 60 improved and 12 tied with square crops and all 72
improved with aspect preserved. This is still one table of fractions.

**For Alice.** No cleanup passed the [planned test](plan.md) for
general use. Try Small next on the fractions with the proof enabled.
Does it recover more complete tables when the return arrows are
unknown, or does the proof already correct the same mistakes? Keep
the two disputed positions outside scoring and retain [H113's doubt
marks](../../../notes/NOTEBOOK.md#L22601).

## Reproduce

Started at `37739ded`, worker through `f99f1a49`. Plan `1f27685e`,
scoring code `4a1d6484`. Use [164's environment](../164-stability/README.md#reproduce)
and original development photographs. Run from this directory.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B strokes167.py
python -B fraction167.py
python -B inspect167.py
python -B test167.py -v
```

`inspect167.py` contains the exploratory checks. Source slots are
zero-based in manuscript order. Tests check the masks against SciPy,
the proof winners against 159's row search at three placements, and
all 72 sets of fraction scores at center against digit-by-digit sums.
The images and individual model outputs stay local.
