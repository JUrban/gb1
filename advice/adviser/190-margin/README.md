# Study 190 · Which side needs the other 2?

**Check the examples on 86.10 first.** In a simulation with
one misleading index in each trio, changing how the reader split
just the 11 and 12 on this line raised the score on page 83 from
**51 to 86 correct pairs in 110 trials**. Changing only the
targets on 83 gave 45. Even with the intact trio, changing those
two examples raised the score from 2/5 to 5/5.

The 110 trials reuse five target boxes. These are changes to the
reader's input on 1929/30 development photographs. No manuscript
correction follows from them.

## Choosing a side without seeing the target

[189](../189-source/README.md) found that when all three indices
have a 1 on one side, borrowing a 2 from the other side often
helps. Sharing in both directions risks damaging the good side.
The [plan](plan.md) asks if the reader can choose where to borrow.

Shuffle three source indices. As in [188](../188-parallels/README.md),
name them 11, 12 and 21 by the best of six assignments. For each
digit named 2, subtract its similarity to the 1 on 35.11 from
its similarity to the 2 on 40.03a. Call this the margin. **Only
at the position with the smaller margin**, use the mean of both
2 similarities when reading a target. Use position-specific
examples for everything else. A tie within 1e-10 leaves both
positions alone. No target or answer enters the choice.

* **A** uses 189's examples after the arrow on
  [83.09](../../../edition/pages/p083.md) and on
  [86.09](../../../edition/pages/p086.md).
* **B** uses the first three before the arrow on 83.09 and
  the first three numeric pairs on 86.10–11. Both read 11, 12, 21.

Each set has two intact trios and 45 single swaps. Replace each
index with each eligible 11, 12, 21 or 22 on its page outside the
trio. Read the ten boxes outside the opposite trio on page 86
or the five on page 83. All 94 trios are distinct. Both sets reuse
the same [hand-located ink](../162-count/matrix.tsv), with some
previous targets now serving as examples.

## When one side lacks a 2

Each set has 15 such trios, nine missing the left 2 and six
missing the right. These labels are used for scoring only.
The table counts correct whole pairs. Left, right, weaker and
stronger share 2s only at that position. Coin averages left
and right. The last column shares both 1s and 2s everywhere.

| Set and source | Side found | Pairs | Separate | Left | Right | Coin | Weaker | Stronger | Share 2s | Share both |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A from 83 | 5/5 | 50 | 26 | 36 | 31 | 33.5 | 44 | 23 | 38 | 40 |
| A from 86 | 8/10 | 50 | 23 | 30 | 27 | 28.5 | 34 | 23 | 26 | 30 |
| A total | 13/15 | 100 | 49 | 66 | 58 | 62 | 78 | 46 | 64 | 70 |
| B from 83 | 5/5 | 50 | 23 | 36 | 26 | 31 | 44 | 18 | 34 | 38 |
| B from 86 | 5/10 | 50 | 23 | 30 | 24 | 27 | 26 | 28 | 25 | 33 |
| B total | 10/15 | 100 | 46 | 66 | 50 | 58 | 70 | 46 | 59 | 71 |

The weaker side beat the coin and sharing 2s in both directions
in each set overall. It fixed 29 pairs and broke none in A,
fixed 26 and broke two in B. B fell short of the predicted 11
sides. In 189's missed swap on 83.09 (x = 1771 replaced by 171)
both margins were positive, +0.28203 left and +0.03707 right.
The reader helped the right side and recovered 8/10 as predicted.
A rule requiring a negative margin would have missed it.

## When the reader cannot know a 2 is missing

| Cases | Pairs per set | A separate | A weaker | A share both | B separate | B weaker | B share both |
|---|---:|---:|---:|---:|---:|---:|---:|
| Intact | 15 | 14 | 14 | 14 | 11 | 11 | 14 |
| Same label | 80 | 72 | 71 | 76 | 66 | 66 | 72 |
| Missing a 2 | 100 | 49 | 78 | 70 | 46 | 70 | 71 |
| Other duplicates | 60 | 51 | 49 | 56 | 41 | 42 | 56 |
| Insert 22 | 60 | 49 | 51 | 53 | 33 | 34 | 47 |
| All changed labels | 220 | 149 | 178 | 179 | 120 | 146 | 174 |
| Same changes tested on 93.05 | 66 | 46 | 53 | 58 | 31 | 33 | 52 |

The apparent advantage over sharing both digits disappears on
the full mix. On changed trios from 83, weaker versus share both
was 95 versus 93 of 110 in each set. From 86 it was 83 versus 86
in A and **51 versus 81** in B. On [93.05](../../../edition/pages/p093.md)
each of the 33 changed trios reads the same two 12s. There are
no negative examples of 12 there.

Keeping the names fixed and varying only the reference 2 over
eight denominators on page 40 gave 11–15 sides found in A and
9–15 in B. Scores on changed trios ranged from 178 to 186 in A
and 144 to 164 in B. With separate components wherever possible
throughout, including naming, the fixed 40.03a found 14 and 15
sides. Weaker versus share both then gave 181 versus 181 and
176 versus 174. The choice of cut can reverse the ranking.

## Five mistakes from the same two examples

[Follow-up](cut-plan.md) after seeing the primary results.
All five wrong side choices in B came when the 21 on 86.11
(x = 349) was replaced. Each time the reader named the same
11 at x = 368 on 86.10 as 21 and kept 12 at x = 588. The
two proposed 2s had margins +0.26657 and +0.25818. That sent
help to the right while the left had no 2. Five donors gave
the same comparison.

Replace the vertical cut by separate connected components where
available. Keep all other cuts fixed. The six cases below are the
six substitutions leaving the left side without a 2 on page 86.
The remaining columns cover all 22 changed trios from that page
and the intact trio. Use the weaker position in every row.

| B from 86, changed cuts | Sides found /6 | Six cases /30 | Changed /110 | Intact /5 |
|---|---:|---:|---:|---:|
| None | 1 | 13 | 51 | 2 |
| 11 at 368 | 6 | 14 | 62 | 4 |
| 12 at 588 | 6 | 22 | 72 | 4 |
| Both on 86.10 | 6 | 26 | 86 | 5 |
| All sources | 6 | 26 | 86 | 5 |
| Only targets | 1 | 11 | 45 | 2 |
| Sources and targets | 6 | 25 | 88 | 5 |

Both examples mattered. Changing the left half of the 11
increased its ink from 460 to 505 pixels and lowered its margin
to +0.13414. Changing the right half of the 12 reduced its ink
from 505 to 424 pixels and raised its margin to +0.34444.
**Either change in the margin calculation alone** recovered
all five choices and raised the six-case score from 13 to 21.
Using the same changes individually only to compare with targets,
keeping the old names and side choices, gave 7 and 11.
The same stroke can help choose a side and hurt a direct match.
Changing both boxes throughout gave the same names, choices and
pair outcomes as changing every source across all 31 trios from 86.

**For Alice.** A new test could flag a reference when its
component and vertical cut disagree about which side needs
help. On a disagreement, compare sharing both digits with
showing both cuts to a reader. Include intact controls. Test
the rule on another passage with a different digit combination,
such as the 3s on 86.04–05. The overwritten first index on
86.05 needs its own uncertainty mark in scoring.

## Reproduce

Started at `b953f49e` with worker through `f99f1a49`. Plans
`d5f60034` and `2c205de2`. Use [189's environment](../189-source/README.md#reproduce)
and original development photographs. From this directory run

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B margin190.py
python -B cut190.py
python -B test190.py -v
```

[Main report](margin190.py) prints A then B, with `None` for both
directions combined. In the [cut report](cut190.py), N changes
the split for naming, M for the margin, R for reading targets.
Suffixes .0 and .1 restrict changes to left and right halves.
[Tests](test190.py) replay squared feature distances, verify the
source and target sets, reverse the example order without targets
and isolate the two margin changes. No edition or benchmark edits.
