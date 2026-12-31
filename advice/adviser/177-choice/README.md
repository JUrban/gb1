# Study 177 · Choosing one 4 from twelve labeled digits

**The choice recovered more 4s but also doubled false calls of 4.**
The earlier formula labels selected the denominator at position 2
on page 40. On eight 4s in running text this gained 1.30 expected
correct readings over a uniform choice. On the other ten digits it
added 1.21 false 4s. The [prediction](plan.md) required a gain of
at least one with no increase in false 4s. It failed.

## What went into the choice?

I used the [twelve old formula marks](../174-transfer/locations.md)
to choose among ten handwritten examples of 4. They comprise the
subscript on page 35 and nine [denominators](../173-examples/README.md)
on pages 39 and 40. The selection score is the probability of calling
a 4 correctly minus the probability of mistaking a 2 for a 4, giving
each photograph equal weight within each class. The four positive
labels come from three photographs. All eight controls are subscript
2s on **two** photographs. Seven come from page 83.

I used the [text locations from 176](../176-shape/locations.md)
except 82.19 and 92.15. They share photographs with 83 and 93.
That leaves 18 text digits on 13 separate photographs. No photograph
used for either group supplied examples. This is retrospective.
We already knew the page 35 example did well in study 176. The boxes
were placed by hand with the edition visible and the only possible
answers are 2, 4, 8 or a skip.

Only the 4 changes between methods. For each of 2 and 8, take the
closer of a page ending and a formula example by [175's measures](../175-size/plan.md).
Split a tie in example selection equally. Skip if either gradient
comparison has a tie or if the two comparisons disagree.
Each entry below is an expected count at the recorded boxes. Average
all draws of 2 and 8 exactly within each source of formula examples,
then give page 35 and pages 39–40 equal weight.

| Choice of 4 | Correct 4 /8 | Wrong | Skip | Correct other /10 | Wrong | Skip | Of those wrong, called 4 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Uniform among ten | 4.83 | 1.28 | 1.89 | 2.58 | 4.21 | 3.21 | 1.21 |
| Selected on formulas, 40.p2 | 6.13 | 0.07 | 1.80 | 2.31 | 4.38 | 3.31 | 2.42 |
| Page 35 for context | 6.50 | 0.01 | 1.48 | 2.72 | 3.77 | 3.51 | 0.57 |

Removing page 35 from the ten candidates left the same winner
against 4.64 hits and 1.28 false 4s for a random denominator.
Dropping page 47 from selection switched the winner to 40.p8.
Dropping page 83 switched it to 40.p11. Dropping 11, 93 or 99
individually kept 40.p2. Positions use 173's one-based table index.

| Examples offered for 2 and 8 | Uniform hits / false 4s | Selected hits / false 4s |
|---|---:|---:|
| Subscripts at center | 4.90 / 1.14 | 6.25 / 2.50 |
| Denominators at center | 4.75 / 1.28 | 6.01 / 2.34 |
| Both sources, mean across 25 placements | 4.79 / 1.17 | 6.13 / 2.40 |

The shifts move the query up to two pixels per axis and repeat the
same 18 marks. The selected example stays fixed throughout.

## Which answers changed?

In an exploratory [paired replay](paired177.py), keep the same
draws of 2 and 8 for both choices of 4. Across all 18 text digits,
the total expected correct count rose from **7.41 to 8.44**.
The paired results show where the extra false 4s came from.

* On true 4s, the selected example recovered 0.62 from wrong
  readings and 0.90 from skips, losing 0.22 correct readings to
  skips.
* On the other digits, 1.00 false 4s stayed false and 0.21 went
  away. Of 1.42 newly introduced false 4s, **0.93 came from skips**
  (65%), 0.35 from other errors and 0.14 from correct readings.
  Retrying just the skips would add about as many false 4s as
  true 4s with this example and this mix of marks.
* All selected false 4s came from 2s. Two list labels account
  for 0.76 of the 1.21 net increase. On [66.05](../../../edition/pages/p066.md)
  the chance of a false 4 rose from 26% to 66%. On
  [79.09](../../../edition/pages/p079.md) it rose from 24% to 61%.
  The sole text 8 on 6.08 gives little evidence about 8s.

**For Alice.** Can one labeled list number improve selection over
using only subscripts as negative examples? Try each list 2 in turn,
keeping its whole photograph out of scoring. Give that photograph
the same weight as each of 83 and 93. Compare with the original
selection on the identical remaining marks. Report gains on 4s and
false calls on other list numbers separately. Choosing just the two
largest errors above would bias the comparison.

## Reproduce

Started at `3de51f9a`, worker through `f99f1a49`. [Plan](plan.md)
at `be10e43f`, [reader](choice177.py) at `f901fd4f`. Use
[176's environment and development photographs](../176-shape/README.md#reproduce).
Run here with

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B choice177.py
python -B paired177.py
python -B test177.py -v
```

The tests verify the photograph split, selection scores, tie handling
and transition totals. They independently enumerate the pairs and
compare squared descriptor distances at every placement for all ten
candidates. The labels are working readings. No edition, doubt marks
or benchmarks changed.
