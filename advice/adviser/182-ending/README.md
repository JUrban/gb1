# Study 182 · Can an example from a page number help us choose a 2?

**A random denominator beat the nearest match.** All six final 2s
in page numbers worked better as selectors than as examples for
reading list 2s. But picking the denominator most like each page
digit gave **36.0%** correct, below **48.0%** for random choice.
The denominator most like its peers on page 40 gave **64.4%**.
For this small set I would keep that simple choice over matching
to a page number.

## Six photographs

The [selector](match182.py) compared the final 2 of each eligible
[page number](../174-transfer/locations.md) with the same eight
denominator 2s on page 40, averaging whole-digit similarity in the
square and aspect-preserving views. The [reader](evaluate182.py)
used either the final digit itself or the selected denominator as
its only example of 2. The 4, draws of 8 and targets stayed fixed.
Positions 5 and 17 are in the page 40 table. The other choice is the
second 2 on 40.03.

| Page | Choice | List 2 right, direct | List 2 right, chosen | True 4 right, direct | True 4 right, chosen | Pairs ordered correctly / 28 |
|---|---|---:|---:|---:|---:|---:|
| 22 | 17 | 4.9 | 30.4 | 71.1 | 54.5 | 7 |
| 32 | 17 | 4.2 | 30.4 | 78.5 | 54.5 | 18 |
| 42 | 17 | 0.0 | 30.4 | 71.1 | 54.5 | 17 |
| 72 | 5 | 77.1 | 91.1 | 78.5 | 78.5 | 19 |
| 102 | 40.03b | 0.0 | 3.5 | 78.5 | 78.5 | 6 |
| 122 | 17 | 0.0 | 30.4 | 78.5 | 54.5 | 8 |

For each of 28 pairs of denominators, did the closer one read more
list 2s correctly? Only 75 of 168 comparisons agreed (44.6%, no
ties). Reflecting each page digit left to right before selection
gave 48.2% agreement. All examples entered the reader unreflected.

## Compare the alternatives

These are expected percentages at the recorded boxes. Each page
number gets equal weight. The random row averages all eight possible
denominators. The fixed choice, position 1, uses only resemblance
to the other seven denominators from [181](../181-pick/README.md).
A call of 4 on a list 2 is included among wrong answers. The separate
column gives those calls as a percentage of all list 2s.

| Example of 2 | List right | Wrong | Skip | Called 4 | True 4 right | Wrong | Skip |
|---|---:|---:|---:|---:|---:|---:|---:|
| Page digit directly | 14.4 | 52.4 | 33.2 | 29.6 | 76.0 | 0.9 | 23.1 |
| Nearest denominator | 36.0 | 32.3 | 31.7 | 12.5 | 62.5 | 9.3 | 28.2 |
| Random denominator | 48.0 | 27.1 | 24.9 | 11.8 | 75.5 | 2.6 | 21.9 |
| Fixed position 1 | 64.4 | 13.9 | 21.7 | 1.9 | 78.5 | 1.1 | 20.4 |
| Nearest to reflected digit | 35.0 | 31.3 | 33.7 | 14.3 | 78.5 | 1.1 | 20.4 |

The [prediction](plan.md) failed. Matching won all six direct
comparisons on list 2s, but cost 13.5 points on true 4s against
a five-point limit. It fell 12.0 points below random on list 2s
and beat reflection by just 1.0 point. Across 25 small shifts of
target locations, even that last advantage reversed (35.7% versus
37.2%). Direct, random and fixed averaged 14.4%, 48.7% and 64.6%
respectively. The true 4 averages stayed the same.

## Where the 4s disappeared

On [5.07](../../../edition/pages/p005.md) matching lowered correct
readings from 37.0% to 18.5%. Even after removing this page reference
and averaging the remaining 4s within each trial, accuracy dropped
from 81.9% to 69.2%. Two marks on [page 101](../../../edition/pages/p101.md)
explain the remaining drop. The other five 4s kept the same rates.

Bernays states a result about a domain of **at least 4 individuals**
on 101.03 and contrasts it with **fewer than 4** on 101.08, where
the wording for “fewer” is tentative. The threshold occurs twice.
With position 17 as the example of 2 the reader always got the first
4 wrong and skipped the second. With the page digits directly the
reader got 50% and 75% right and skipped the rest.

Could the scholar use the repetition? In a [follow-up](threshold182.py)
I compared only 4 against 2 at these two places. With position 17,
both views favored 2 on 101.03. On 101.08 they split. Even averaging
the two lines with equal weight left the square view favoring 2 by
0.0447 and the aspect-preserving view favoring 4 by 0.0155 in
similarity units. With each of the seven other examples, both views
favored 4 on both lines. Requiring the two counts to agree could
propagate a bad reading here. A skip should trigger a check of the
examples before copying the other count.

## Would the old controls have warned us?

Yes, in one line. On [47.03](../../../edition/pages/p047.md)
the working reading has two 4s in `4 · 4³ = 256`. In an exploratory
replay of [177's four calibration marks](../174-transfer/locations.md)
using the same 4 and choices of 8 as above, position 17 caused
**100% skips on both 4s**. Every other example of 2 gave 97.2%
and 98.6% correct respectively. On 11.17 and 99.17 all eight
examples gave identical rates within each line.

Removing position 17 after seeing this warning raised accuracy on
true 4s to 78.5%. Matching the nearest remaining example read 40.0%
of list 2s correctly against 50.5% for random choice among the
same seven. This diagnostic can explain the cost on 4s. It gives
no reason to prefer page numbers as selectors for lists.

**For Alice.** Does the warning work with a different example of
4? Cross the eight denominator 2s with all ten 4s from 177. Within
each choice of 4, rank the 2s by how many skips they cause on the
four earlier 4s, weighting each photograph equally. Check whether
fewer skips predict fewer errors on text 4s. Repeat without 47.03
in the ranking and report page 101 separately. That separates a
general warning from a single recurrent confusion.

## Reproduce

Started at `0d415868` with worker notes through `f99f1a49`.
[Plan](plan.md) `ab2299ac` and [selector](match182.py) `68c0d861`.
Use [181's environment](../181-pick/README.md#reproduce) with the
original development photographs. Run from here with

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B match182.py
python -B evaluate182.py
python -B threshold182.py
python -B test182.py -v
```

As in [178](../178-list/README.md), average both sources of 8
equally and each of the eight trials equally, dropping one list
photograph per trial. The fixed 4 is position 2 from page 40.
The reader picks 2, 4 or 8 only on agreement between both views
and skips otherwise. Tests check the photographs, rederive choices
with squared distances, enumerate the draws at all 25 placements,
and reconstruct the trial weights and the two-line comparison.

These are familiar development targets with [hand-located boxes](../176-shape/locations.md).
Only eight distinct list 2s and eight text 4s recur throughout.
All denominator accuracies were already public. Selection used
only the seven source photographs. No edition, doubt marks or
benchmarks changed.
