# Study 168 · Does cleanup still help when the proof is checked?

**Yes, on the fraction table on [page 40](../../../edition/pages/p040.md).**
After the proof check, removing small ink fragments still gained
**1.92 correct fractions out of 22** with square crops and **1.57**
with aspect preserved. Using the repeated pattern of arrows made the
biggest difference to getting all 22 right at once.

These are repeated readings of **one development table**. We know the
layout and the allowed fractions. The two disputed places remain open.

## Which readings improved?

Each row starts from the same photographs. Box uses the original
rectangles. Small drops each connected piece with fewer than one tenth
as many pixels as the largest piece inside that digit's rectangle, as
in [167](../167-strokes/README.md). Change only the query crops.
“Exact” counts settings where all 22 agreed fractions match.

| Evidence | Resizing | Box mean /22 | Small mean /22 | Box exact /1800 | Small exact /1800 |
|---|---|---:|---:|---:|---:|
| Ink alone | Square | 12.52 | 15.74 | 0 | 0 |
| Ink and proof | Square | 19.06 | 20.98 | 494 | 872 |
| Also choose return pairings | Square | 20.89 | 21.98 | 1539 | 1788 |
| Require adjacent returns | Square | 21.96 | 22.00 | 1794 | 1800 |
| Ink alone | Keep aspect | 12.21 | 15.18 | 0 | 0 |
| Ink and proof | Keep aspect | 18.33 | 19.90 | 70 | 88 |
| Also choose return pairings | Keep aspect | 21.10 | 21.98 | 1609 | 1788 |
| Require adjacent returns | Keep aspect | 21.99 | 22.00 | 1798 | 1800 |

For each resizing the 1,800 settings combine 72 choices of one
handwritten example per digit from [page 39](../../../edition/pages/p039.md)
with 25 placements of the digit boxes on the next photograph. Each
axis moves from −2 to +2 pixels. Each fraction gets the sum of the two
image similarities for each of seven possible values in eighths.
Use all 24 photographed positions as evidence. Score only the 22
agreed ones. Positions 18 and 21 contribute no reference labels.

* **Proof** ranks all 44,513,280 readings allowed by [158's argument
  check](../158-index/README.md#why-the-enumeration-is-exhaustive).
  It supplies the fixed opening rules, integer indices and layout.
  Neither digit of any of the 24 fractions is supplied.
* **Returns** add a condition. When a rule takes `(a, b)` to `c`,
  look for a rule taking `c` back to `b`. The search can place
  the returns in any of 48 arrangements, giving 1,536 candidate
  tables. Requiring each return to come immediately after the rule
  leaves just 32. All choices use the same total image similarity.

The proof check without return constraints met [both planned criteria](plan.md)
under each resizing. Cleanup improved the mean at **all 25 placements**
after averaging over the examples. Across placements, 64 of 72 example
sets improved and eight tied with square crops. All 72 improved with
aspect preserved. The gains came with some costs.

* With square crops Small fixed 2.00 and spoiled 0.08 fractions per
  setting, producing 378 newly exact readings and losing none.
* Keeping aspect, Small fixed 1.70 and spoiled 0.13 per setting.
  It made 28 readings exact and spoiled ten exact ones. At the
  original rectangles, mean accuracy rose from 18.92 to 20.19 but
  **neither method got all 22 in any of the 72 trials**. With
  square crops the corresponding exact counts rose from 20 to 34.

When the search could choose the return pairings, cleanup made 249
and 179 readings exact respectively and spoiled no exact ones.
At center both resizings gave 72/72 exact. I traced the remaining
12 failures per resizing to the same **two-pixel shift up and left**.
The search exchanged the returns on lines 06 and 07, moving positions
10–11 and 20–21. All three scored positions in those pairs were wrong.

## Why check the rest of the proof after fixing one digit?

Take the ½ at position 4 on line 04, the result of the return from
¼. Keep the original box placement and the proof check without
return constraints. Clean only this fraction. With square crops
this fixed its own reading 24 times in 72 trials, fixed two other
fractions and **spoiled 58 others**. With aspect preserved it fixed
its own reading 28 times and spoiled 66 others. Several other
positions can change when the best admissible table changes.

As a follow-up I reversed the order. With every other fraction
already cleaned, cleaning the fourth last fixed 36 readings there,
fixed four elsewhere and spoiled four elsewhere with square crops.
Keeping aspect, it fixed 40 there and changed no other scored
reading. The value of a local repair depends on the other evidence.

**For Alice.** Keep the two brackets and [H113's doubt marks](../../../notes/NOTEBOOK.md#L22601).
The return comparison assumes every return exists. Try a proof-valid
table outside those 48 arrangements, using the same photographed
digits in a different order. Can a reader detect an exception before
imposing the pairing? Count the extra errors caused by imposing it
and include unchanged controls.

## Reproduce

Based on `da4e1b3c`, worker through `f99f1a49`. [Plan](plan.md) at
`fd17e88c`, search and scoring at `316363b2`. After scoring I corrected
the grouping of the 72 example sets in a secondary breakdown. The
paired totals, means, exact counts and placement breakdown were
unchanged. [Follow-up](effects168.py) covers the order of cleanup at
position 4 and the failed return assignments.

Use [167's environment](../167-strokes/README.md#reproduce) with the
original development photographs. From this directory run

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B clean168.py
python -B effects168.py
python -B test168.py -v
```

[The solver](solve168.py) groups rules of the same shape. For each
unordered set of rules, placements of one shape are independent of
placements of the others, so their separate best scores can be added.
There were no tied winners. Tests compare selected placements with
full enumeration, check the original scores against 158, reproduce
167's local results across the grid and verify both breakdowns.
No photographic material or individual predictions are committed.
