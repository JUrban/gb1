# Study 171 · Check the numerator before accepting a swap

**One handwritten 3 fooled both readers.** On [40.06](../../../edition/pages/p040.md)
the order search proposed (½, ¼) instead of the simulated (¼, ¾)
in 22,676 of 27,000 settings. Checking just the two numerators with
examples from page 35 cut this to **2,988**, all from one of the
three photographed ¾ marks. A follow-up checking nearby crops
cut it to **312**. Both checks kept every simulated (½, ¼) swap.

This is a test of a specific proposed reading on one familiar table.
It uses repeated views of the same marks and hand-located boxes.
Declining a swap leaves the reading open. No manuscript change follows.

## What the separate reader added

[170](../170-holdout/README.md) allowed either pair of free premises
to reverse. With the original ¼ at position 12 and the three ¾
substitutions at 13, I reproduced its 4,611 alarms in 5,400 settings.
Of these, 4,565 actually proposed (½, ¼) here. The separate page 35
check left 684 of those proposals.

Now use **all five** agreed quarters with each of the three ¾ marks.
The original three cases are part of these 15. The proof search
raised 22,901 alarms, including 225 at the other pair. All 22,676
alarms here proposed (½, ¼). For positive controls, exchange each
quarter and each of six halves into the two slots, then reverse the
premises. No method flagged any of the 54,000 intact settings.

| Check on the specific proposal | True swaps accepted /54,000 | False swaps accepted /27,000 | Reversed pairs retaining ≥95% | Substituted pairs with ≤5% false swaps |
|---|---:|---:|---:|---:|
| Accept directly | 54,000 | 22,676 | 30/30 | 0/15 |
| Page 35, gradients | 54,000 | 2,988 | 30/30 | 10/15 |
| Page 39, gradients | 34,848 | 1,694 | 1/30 | 10/15 |
| Page 39, blurred masks | 23,232 | 1,028 | 0/30 | 10/15 |
| Page 35, five crops, exploratory | 54,000 | 312 | 30/30 | 15/15 |

Each pair has 25 crop placements and 72 sets of examples from page 39
for the square proof search. Keep its zero cutoff. The separate check
sees only the isolated [Small](../167-strokes/README.md) numerator
crops. Compare each with one example each of 1 and 3, using both
square resizing and resizing with proportions preserved. Require a
unique same answer from both views. Two 1s support the proposal,
either 3 opposes it, and otherwise the reader passes.

The primary reader uses two definitions from [page 35](../../../edition/pages/p035.md)
and [166's gradient descriptor](../166-reader/read166.py). Its vote
is the same across all 72 example sets for each placement. The two
other readers reuse the proof search's examples from page 39, with
six distinct 1 and 3 combinations. The page 35 reader explicitly
opposed 18,476 false proposals and passed on another 1,212. The page
39 gradient check lost 9,972 true swaps to objections and 9,180 to
passes. Blurred masks lost 23,556 and 7,212 respectively.

## Why one 3 mattered

The page 35 reader recognized every agreed 1 across 13 marks and 25
placements. Four of the five 3s also held at every placement. The
remaining 3, from position 7, got ten votes for 3, ten for 1 and
five passes across 25 distinct masks. Removing small fragments
changed none of those votes. At the original horizontal position,
moving the window vertically from two pixels up to two down gave
**3, 3, pass, 1, 1**. Every window touched ink at the bottom and left.

| Source of ¾ | False claims before check | After one crop | After five crops |
|---|---:|---:|---:|
| 6 | 8,366 | 0 | 0 |
| 7 | 5,460 | 2,988 | 312 |
| 22 | 8,850 | 0 | 0 |

**Exploratory check.** Fixing the numerator window at the original
center gave zero false acceptances because the difficult mark got a
pass. Requiring agreement across five or 25 fixed placements did no
better. To test sensitivity to where the reader starts, I then moved
the center with each of the 25 proof placements. Require both 1s
there and at four neighbors two pixels up, down, left and right.
The worst false count per substituted pair fell from 684 to 72 out
of 1,800. I chose this check after seeing the errors. It needs an
independent test before use.

**A limit on the question.** The two-choice reader called both 5s
a 1 on all 50 presentations. Of 50 presentations of 7 it gave five
1s, 35 threes and ten passes. Adding 5 and 7 from the same definitions
recognized all 50 fives and 46 sevens. But of 325 presentations of
1, only 194 survived, 40 became 7 and 91 became passes. Requiring
ones at the fixed five placements then kept only 3,600 of 54,000
swaps. The restricted question needs independent support for the
possible digits.

**For Alice.** Can the surrounding proof supply that restriction?
Hide the two premise images and allow single replacements as well as
reversals. Count which numerator pairs the remaining evidence still
permits, including cases where a 5 or 7 would make the two-choice
check unsafe. Keep [H113's doubt marks](../../../notes/NOTEBOOK.md#L22601).

## Reproduce

Started at `1dcffb80`, worker through `f99f1a49`. [Plan](plan.md)
at `27fdf921`, scoring at `a9a4447b`, [follow-up](follow.md) at
`b0d8cac0` and fixed checks at `2892156b`. Use [170's environment](../170-holdout/README.md#reproduce)
and the original development photographs. Positions 18 and 21 remain
outside grading, perturbations and numerator checks. Run here with

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B top171.py
python -B stability171.py
python -B offset171.py
python -B test171.py -v
```

The tests compare isolated votes with distances to separate examples,
check the search against moving the ink through three orders, verify
all 75 simulated tables and replay the fixed and moving checks.
Only code and aggregate results are included.
