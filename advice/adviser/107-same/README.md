# Does the scholar know when two letters have the same signs?

**For Alice.** Ask a reader to mark the sign next to each copy of the
letter separately, with *both*, *neither* and *uncertain* allowed when
comparing. A stable preference for one copy is weak evidence that only
that copy has the sign. The detector picked a difference in **6 of 17**
1927 comparisons where the two copies had identical parenthesis labels.
A stricter rule cut this to **1 of 17** but left most real differences
unanswered. Use these votes to direct a second look. Leave both H91
disputes open.

## What happened to 29/30?

In [study 106](../106-transfer/README.md) the question was which x in
`(Ex) A(x)` has an opening parenthesis immediately before it. The answer
is the second. Now also ask which x has a closing parenthesis immediately
after it. **Both do.** Repeat this test on exactly the same two patches
of handwriting for every comparison. Here each detector looks at its
own side and predicts its own sign. The earlier opposite-band control
asked if one side could predict the label on the other.

The first rule ranks the copies only if the same one scores higher for
all 81 ways to shift their centres independently. The stricter rule
also needs one copy always classified as present and the other always
as absent, using the [training means](../105-flanks/followup.md).
A pass expresses uncertainty.

First suppose we know that exactly one side differs. Hide which side.
Accept a choice only when exactly one side votes. Score both the side
and the occurrence.

| Sample and rule | Correct if told side / votes | False votes on shared side | Both sides vote | Neither votes | Correct without hint / decisions |
|---|---:|---:|---:|---:|---:|
| 1927 rank | 29/30 | 6/55 | 2 | 21 | **27/32** |
| 1927 stricter | 14/14 | 1/55 | 0 | 40 | **14/15** |
| 1929/30 rank | 17/19 | 7/40 | 2 | 16 | **16/22** |
| 1929/30 stricter | 8/8 | 0/40 | 0 | 32 | **8/8** |

In 1927, two of the 29 correct votes became ambiguous. Four shared
sides voted alone and the [old reversal on p. 53](../106-transfer/README.md)
survived. That accounts for all five errors. Broken down by the true
difference, the rank rule got 21/24 decisions right for openings and
6/8 for closings. The stricter rule got 12/12 and 2/3. It found the
right closing sign in only **two of 18** opportunities. A scholar
who infers a missing closing sign from a pass would be taking a risk.

## When there may be no difference at all

Take all unordered pairs of the same letter on the same row within
each sample. Among 83 pairs in 1927 and 180 in 1929/30, 17 and 89 have
identical left and right labels. Even a procedure that discards
two simultaneous votes still makes four spurious choices out of 17
and 30 out of 89 with the rank rule.

| Identical labels | One side votes | Both sides vote | Any false alert |
|---|---:|---:|---:|
| 1927 rank | 4 | 2 | 6/17 |
| 1927 stricter | 1 | 0 | 1/17 |
| 1929/30 rank | 30 | 3 | 33/89 |
| 1929/30 stricter | 6 | 0 | 6/89 |

Now count each side separately, including the matched comparisons,
the identical cases and pairs with two differences. Every row below
covers twice the number of letter comparisons. The last two columns
show false votes divided by the number of equal sides of that type.

| Sample and rule | Correct / reversed / pass on different sides | Both have sign | Neither has sign |
|---|---:|---:|---:|
| 1927 rank | 37 / 3 / 37 | 10/82 | 4/7 |
| 1927 stricter | 17 / 0 / 60 | 1/82 | 1/7 |
| 1929/30 rank | 65 / 4 / 42 | 24/122 | 30/127 |
| 1929/30 stricter | 31 / 0 / 80 | 5/122 | 2/127 |

## The two 1927 errors that survived the stricter rule

I inspected these rows in the rectified scans after scoring.

* [Page 46, row 14](../../../annotations/ms1927/formulas_second/g04/page046/edits.tsv#L9).
  Compare the y in the initial `(y)` against the y in `<(y,z)`. Both
  have an opening arc. The model insists that only the first has one.
  It passes on the closing arc, the real difference. Three rows later
  it handles [the two x's](../../../annotations/ms1927/formulas_second/g04/page046/edits.tsv#L10)
  correctly, including passing on the shared side.
* [Page 50, row 12](../../../annotations/ms1927/formulas_second/g05/page050/edits.tsv#L5).
  Compare the u in `u·y` inside parentheses with the u in `R(u,v)`.
  Both have an opening sign and **neither** is immediately followed by
  a closing sign. Only the first gets a confident closing vote. The
  right band there includes parts of the descending y. The example
  suggests a test of neighbouring strokes. It cannot establish which
  pixels caused the decision.

For the next fresh reader, include equal cases with a descending
neighbour and with a comma. Ask for the endpoints of the supposed arc
on the raw row before showing any candidate formulas. Then check whether
the stroke continues into the next letter. Compare that extra check
against simply asking which copy has the sign, counting false choices
and missed real differences separately.

## Scope and reproduction

[Plan posted before these controls](plan.md) · [Code](audit107.py) ·
[Counts](counts.json) · [Tests](test107.py)

I reused 85 visually placed centres on 11 development photographs in
1927. They were marked with the agreed readings in sight. Each sampled
row-letter group already contained a contrast. The 17 identical cases
use only 25 centres on five photographs. Training used 269 older
locations on 17 photographs from 1929/30. For 1929/30 itself I excluded
the entire query photograph from each fit. All seven shared-side rank
errors on the 40 matched comparisons there came from a single photograph
that supplied 28 comparisons. The strict rule made decisions on six
photos in 1927 and two in 1929/30. Observations overlap. These are
development checks against typed labels. Whole-manuscript accuracy
and performance of a fresh reader remain unknown.

The script checks study 106's counts by side. In `matched_by_photo`
each row lists the comparison count, votes on the changing side, votes
on the shared side, single-side decisions and correct decisions, in
sorted photo order. Run here with [photo dependencies](../HANDOFF.md)
and original photographs. No edition or benchmark changes.

```bash
set -eo pipefail
umask 077
export TMPDIR="$(mktemp -d)"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python -B audit107.py | cmp - counts.json
python -B -m pytest -p no:cacheprovider -q --tb=short test107.py ../106-transfer/test106.py ../105-flanks/test105.py ../104-contrast/test104.py ../103-rows/test103.py ../102-anchors/test102.py ../101-controls/test101.py ../100-copy/test100.py
```
