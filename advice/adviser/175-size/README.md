# Study 175 · Can size choose a useful example?

**Keep the distinction between page numbers and formulas.** Given
a choice of two examples for each digit, matching width, height and
stroke thickness recovered **94% of the benefit** of knowing that a
query was a page ending. On digits in formulas the same method made
more errors than choosing at random.

## Give the reader three examples

Reuse [174's 39 marks](../174-transfer/locations.md) on 29 development
photographs. Supply the location and the possible digits 2, 4 and 8.
For each digit offer one example from a page ending and one from a
formula. Choose one of the pair before doing the gradient comparison.
Thus every reader compares with exactly three examples. A disagreement
between square and aspect-preserving views or a tie gives a skip.

The page endings exclude 12, 48, 62 and the query's entire photograph.
The first formula examples are three subscripts on page 35. Each
entry below is an **expected number of marks** at the recorded boxes,
averaged over every eligible draw. Random choice means a separate fair
coin per digit. Matching by use means taking three page endings for a
page number and three formula examples for a formula.

| Selection | Endings right /27 | Wrong | Skipped | Formula digits right /12 | Wrong | Skipped |
|---|---:|---:|---:|---:|---:|---:|
| Random | 10.81 | 6.31 | 9.88 | 7.31 | 1.50 | 3.19 |
| Width and height | 17.68 | 3.20 | 6.12 | 7.18 | 2.47 | 2.35 |
| Thickness | 12.58 | 4.28 | 10.14 | 7.55 | 1.35 | 3.10 |
| All three measurements | 18.22 | 2.78 | 6.00 | 6.92 | 2.80 | 2.28 |
| Match by use | 18.67 | 2.08 | 6.25 | 10.00 | 1.00 | 1.00 |

The measured choices use the closest example in log units. Thickness
comes from the mean distance inside the ink to the nearest blank
pixel. It is sensitive to intersections, filled loops and clipping.
The three measurements together picked an example with the same use
85.7% of the time on endings and 64.8% on formulas.

The [prediction](plan.md) required at least half the extra correct
readings from matching by use over random, without more wrong answers
than random. On endings the gain was 7.41 against 7.86
from matching by use. On formulas it was **−0.38** against 2.69. This
pattern survived two checks.

* Moving each query box up to two pixels per axis gave means of
  18.11 and 7.12 correct with all measurements, against 10.82 and
  7.37 at random. These are 25 views of the same marks. Removing
  the three flagged endings at center still recovered 85% of the
  gain. Without the seven 2s on page 83, measurements got just
  0.42 of five formula digits right against 1.98 at random.
* Replace the page 35 examples with one random denominator per
  digit from [173](../173-examples/README.md), covering 26 marks
  on pages 39 and 40. All measurements recovered 89% of the gain
  on endings. They recovered 29% on formulas and added 0.70 wrong
  answers per 12. The prediction again passed only on endings.

## Which example hurts the reading of 4?

In a [follow-up](switch175.py), hold two example choices fixed
and change the third. The three full-size 4s are the two factors
on [47.03](../../../edition/pages/p047.md) and the provisional
reading on [99.17](../../../edition/pages/p099.md). Each column
counts correct readings out of three.

| Choose formula examples for | Page 35 available | Denominators available |
|---|---:|---:|
| None required, use measurements | 0.15 | 0.20 |
| 4 only, use measurements for 2 and 8 | 2.44 | 1.38 |
| 2 and 8 only, use measurements for 4 | 0.14 | 0.18 |
| All three | 3.00 | 1.40 |

The example for **4 itself** accounts for most of the loss. Always
taking page 35's 4 also cut correct page endings from 18.22 to 13.02.
Neither choice works everywhere. The only subscript 4 on
[11.17](../../../edition/pages/p011.md) still gets skipped with
all three page 35 examples.

**For Alice.** Try comparing the slant of the long stroke of 4
and the position of its crossbar across uses. Freeze the comparison
before testing on other marks. All three full-size formula cases
here are 4s on just two photos, all eight formula 2s are subscripts,
and there is no formula 8 among the queries. The results cannot
separate digit identity from placement or establish that thickness
causes errors. Keep the edition, doubt marks and benchmarks unchanged.

## Reproduce

Started at `c2de39a0`, worker through `f99f1a49`. Plan `8a706be5`,
primary reader `b77b4a41`. Use [174's environment](../174-transfer/README.md#reproduce)
and the original development photographs including pages 39 and 40.
From this directory run

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B select175.py
python -B switch175.py
python -B test175.py -v
```

The main code averages the selection probabilities independently
per digit before combining them. Tests enumerate the full six-example
draws at center for the combined measurements, check the winners by
squared distances, replay 174's baselines and verify the thickness
calculation with a second implementation. No images or caches included.
