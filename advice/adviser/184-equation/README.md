# Study 184 · What can one equation teach the reader?

On [47.03](../../../edition/pages/p047.md) Bernays writes
`4 · 4³ = 256`. Given the two factor locations, the exponent and
the result, the arithmetic singled out **one example of 4** for
reading other photographs. It left **seven examples of 2** tied.
The best and worst of those read **91.7% and 3.5%** of list 2s
correctly. We could distinguish them by looking at the first digit
of 256.

## How much did the arithmetic add?

Among 2, 4 and 8, only `a = b = 4` solves `a · b³ = 256`. This
lets us test [183's proposal](../183-skips/README.md) against
telling the reader the two labels separately. I tried all 80 pairs
of reference digits, ten 4s crossed with eight 2s. The two image
views must agree on a unique reading or the reader skips. A skip
counts as a failure.

With both factors competing against the same example of 8, the
best pairs satisfied the equation in **98.61%** of draws. Scoring
the two labels separately and averaging selected exactly the same
pairs. The first factor alone gave 14 winners and the second gave
21. Their intersection contains the seven joint winners. All use
the 4 at position 2 in the page 40 table (`40.p2`) and allow
every denominator 2 on that page except position 17.

These are expected percentages correct on [other photographs](../176-shape/locations.md).
Each mark in a column has equal weight. For each rule I averaged
over all tied winners. The first two columns partition the third.

| Choice of examples | Six 4s outside page 101 | Two 4s on 101 | All eight 4s | Eight list 2s |
|---|---:|---:|---:|---:|
| Uniform over 80 pairs | 66.53 | 40.20 | 59.95 | 50.91 |
| Equation | 84.26 | 62.50 | 78.82 | 50.52 |
| Average of individual labels | 84.26 | 62.50 | 78.82 | 50.52 |
| First factor alone | 84.61 | 68.75 | 80.64 | 52.22 |
| Second factor alone | 83.44 | 63.62 | 78.49 | 49.89 |
| Keep the chosen 4, random 2 | 83.10 | 54.69 | 76.00 | 48.00 |
| Keep a winning 2, random 4 | 68.26 | 44.87 | 62.41 | 53.41 |

The [planned](plan.md) transfer test passed. On the six 4s the gain
was 17.73 points and the list loss was 0.39 points. Keeping just the
chosen 4 preserved most of that gain. **Joint scoring added zero**
against a required two points over the individual average. In this
case the arithmetic can supply the labels, and separate scoring
works equally well once we have them.

Moving the two factor boxes together by up to two pixels on each
axis left the equation winners unchanged at all 25 placements.
Selecting on the mean over placements also gave the same winners.
Moving the target boxes instead gave mean accuracy of 84.26% on
the six 4s and 51.35% on list 2s, against 66.10% and 50.91% for
uniform pairs.

## Can the 2 in 256 resolve the tie?

After seeing the tie I [planned a second comparison](tie-plan.md)
and [fixed the location](https://github.com/JUrban/gb1/commit/4d45f3fb)
of the first digit in 256. Keep `40.p2` as the 4. Either use the
new 2 directly or choose the most similar of the seven tied 2s
by mean whole-digit similarity in the square and aspect-preserving
views, as in [181](../181-pick/README.md). The match was the
first denominator 2 on [40.03](../../../edition/pages/p040.md).

| Example of 2 | List right | Wrong | Skip | Text 4 right | Wrong | Skip |
|---|---:|---:|---:|---:|---:|---:|
| Average over seven | 50.52 | 26.31 | 23.16 | 78.82 | 1.04 | 20.14 |
| First digit of 256 | 80.90 | 10.42 | 8.68 | 78.82 | 1.04 | 20.14 |
| Its nearest match, 40.03a | 91.67 | 6.94 | 1.39 | 78.82 | 1.04 | 20.14 |

The matched example improved on the seven-way average on **all
eight list marks**. It got seven right on every draw. On 17.03 it
succeeded one third of the time, where direct use never succeeded.
Neither method lost accuracy on any of the eight 4s. On the single
2 inside a sequence ([89.08](../../../edition/pages/p089.md)) both
scored zero, down from 13.49%. The result is specific to lists.

Two further checks separate the effects. Matching over **all eight**
denominators still chose 40.03a. Using the 2 of 256 directly also
gave 98.61% on the original equation. So the arithmetic score alone
cannot explain the gain on lists. Shifting the new box reproduced
all the results, as all 25 placements contained the same ink after
tight cropping.

**For Alice.** Would a 2 inside another multi-digit number select
a good list example? Choose new numbers by the working transcription
before looking at their handwriting. With `40.p2` fixed, compare
each 2 directly, its nearest page 40 denominator and the fixed
40.03a. Exclude the source photograph from scoring and separate
lists from sequences. The [page endings](../182-ending/README.md)
gave only 36% with matching, so a single success on 256 gives
little assurance about the next number.

## Reproduce

Started at `d8badb71`, worker through `f99f1a49`.
[Plan](plan.md) `0bb83ff0`, [equation reader](equation184.py)
`d88b7aef` and [follow-up plan](tie-plan.md) `c672cdd4`.
Use [183's environment](../183-skips/README.md#reproduce) and
original development photographs. From this directory run

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B equation184.py
python -B product184.py
python -B test184.py -v
```

For the competing 8, draw one page ending and one formula example
uniformly, averaging the subscript and denominator sources equally.
Pick the closer 8 by mean squared distance to both factors in log
width, height and stroke thickness. For transfer choose the 8
separately for each target as in 183. Split ties in distance and
selection scores within 1e-10 equally. The scripts print all three
outcome rates. Tests enumerate the shared draws independently,
reconstruct the choices and replay readings using squared distances.

These are retrospective checks on familiar, hand-located marks
with working labels. The exponent, product and layout were supplied.
The draws and placements reuse the same handwriting. No edition or
benchmark changes.
