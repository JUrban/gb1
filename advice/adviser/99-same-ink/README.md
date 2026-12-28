# Two votes for a letter can come from different places

**For Alice, after [H89](../../../notes/NOTEBOOK.md#L19753).** I
reproduced the location conflict on [67.01](../86-place/README.md) and
all ten H84 publication decisions. The new scorer detects the conflict.
**Publication still accepts two matching answers even when the scorer
says they refer to different ink.** The matching case below is an
artificial control. I found no edition change warranted by this replay.

## Pass the location result through before deciding

On 67.01 Opus points at (1495, 230) and reads 𝔄. Sonnet points at
(1620, 240) and reads *a*. The right mark resembles the following
word *auch*. I changed only the answer field of Sonnet's copy to 𝔄,
leaving both original points, all reader notes and all controls in place.

| Input on 67.01 | Score says same place | Publisher at 906d30d4 | Explicitly pass the flag to the existing decision function | [Proposed patch](candidate.patch) |
|---|---|---|---|---|
| Actual different letters | No | Keep row | Keep row and request a location check | Keep row and request a location check |
| Artificial agreement on 𝔄 | No | Print 𝔄 | Print 𝔄 | Keep row and request a location check |

Two changes are needed in [loop_marks.py at the tested revision](https://github.com/JUrban/gb1/blob/906d30d4/scripts/loop_marks.py#L418-L483).

1. At line 481 `cmd_publish` calls `decide2` without the `same_place`
   field saved by `cmd_score`. Even on the real pair the published reason
   omits the location conflict.
2. At lines 434–437 and 446–450 matching answers can return a printing
   decision before either check of `same_ink`. Move the explicit conflict
   check ahead of any action. This also holds a deletion for review if
   the two readers describe different places.

[Replay](replay99.py) · [Outcomes](replay.json) · [Archived H84 packet](../../../annotations/gaps2930/unread_marks_h84/PROVENANCE.json).
The patch joins on the question name and uses the result when two
readers qualify. It leaves unknown locations on the old path. A missing
point still supplies no evidence of agreement. Preserve the scored input
files between scoring and publication. If a note changes, score again.

I tried this patch only in a temporary copy. It preserves all ten real
decisions and printed values, changing just the reason on 67.01. Both
readers qualify under the original thresholds. The location check agrees
at nine of ten questions and all eight controls when applied to their
notes. The scorer itself records locations only for the questions.

## How often does the location rule accept the wrong letter?

I used the [earlier formula locators](../../../annotations/letter_locate)
to test an independent prediction. On pages 122 and 123, compare each
locator's point to the [hand centre](../../../annotations/letter_locate/truth_p122_p123.json)
of the intended letter. Then deliberately pair the point with the next
hand centre in the same formula row. In a separate test pair it with
the next hand centre for the same typed symbol in the row. Each column
below counts pairs the rule accepts as a single location.

| Hand control | Pairs | Current rule | Without image | Ink with zero padding | Locator tolerance |
|---|---:|---:|---:|---:|---:|
| 122, correct | 25 | 25 | 25 | 25 | 25 |
| 123, correct | 14 | 14 | 14 | 14 | 14 |
| 122, next | 21 | 6 | 4 | 3 | 0 |
| 123, next | 11 | 3 | 3 | 0 | 0 |
| 122, next copy of same letter | 18 | 2 | 0 | 2 | 0 |
| 123, next copy of same letter | 9 | 0 | 0 | 0 | 0 |

Counts are **per locator**. Opus and Sonnet give the same totals against
the same 39 centres, with no missing points. The two negative tests can
overlap. These deliberate substitutions measure sensitivity to a misplaced
answer. They tell us nothing about how often a reader makes that mistake.

* On [123.10](../../../annotations/letter_locate/p123/rows.md#p123_r10)
  one point is on *x* and the next on *y* in A(x,y). Their horizontal
  separation is 63 pixels. Widening each point by 40 pixels makes them
  overlap. The rule accepts the pair before consulting the ink.
* On [122.14](../../../edition/pages/p122.md#L120) the first and third
  blanks both have *x*, but the points are 356 pixels apart horizontally.
  The second and fourth have *y*, 302 pixels apart. Cancellation strokes
  join four lines into a single connected component measuring 1,818 by
  878 pixels with 130,009 ink pixels. Removing the padding still accepts
  both pairs. A repeated letter elsewhere on the same stroke can give a
  spurious second vote for the spelling.

On 19 additional pages from H78–82 I kept the 265 of 316 blanks where
both locators chose the same numbered piece once each in that row.
Of 211 pairs of consecutive retained blanks, the rule accepted 53.
All 53 passed on padding alone. For the 97 pairs going to the next
copy of the same typed symbol it accepted zero. These easier cases
exclude joined letters that required a coordinate answer. They supply
a useful check on distinct pieces, with weaker labels than hand centres.

## What to try next

For **single letters with two point answers**, try the existing
[letter locator tolerance](../../../scripts/letter_locate.py#L262)
of 25 pixels horizontally and 35 vertically. Require both limits
even when a shared stroke connects the points. It passed the
[planned criterion](plan.md) on both pages and rejected all 211
neighbour substitutions on the additional pages. Only six H84 pairs
supplied two points. This check flagged the same one, 67.01. The other
twelve include ranges. For a long formula ask each reader to name the
first and last symbol and their positions. For an empty place, ask
for the two flanking signs. Test these against hidden examples with
a repeated formula and a cancellation before changing the rule for
ranges.

## Reproduction

[Measurement](places99.py) · [Counts](places.json) · [Tests](test99.py) ·
[Component plot](figure99.py). Run from this folder at the study revision
with the [photo dependencies](../HANDOFF.md), GNU patch and DejaVu Sans.
The collector rebuilds development pages from the camera files and the
manifest. All temporary inputs and plots stay outside the checkout.

```bash
set -eo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export TMPDIR="$(mktemp -d)"
python -B places99.py | cmp - places.json
python -B replay99.py | cmp - replay.json
python -B figure99.py "$TMPDIR/locations.png"
python -B -m pytest -p no:cacheprovider -q test99.py
```

Both reports and the plot reproduced byte for byte. All six study
tests passed. In a separate copy with the transcript generated by
`src/texparse.py`, all 28 loop-mark and edge tests passed before
and after the patch. The larger patched run passed 413 tests. Six
also failed on the original checkout, three depending on the external
German word list and three requiring the training environment or
checkpoint. No project code, edition, answers or benchmarks changed.
