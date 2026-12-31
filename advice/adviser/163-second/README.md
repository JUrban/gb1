# Study 163 · What can nine more handwritten digits buy?

**The extra examples helped at the marked boxes. Moving the boxes
by up to two pixels on each axis often reversed the gain.** The largest
gain came from getting one 10 right repeatedly. The cost depended
heavily on how the reader counted one 9.

## Train on the new examples or use them to decide when to pass?

I took the manuscript's [page numbers 1–9](marks.md) from five
photographs outside the trials. The original nine digits are the
definition indices from [page 35](../../../edition/pages/p035.md#L158).
The page numbers are generally larger than the subscripts.
For each training set I used [162's counter](../162-count/README.md)
with the same budget of 2,500 augmented singles and 2,500 synthetic
pairs. The counter sees one isolated ink mask without the argument.
It reports how many digits it sees.

For the last method, train on definitions and use the new examples
to screen the answers. Say two only when the score for two beats
both 0.5 and all nine scores on the new singles. Otherwise pass.
The first two tables use seed 162. The table below counts **calls of
two** on the same 135 development crops as in 162. On singles these
are errors. On pairs they are successes.
The matrix subscripts are a subset of the first two columns.

| Training or decision | Singles /87 | Pairs /48 | Matrix singles /16 | Matrix pairs /28 |
|---|---:|---:|---:|---:|
| Definitions | 43 | 48 | 10 | 28 |
| Page numbers | 51 | 48 | 10 | 28 |
| Both | 34 | 48 | 9 | 28 |
| Screen | 3 | 46 | 2 | 28 |

The screen gave no answer on 86 crops, including the difficult 10. The page
number **1** set the threshold at 0.917, above the 10's score of
0.893. The pooled model reduced false calls to 32–35 across five
training seeds. It still called at least half the matrix singles pairs.

## Consequences for reading the proof

Use [161's lists](../161-folios/README.md) with the page numbers 10 and
11 standing in for those two subscripts. Rank the valid proof and 100
possible one-premise changes. Ask for the count at the first place
where the winner and the proof disagree on length. Rerank once
among compatible readings. A pass keeps the winner. Test every one of
100 distinct one-premise changes at center. Average over alternative
sources for the same digit before adding up exact readings, which
explains the half points. Parentheses give gains and losses from asking.

| Count source | Square crops | Aspect preserved |
|---|---:|---:|
| No question | 81 | 90 |
| Definitions | 79.5 (+6, −7.5) | 83.5 (+1, −7.5) |
| Page numbers | 79.5 (+6, −7.5) | 83.5 (+1, −7.5) |
| Both | **86.5 (+6, −0.5)** | **90.5 (+1, −0.5)** |
| Screen | 81 | 90 |
| Correct count supplied | 87 | 91 |

Only the pooled model beat both unaided totals. It scored 86.5
and 90.5 in all five runs. All gains came from the **same 10**. The
loss came from one 6 on 35.21. Pooling moved the score for two on
the 9 of 35.19 from 0.598 to 0.489, just below the 0.5 threshold.
That avoided [six losses](../162-count/README.md#how-much-did-asking-help)
under each normalization.

In the separate 11→10 exchange on 35.22 the three trained counters
all raised 12/100 exact readings to 98/100. Screening left 12/100.
The question never arose on the real exception (50/50), intact
controls (92/100) or reverse exchange (96/100). These settings repeat
the same ink with two normalizations, 25 shifts and, for the simulated
lists, two possible sources of a 6.

## Does this survive small shifts?

After seeing the 9 change its count in 18 of 25 settings, I extended
the full set of 100 changes to each shift. Move all boxes used in
the proof comparison together by −2 to +2 pixels on each axis.
Keep training fixed. A win requires beating the unaided total with
**both** normalizations at the same shift. Each score below is the
mean number of exact readings per 100 across those 25 shifts.

| Counter | Square crops | Aspect preserved | Wins /25 |
|---|---:|---:|---:|
| Unaided | 84.80 | 92.40 | — |
| Both, seed 162 | 83.98 | 88.10 | 5 |
| Both, seed 163 | 86.00 | 90.12 | 11 |
| Both, seed 164 | 84.86 | 88.90 | 9 |
| Both, seed 165 | 85.62 | 89.70 | 8 |
| Both, seed 166 | 85.54 | 89.62 | 6 |

The pooled model won **39 of 61** settings where it counted the 9
as one digit and **0 of 64** where it counted it as two. These
settings share the same images. Other marks move too, so this
association alone cannot isolate the contribution of the 9. The
five runs vary the artificial training data and tree construction.
They give no independent evidence about new manuscripts.

**For Alice.** Keep the uncertainty visible as in
[H113](../../../notes/NOTEBOOK.md#L22601). Before showing a reader
the proof, try accepting a count of two only if all nearby crops
agree. Pass on any disagreement. The pooled counter recognized
the new 10 as two in all 125 settings, while the single 9 switched
within each run. Test the rule on fresh single 6s and 9s and on
genuine two-digit subscripts. Measure how often it still rules out
a correct reading and how often it passes.

## Reproduce

Start at `9198cb47`, worker through `f99f1a49`. [Plan](plan.md)
at `2d352dd7`, [boxes](folios.tsv) at `a7aef3f5`. The initial
comparison used `57a03fa9`. The full shift test above was added
afterward. Use [132's environment](../132-proof-bars/README.md#reproduce)
with the development photographs and scikit-learn 1.8.0. From this
directory run

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B second163.py
python -B test163.py -v
```

The tests check photograph separation, rendered examples, threshold
ties and the 162 results. They also compare every centered alternative
to 162's original enumeration and check that the effects attributed
to individual crops sum to the change in score. No image files are
written. The original definitions share page 35 with some trials,
but none of the 18 examples duplicates a trial crop.
