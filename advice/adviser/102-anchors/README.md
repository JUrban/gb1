# Do the readers point to the same formula?

**For Alice on the [eight open marks](../101-controls/README.md).**
Start the next reading by asking who owns the ink. In five cases where
the text reader found nothing missing, **both** handwriting readers
typed something. In all five they point to compatible centres, although
only three pairs agree closely at both ends. On one of the five they
even typed the same signs. The other four disagreements cannot be
explained by simply dropping the start or end of the longer reading.

I would give a new reader the two neighbouring lines in the photograph.
Ask them to mark the last secure sign before the opening and the first
after it, then assign any intervening writing to the main line, an
insertion, a cancellation or a neighbour. Collect separate points for
the two anchors and their identities, even for an empty answer. Freeze
the locations before showing the argument or the other readings.

## Where the eight disagreements lie

I reconstructed the 30 page images in the [H90 packet](../../../annotations/ms1927/unread_marks_h90/README.md)
from the 1927 photographs and used the coordinates at the start of each
reader's note. I reproduced all **28/28** current location decisions
before grouping by the [H91 result](../../../annotations/ms1927/unread_marks_h91/README.md).
The table counts pairs of locations that pass each check.

| H90 replies when H91 said nothing and the mark stayed | Marks | Current | Both ends | With ink rescue | Centre check |
|---|---:|---:|---:|---:|---:|
| Both supplied signs | 5 | 5 | 3 | 4 | 5 |
| Signs and cannot read | 1 | 1 | 1 | 1 | 1 |
| Signs and nothing | 1 | 1 | 0 | 0 | 0 |
| Cannot read and nothing | 1 | 0 | 0 | 0 | 0 |
| All eight | 8 | 7 | 4 | 5 | 6 |

For the last two single cases, first establish **where** each reader
looked. For the five at the top there is a stronger reason to check
ownership. In an exploratory check **none of the ten typed answers**
occurs even as a contiguous run of signs in a displayed formula in its
own H90 prompt (target row and up to two rows each side). I excluded
the picture and used [study 100's sign comparison](../100-copy/audit100.py).
A nearby formula may still have been typed incorrectly or omitted.
The handwriting readers may also be mistaking shorthand for longhand.
There is no key for these marks. This evidence alone settles none.

## How much location agreement is enough?

The [current check](../../../scripts/loop_marks.py#L363) requires two
points to be within 25 pixels horizontally and 35 vertically. If either
reader provides a range it accepts boxes that meet after expanding each
by 40 pixels, or centres that lead to the same connected ink. For example
a span from 100 to 160 and one from 160 to 220 on the same line pass.
They can denote different pairs of letters.

* **Both ends** applies the point tolerance to each corresponding end.
  H90 supplies a single y for the whole span.
* **With ink rescue** also accepts an end within double that tolerance
  when the nearest ink within the worker's 30 pixel search window belongs
  to the same connected component. Two points keep the original rule.
* **Centre check** accepts the strict result or two ranges whose
  horizontal centres each lie inside the other's range and whose y
  values differ by at most 35 pixels. I added this exploratory check
  after looking at the strict results. See the [original plan](plan.md).

| Constructed letter spans on 1929/30 pp. 122–123 | Pairs | Current | Both ends | With ink rescue | Centre check |
|---|---:|---:|---:|---:|---:|
| Same two letters | 31 | 31 | 31 | 31 | 31 |
| Shift the pair forward one letter | 24 | 24 | 0 | 0 | 0 |
| Next disjoint pair | 17 | 6 | 0 | 0 | 0 |
| First letter alone | 31 | 31 | 0 | 0 | 0 |

These counts hold **separately for each locator**. They use the same
seven rows and overlap heavily. I took consecutive numbered letter
blanks with increasing x, joined the two estimated coordinates using
their mean y and compared against the [hand centres](../../../annotations/letter_locate/truth_p122_p123.json).
Intervening punctuation and operators are possible. The locator saw
the formula structure. A real reader has to choose its extent too.

| Actual H90 coordinates | Pairs | Current | Both ends | With ink rescue | Centre check |
|---|---:|---:|---:|---:|---:|
| Hidden formulas | 8 | 8 | 6 | 6 | 8 |
| Planted empty places | 6 | 6 | 0 | 1 | 2 |
| All real questions | 28 | 26 | 16 | 18 | 23 |
| Of those, printed as doubtful after H91 | 3 | 3 | 3 | 3 | 3 |
| Of those, taken out after H91 | 2 | 2 | 0 | 0 | 2 |

Both readers answered all 14 controls correctly. Four formula controls
have two ranges. **Artificial truncation** to the first or last point of
either reader passes the current rule in all 16 variants, the other
checks in zero. Those variants come from just four originals.

On the earlier [H84 packet](../../../annotations/gaps2930/unread_marks_h84/PROVENANCE.json)
the centre check kept two of three formula controls where both readers
were right, plus the one where one was wrong. It kept one of four
correctly answered empty controls. One real H84 question had a vertical
range and is excluded from the horizontal checks. A correct answer is
evidence about the content, with no hand labels for the exact endpoints.

**Use the checks to route review.** The strict rule fails all six
correct H90 empty controls. Readers can bound a gap with different
flanking items. Its two failures on the actual removals therefore
give little reason to reverse those decisions. For the next controls,
include two adjacent formulas sharing a letter and require readers
to identify the same printed neighbours of a deliberately empty gap.
Score content, row ownership and span agreement separately.

## Reproduce

Use the [photo dependencies](../HANDOFF.md) in this directory. The
[measurement](scan102.py) reconstructs the 130 px margins, checks that
the archived enlargement fits each image and uses the repository ink
mask. All 28 control report centres and 55 of 56 real ones lie inside
the recorded detail boxes, as in H90. The exact private H90 bitmaps
were unavailable. The current decisions also reproduce without any ink
fallback, so agreement alone cannot certify pixel identity. Hand
controls use the [development photo loader](../99-same-ink/places99.py).
No fresh reading, edition change or benchmark change. Only [aggregate
counts](counts.json) are saved here.

```bash
set -eo pipefail
umask 077
export TMPDIR="$(mktemp -d)"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B scan102.py | cmp - counts.json
python -B -m pytest -p no:cacheprovider -q test102.py ../100-copy/test100.py ../101-controls/test101.py
```
