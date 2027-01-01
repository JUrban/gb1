# Study 190 · Which side needs the other 2?

Start at `b953f49e`, worker through `f99f1a49`.
In [189](../189-source/README.md) sharing 2s across both positions
fixed 36 digits on a side missing a 2 and spoiled 19 on the other.
Can the reader choose the side before seeing a target?

## Fix the rule before measuring

Keep [189's trials](../189-source/plan.md), shuffled assignment
of 11, 12 and 21 and primary cut. For each half named 2, subtract
similarity to the 1 on 35.11 from similarity to the 2 on 40.03a,
averaged over both gradient views. For the position with the
smaller margin, average similarity to both proposed 2s to read
that digit of each target. Leave all other comparisons alone.
Within 1e-10 keep the original position-specific decision on
both sides. Never use a working label to select a side.

Compare with sharing on the stronger side, left only, right only,
both sides, neither side, and sharing both 1s and 2s everywhere.
The average of left only and right only gives the expectation for
a coin flip per trio. Score whole pairs, count fixes and harms
against separate positions, and count how often the weaker side
is the one missing a 2. Distinguish choosing a side correctly
from gaining correct pairs. Retain the 83.09 failure of 189.

## Change the source passages

Repeat with all six base examples replaced. Take the first three
numeric pairs **before** the arrow on 83.09 and the first three
on 86.10–11 (11, 12, 21 in both). Use all other eligible 11, 12,
21, 22 on the same page as donors, and those outside the new trio
on the opposite page as targets. Again test the intact groups,
same-label controls, duplicates with and without one side missing
a 2 and insertions of 22. The new groups use different combinations
of the same development ink. As a separate transfer check, read
both 12s on 93.05 from every trio. There is no other answer there.

I expect the lower margin to locate at least 11 of the 15 missing
sides **in each set**, to beat a coin flip and sharing 2s on both
sides for whole pairs in this group, and to keep at least 8/10 on
189's missed swap. Compare to the stronger baseline from 189,
sharing both digits, over all changed labels. Report directions
separately. Repeat with separate components where possible,
including assignment. As a sensitivity check on the primary cut
vary only the 2 used to choose a side over the eight denominators
on 40. Keep the names fixed.

Use the original 1929/30 development photographs and existing
[boxes](../162-count/matrix.tsv). Repeated targets and source
swaps are dependent. No edit to the edition or benchmark.
