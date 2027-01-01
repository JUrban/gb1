# Study 183 · A reader can avoid skips by getting the digit wrong

**Do not choose the example of 2 by minimizing skips on known 4s.**
Avoiding skips helped with one reference 4 in [182](../182-ending/README.md).
Across the other nine reference 4s, using it raised the chance of
reading a 4 incorrectly from **19.6% to 23.1%**. Asking which 2
allowed the most *correct* calibration readings did better here,
but most of that advantage came from one photograph.

## What changed?

For each of [ten examples of 4](../177-choice/README.md), choose one
of eight handwritten 2s from page 40. The rank uses four earlier 4s
on [three photographs](../174-transfer/locations.md). Average within
each photograph, then across photographs. Give all tied winners
equal weight. No test mark enters the choice.

The table gives expected percentages on **eight 4s in running text**
and **eight 2s in lists**, averaging the nine other examples of 4
equally. Each target gets equal weight. The reader can answer 2,
4 or 8, or skip when the two image views disagree or tie.

| How to choose the 2 | Text 4 right | Wrong | Skip | List 2 right | Wrong | Skip |
|---|---:|---:|---:|---:|---:|---:|
| Random | 58.2 | 19.6 | 22.2 | 51.2 | 23.7 | 25.1 |
| Fewest skips on old 4s | 55.6 | 23.1 | 21.3 | 46.3 | 23.3 | 30.4 |
| Most correct on old 4s | 60.9 | 18.3 | 20.8 | 53.5 | 22.5 | 23.9 |

With the original 4 at position 2 on page 40, both rankings
excluded only position 17. Both cut text 4 errors from 2.50% to
1.04% and raised correct readings from 76.0% to 78.8%. This is a
separate check on the familiar case. Study 182 also dropped one
list photograph in each trial. Here all targets are always present.

## Did the rankings carry over?

For each of the nine 4s, compare every pair of candidate 2s.
Of 252 comparisons, 58 tied on calibration skips. Another 53
differed on skips but tied on text 4 errors. Among the 141 that
differed on both, **62 favored fewer skips and 79 went against
them**. All nine 4s supplied strict comparisons. The 44% success
rate fell short of the [planned two thirds](plan.md). The rule also
failed the requirement of two points fewer errors while retaining
accuracy on 4s. Across 25 shifts of the target boxes the error rates
were 19.9%, 23.2% and 18.5% in table order.

## Which mistakes account for the increase?

The entries below are the expected percentages of text 4s called
another digit. The first two rows partition the eight targets.
The last two rerun the full comparison, dropping either a calibration
photograph or a candidate 2. The random choice uses the same
remaining candidates in each row.

| Check | Random | Fewest skips | Most correct |
|---|---:|---:|---:|
| Two 4s on page 101 | 30.40 | 43.09 | 25.15 |
| Six other text 4s | 16.01 | 16.44 | 16.05 |
| All eight, rank without page 47 | 19.61 | 20.17 | 19.58 |
| All eight, remove position 17 | 18.39 | 18.96 | 18.38 |

The two 4s in the [argument on page 101](../../../edition/pages/p101.md)
account for 3.17 of the 3.50 points of extra errors. Either omission
reduced the penalty to about 0.6 points. The apparent advantage of
maximizing correct answers also nearly vanished with either omission.

## A skip and a wrong answer can trade places

For **three** reference 4s, minimizing skips uniquely selected
position 17 as the example of 2. Those 4s were the subscript on 35
and positions 6 and 7 on page 40. In an exploratory [paired replay](changes183.py),
I changed only the example of 2 from a uniform choice among the
other seven to position 17, keeping every draw of 8 the same.

On [47.03](../../../edition/pages/p047.md) the working reading
is `4 · 4³ = 256`. The following percentages average over its two
4s and those three reference choices. Each cell counts a share of
**all** readings. Rows describe the earlier answer.

| Before | Changed to 2 | Ended as skip |
|---|---:|---:|
| Correct 4 | 52.78 | 0.00 |
| Wrong 8 | 17.36 | 1.49 |
| Skip | 27.78 | 0.60 |

Position 17 turned every correct answer and almost every skip into
a 2. It left **zero** correct, 97.92% wrong and 2.08% skipped.
With the original reference 4 from 182, the same switch instead
produced 100% skips. On 101.03 the three new combinations all
read 2 in every draw. On 101.08 the outcome varied with the 4.
The reference digits interact. A warning about one combination
cannot be applied to the 2 alone.

**For Alice.** The arithmetic on 47.03 offers a way to check the
example pair. Given the exponent 3 and result 256, only (4, 4)
satisfies `a · b³ = 256` with both factors drawn from {2, 4, 8}.
Can we use this one constraint to choose examples of both 2 and 4?
Rank all 80 pairs by how often they produce the equation with
the same draw of 8 on both factors. Compare the tied winners against
choosing by individual correct digits on 47.03 and a uniform pair.
Check the six text 4s outside page 101 and list 2s separately.
The exponent and result would be supplied, so keep this distinct
from an independent reading of the equation.

## Reproduce

Started at `e88ea592`, worker through `f99f1a49`. [Plan](plan.md)
`20294c7a` and [reader](skips183.py) `ff7e4653`. Use
[182's environment](../182-ending/README.md#reproduce) with the
original development photographs. From here run

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B skips183.py
python -B changes183.py
python -B test183.py -v
```

The reader averages over [178's draws of 8](../178-list/list178.py)
and prints the error rates and all skip minimizers for each 4. Tests
reconstruct the calibration weights, selections and pair counts,
enumerate the draws by squared distances for all 80 combinations
at all 25 placements and check both margins of the paired replay.

These are retrospective experiments with supplied digit locations
and working labels. The many combinations reuse the same handwritten
marks. The results give no estimate of whole-page accuracy. The
edition, uncertainty marks and benchmarks are unchanged.
