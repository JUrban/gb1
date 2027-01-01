# Study 186 · Which half contains the 2?

**If the argument independently requires exactly one 2, the ink
can help choose its position.** With one example each of 1 and 2,
the reader picked the correct position in all 20 eligible numbers.
A stricter rule that also checked for a single 2 found
10 of the 20 and falsely reported one in two handwritten 11s.
Keep those two questions separate in the scholar loop.

## What the reader saw

I gave the reader the outer boxes of [28 complete two-digit
indices](../162-count/matrix.tsv) and [two page references](../185-numbers/references.tsv)
from five 1929/30 photographs. The last 22 on 83.09 is clipped
and stays out. Each box gets one vote. Twenty contain exactly
one 2. For the five 11s, three 22s and two 13s, any claim of a
**single** 2 counts as a false call.

I used [185's split](../185-numbers/numbers185.py) at the least ink
between 35% and 65% of the box width, breaking ties toward the
middle and then left. Each half loses components smaller than a
tenth of its largest before trimming. Compare gradient histograms
by cosine similarity on square and aspect-preserving crops.
The examples are the first denominator 2 on [40.03](../../../edition/pages/p040.md)
and the first definition index 1 on [35.11](../159-slip/indices.tsv).
No page, formula, count or label enters the side scores.

## How much does knowing the count help?

The first two rules assume one 2. Choose the half with the higher
mean similarity to 2, or the higher **margin** (similarity to 2
minus similarity to 1). The third requires the two views to agree
on the side closer to 2. The strict rule requires both views to
prefer 2 over 1 on one side and 1 over 2 on the other. Skip ties
within 1e-10. Preferring 1 here does not identify the other digit.

| Rule with 40.03a | Correct /20 | Wrong side | Skipped | False calls /10 | Correct with random 2 /20 |
|---|---:|---:|---:|---:|---:|
| Closer to 2 | 19 | 1 | 0 | 10 | 18.125 |
| Higher margin | 20 | 0 | 0 | 10 | 18.125 |
| Views agree on side | 18 | 1 | 1 | 9 | 16.875 |
| Strict | 10 | 0 | 10 | 2 | 11.875 |

Always guessing right got 13/20. Picking the side **less** like
the 1 alone also got 13/20. With the 2 alone, 19 clears the
[planned](plan.md) 16, but gains only 0.875 over the exact mean
of the eight page 40 denominators, short of the predicted two.
Three others tied at 19 (positions 1, 4 and 17). The strict rule
missed both the target of 12 correct and the limit of one false call.

Both forced choices got all ten 12s and all five 21s. The strict
rule located five and four respectively, plus the 2 in 32.
Here are the counts by photograph with the primary cut. A dash
indicates a photograph with no controls.

| Page | Single 2s | Closer to 2 correct | Margin correct | Strict correct | Strict false / controls |
|---|---:|---:|---:|---:|---:|
| 57 | 1 | 1 | 1 | 0 | — |
| 66 | 1 | 1 | 1 | 0 | — |
| 83 | 5 | 5 | 5 | 4 | 1/3 |
| 86 | 11 | 10 | 11 | 4 | 1/7 |
| 93 | 2 | 2 | 2 | 2 | — |

**The one reversal** was 32 in the middle of [86.05](../../../edition/pages/p086.md).
Both views matched the 3 to the example of 2 more closely than
the actual 2. The left digit also looked much more like the 1.

| Half of 32 | Mean similarity to 2 | To 1 | Margin |
|---|---:|---:|---:|
| Left | 0.60436 | 0.64646 | −0.04210 |
| Right | 0.50324 | 0.37670 | +0.12654 |

That puts the 2 on the right, consistent with the chain
`A₁₃ ∧ A₃₂ → A₁₂`. It leaves the overwritten first index
of the **preceding** term open.

## Can a different split or a second 1 prevent false calls?

Moving the cut two pixels left and right gave 19 and 18 correct
with the 2 alone, 20 and 19 with the margin. The right shift
reversed 23 on 86.04. The strict rule got 7 and 11 correct,
no wrong sides and 1 and 2 false calls respectively.

[Separating connected strokes](../185-numbers/cuts.md) was possible
in 15 singles and five controls. On that same subset, straight and
component cuts both gave 14 correct with the 2 alone and 15 with
the margin. Strict hits rose from 7 to 10. Using components where
possible and the original cut elsewhere gave 13 hits and no wrong
sides. **Both false calls survived.** The photographs show distinct
strokes in both 11s. The reader chose the right digit of the first
11 on [83.09](../../../edition/pages/p083.md) and the left on 86.10.

In an [exploratory follow-up](ones-plan.md) I tried all eight
isolated 1s in the same inventory, six from 83 and two from 93.
Exclude the target photograph, then give equal weight to each
eligible photograph and each 1 within it. Replace 35.11 or add
the new 1, taking the higher similarity per half and view.
These are expected counts with the primary cut and 40.03a.

| Example of 1 | Strict correct | Wrong side | Skipped | False calls | Margin correct |
|---|---:|---:|---:|---:|---:|
| 35.11 | 10 | 0 | 10 | 2 | 20 |
| Replace | 10.833 | 0.083 | 9.083 | 1.667 | 19.583 |
| Add | 12.833 | 0.083 | 7.083 | 1.500 | 19.667 |

Adding either 93 example removed the call on 83.09. On 86.10
the error survived three of six examples from 83 and both from
93. That removes 1.25 old false calls in expectation, meeting
the prediction on those two cases. But 0.75 new ones appeared
on 22 at 86.03 (1/12), 13 at 86.04 (7/12) and 13 at 86.05
(1/12). The net reduction was only half a call. The 12 on
86.10 also acquired a 1/12 chance of a wrong side.

**For Alice.** On 83.09 the four indices before the arrow should
exhaust 11, 12, 21 and 22. The four fully numeric pairs on
86.10–11 give another such set. Can a reader given that
inventory recover each assignment from the ink alone? Shuffle the
boxes to hide position, score all 24 permutations and compare
with independent readings. Then replace a box with a different
handwritten instance of an index already present. Can the reader
flag the broken inventory? Otherwise the formula could quietly
force a 2 into an 11.

## Reproduce

Started at `b3099318`, worker through `f99f1a49`.
[Plan](plan.md) `8357c2c1`, [reader](locate186.py) and
[second plan](ones-plan.md) `b4c078ff`. Use [185's environment](../185-numbers/README.md#reproduce)
with the original development photographs. From this directory run

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B locate186.py
python -B ones186.py
python -B test186.py -v
```

The first script lists decisions in table order for each box,
identified by page, row and left coordinate. A dot means skip.
In the [follow-up](ones186.py) −1 means skip, 0 left and 1 right.
[Tests](test186.py) replay the decisions using squared distances
and check reversal, ties, outcomes and photograph weights.

This retrospective test reuses hand-located boxes with working
readings. Eleven of the twenty singles come from one photograph.
It cannot establish accuracy on unseen pages. No edition or
benchmark changes.
