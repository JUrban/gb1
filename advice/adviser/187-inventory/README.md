# Study 187 · Can a complete set of indices hide a repetition?

**Use the formula to propose a reading. Keep the independent
reading beside it.** Requiring one each of 11, 12, 21 and 22
raised agreement with the manuscript's working readings from
5/8 to 8/8 boxes. But the warning meant to catch a broken pattern
fired on every set, including both originals and all eight controls.

## Two actual formulas

On [83.09](../../../edition/pages/p083.md) the part before the
arrow lists two rows of a matrix. On [86.10–11](../../../edition/pages/p086.md)
the first two rows of the conclusion each show two numeric pairs
before the ellipsis. I supplied the four possible indices, hid the
line and position, and shuffled the [eight boxes](../162-count/matrix.tsv)
within their respective groups. Only the ink scores entered the
assignment. Here are the results in manuscript order.

| Page | Read separately | Best complete set | Best if one repeat required |
|---|---|---|---|
| 83 | 12 12 21 22 | 11 12 21 22 | 12 12 21 22 |
| 86 | 21 22 21 22 | 11 12 21 22 | 21 12 21 22 |

The constraint restored both 11s that misled [186](../186-locate/README.md)
and the 12 on 86.10. Requiring completeness
beat the [planned](plan.md) six correct. All three independent
errors added a 2. Both originals happen to have the same order.
A reader given their places could simply recite it.

## Changing one index

I replaced each box in turn with each of the four from the other
photograph. Eight swaps preserve the index. The other 24 leave
one index missing and another present twice, always in different
handwriting. All swaps are simulations on the same eight crops.

| Sets by receiving page | Sets | Independent correct | Complete correct | One repeat correct | Warnings |
|---|---:|---:|---:|---:|---:|
| Same index, 83 | 4 | 11/16 | 16/16 | 11/16 | 4 |
| Same index, 86 | 4 | 9/16 | 16/16 | 11/16 | 4 |
| Changed index, 83 | 12 | 33/48 | 34/48 | 35/48 | 12 |
| Changed index, 86 | 12 | 27/48 | 32/48 | 31/48 | 12 |

On changed sets, completeness improved the box total from 60
to 66 out of 96 but could never recover the whole set. It fixed
19 independent errors and spoiled 11 correct readings on the
72 untouched boxes (45 to 53 correct). On the 24 replacements
it fixed three and spoiled five (15 to 13). Even knowing that
one index was repeated gave only **6/24 exact sets**, three per
page. Independent reading gave two, both on 83.

For example, replace the first 11 of 83.09 by the 21 of 86.11.
The independent reader correctly gives `21 12 21 22`. Completeness
instead gives `21 12 11 22`. The error lands on the **original**
21 in the next parenthesis. Asking a scholar to recheck only the
replaced box would miss it.

## Does a warning help?

[The reader](inventory187.py) uses 186's examples from 35.11 and
40.03a. In each of two gradient views (square and aspect preserved)
it sums cosine similarities to the proposed digits. It ranks
assignments by their mean score across views. Compare all 256
unrestricted readings, the 24 with each index once, and the
144 with three distinct indices. Leave differing places in tied
winners open within 1e-10.

Flag a repetition if the best repeat beats the best complete
assignment in **each view** by more than 1e-10. The two views
can favor different repeats. The rule caught all 24 changes but
failed both false alarm limits (at most two controls and no
originals). The two searches have different numbers of chances
to find a high score.

Ranking was more useful. Compare each changed set with the
same-index swap at that position. Does allowing a repeat improve
the best mean score **more** for the change? Yes in 17 pairs,
with five ties and two losses. Counting half for ties gives
11/12 on 83 and 8.5/12 on 86, above the combined target of 16.
A simpler warning, a smaller lead over the runner-up complete
assignment, also gave 19.5/24 (9 and 10.5). These comparisons
need a matched control that a reader usually lacks.

| Cut | Complete correct on originals /8 | Warnings on originals /2 | Controls flagged /8 | Changes flagged /24 | Repeat gain wins /24 | Small lead wins /24 |
|---|---:|---:|---:|---:|---:|---:|
| Primary | 8 | 2 | 8 | 24 | 19.5 | 19.5 |
| Two pixels left | 8 | 2 | 8 | 24 | 18.5 | 20.5 |
| Two pixels right | 8 | 1 | 6 | 22 | 19.5 | 18 |
| Components where separable | 8 | 2 | 8 | 24 | 20 | 21.5 |

The split matters even when both originals score perfectly.
With the cut two pixels right, the independent reader got
all 36 untouched boxes on 83 correct across its 12 simulations.
Requiring completeness spoiled nine of them.

## Can we remove a bias toward 2?

In an [exploratory check](bias-plan.md), subtract a constant per
proposed 2 in each view. All complete assignments contain exactly
four 2s, so this leaves their ranking unchanged. Estimate the
constant by averaging similarity to 2 minus similarity to 1 over
the four halves of the two 12s on [93.05](../../../edition/pages/p093.md),
or over the eight halves in the current set. The latter assumes
balance even when a swap has changed it.

| Calibration | Originals flagged /2 | Same index flagged /8 | Changes flagged /24 | Repeat gain wins /24 | Exact with one repeat /24 |
|---|---:|---:|---:|---:|---:|
| None | 2 | 8 | 24 | 19.5 | 6 |
| Page 93 | 1 | 6 | 22 | 19.5 | 6 |
| Current set | 2 | 6 | 21 | 17 | 8 |

All three flagged all four 12 ↔ 21 swaps, which preserve balance.
Page 93 removed the false alarm on 83 as hoped. Its square-view
offset of 0.021775 lies inside the interval [0.010998, 0.070031]
where the complete reading matches or beats every repeat.

**No constant per 2 can clear the warning on 86.** In the square
view, beating or tying `21 12 21 22` requires subtracting at least
0.220393 per 2, while beating or tying `11 12 21 21` requires at
most 0.141996. In the aspect-preserving view `21 22 21 11` beats
the best complete reading by 0.129367 while using the same number
of 2s. The [calculation](bias187.py) checks every repeat in both
views. These bounds describe the observed marks only.

**For Alice.** After the arrow on 83.09 three complete numeric
pairs survive the crop. On 86.09 there are three more. Both
groups contain 11, 12 and 21. Can the reader match these three
nearby examples to three of the four original boxes and leave
the 22 unmatched? Shuffle the examples, compare with
those from the opposite photograph, and keep the swaps above.
This would test whether a parallel passage can resolve an 11
without assuming that a complete set was actually written.

## Reproduce

Started at `c953cf23` with worker through `f99f1a49`.
[Plan](plan.md) `f855f99d` and [follow-up plan](bias-plan.md)
`8ee7c1c9`. Use [186's environment](../186-locate/README.md#reproduce)
and original 1929/30 development photographs. From this directory run

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B inventory187.py
python -B bias187.py
python -B test187.py -v
```

The first script prints each primary case by zero-based slot and
donor index. Summary pairs count correct boxes and exact sets.
[Tests](test187.py) compare squared distances, enumerate assignments
independently, check all 24 input orders and verify offset bounds.
These hand-located indices have working labels. Two photographs
cannot establish accuracy on unseen pages. No edition or benchmark
changes.
