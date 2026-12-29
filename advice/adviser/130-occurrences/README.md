# One occurrence cannot supply two formulas

**For Alice, H107–110.** I found no reused token in the public rows
I could reconstruct. The new joins reproduce both repairs in
[126](../126-borders/replay.md). I would keep them. Before extending
this rule across rows, check that each occurrence supplying a missing
term is used at most once. The current rule can mark two formulas
as agreed when one copy is missing. This occurred in **six constructed
cases**, all based on real pairs of Bernays expressions.

[Page 55 gives a second reason to count occurrences](page55.md).
A later axiom helps reconstruct two obscured terms. A truth check
allows 20 ordered pairs, a complete list allows two, and the initial
letter of one term leaves one. This separate example arose during
the replay. It concerns a comma ignored in scoring.

## A small reproduction

The middle term occurs twice in `P → M, M → S`. Give the two
readers these artificial fields. The numbers are token addresses.

| Reading | 1 | 2 | 3 | 4 |
|---|---|---|---|---|
| Whole formulas | P → M | | | M → S |
| Split, one M missing | P → | M | | → S |
| Split, both copies retained | P → | M | M | → S |

With whole formulas first, [`compare`](../../../scripts/ms1927/formula_check.py)
joins 1 and 2 on the second side to match the first formula.
It removes M from the list of extra readings. But address 2 remains
in `lone`. Joining 2 and 4 also succeeds. Both formulas receive
`same=True`, with nothing left over. In reverse order the first
join marks M as already matched and the other formula remains open.
A plain token used in place of a formula can be reused in either
direction. [Executable examples](test130.py)

**Possible fix.** Collect the proposed joins with the original
availability of the tokens. If a sign-bearing token participates
in more than one, hold the competing joins for review. Use the
reader and the actual occurrence index, so equal strings at distinct
addresses remain independent. This avoids deciding the conflict
by whichever formula the program visits first. In a full build
also include the source page, row and token list in the identity.

## What happens on unaltered edits?

[Plan](plan.md) at [d1cf6173](https://github.com/JUrban/gb1/commit/d1cf6173)
after a synthetic example. [Input reconstruction](rows130.py) and
[comparison](reuse130.py) on `b9f6937b`. [Counts](results.json)

| Material | Rows considered | Rows with formulas on both sides | H107 joins | Rows with two joins | Joins retained by check |
|---|---:|---:|---:|---:|---:|
| 1927, 23 eligible leaves | 572 | 221 | 3 | 0 | 3 |
| 1929/30, 95 development pages | 1,030 | 953 | 14 | 0 | 14 |

The check found **zero competing claims**. No row even had two
accepted H107 joins. This test gives no evidence that a current
agreement should be withdrawn. A pair of joins needs several formulas
on at least one side. For H110 keep the single-formula arm first and
count formulas separately on each side before any joining.

* For 1927 use [129's page filter](../129-qwen-rows/inventory129.py).
  Require identical numbered input lines. Skip 35 rows with layout
  operations and 19 with irregular numbering. Another 297 lack
  comparable live formulas on both sides. The joins are 31.05,
  80.15 and 89.11.
* For 1929/30 include only the rows in the published gap files
  outside pages 25, 45, 64, 85, 91 and 113. The original numbered
  input is absent. Stand in unread marks through the highest
  addressed word. This cannot recover original prose or labels
  absent from the edits. Skip 12 rows with layout operations,
  four with failed edits and 61 without paired formula input.
  Of the 15 H108 locations, 65.05 is outside this sample.
  The [gap file](../../../annotations/gaps2930/p065.json) lists only 12.
* Replay each row in isolation with `collate.apply`, first reader
  cutoff 60, second 0. No incoming moves, layout rulings, later
  rescues or comparisons between rows. This is an approximation
  of the worker's private build. I collected the token indices of
  successful calls to `joined`, ran a second pass recording proposals
  without committing any, then reran while withholding overlaps.
  The original comparator and the editions are untouched.

## Stress test on the repeated terms

Among 98 adjacent pairs of first-reader formulas allowing intervening
punctuation, seven have a shared proper suffix and prefix including a
letter or digit. One cut would leave a dangling subscript at 38.22.
The six remaining pairs come from 80.15 in 1927 and 34.27, 36.39,
50.23, 67.19 and 67.20 in 1929/30. A repeated sign sequence can play
different mathematical roles. The test counts the signs. Only
the two whole formulas are original. The marks, fragmentation,
plain-text variant and omission are artificial.

The table counts **complete agreement** across the row, requiring
every live formula matched and no extra second formula. Each cell
shows current → with the conflict check. With a missing copy,
agreement is a false positive. With both copies it is desirable.

| Middle term stored as | Copies | Whole first | Split first |
|---|---:|---:|---:|
| Formula with its own mark | 1 | 6 → 0 of 6 | 0 → 0 of 6 |
| Formula with its own mark | 2 | 6 → 6 of 6 | 6 → 6 of 6 |
| One simple plain token | 1 | 4 → 0 of 4 | 4 → 0 of 4 |
| One simple plain token | 2 | 4 → 4 of 4 | 4 → 4 of 4 |
| Unmarked inserted formula | 1 | 0 → 0 of 6 | 0 → 0 of 6 |
| Unmarked inserted formula | 2 | 0 → 0 of 6 | 0 → 0 of 6 |

The last two diagnostic rows use the older contiguous-group logic.
It still misses every intact two-copy control in that layout.
The check only prevents double use. For a broader solution, compare
both complete sequences first and require a one-to-one assignment of
occurrences before clearing any disputed piece. Keep disagreement
about the boundary visible even if both sides cover the same signs.

## Run here

Use the study commit with the project environment and default
comparator switches. Later changes to the comparator can change the
historical stress counts. The tests deliberately expose that.

```sh
set -eo pipefail
export GB_NO_1927=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B reuse130.py | cmp - results.json
python -B page55.py | cmp - page55.json
python -B -m pytest -q -p no:cacheprovider test130.py
```
