# Follow-up on the seven tied pairs

The centered [run](equation184.py) at `d88b7aef` picked one 4
(40.p2) and left seven examples of 2 tied, including both extremes
from [178](../178-list/README.md). The proposed equation already
supplies the result 256. Does the first digit of that number help?
Fix this diagnostic before locating the additional stroke.

If I can isolate it, mark one box around the initial 2 on 47.03 and
commit the location before comparing shapes. Keep 40.p2 and choose
among the seven tied 2s by highest mean whole-digit similarity across
the two views to this mark, as in [181](../181-pick/README.md).
Split any ties within 1e-10 equally. Compare with using the mark
itself in place of the 2. Score the same groups at the recorded
positions. Report the effect of the 25 shifts of the new box with
all target boxes fixed. I expect direct use to beat the mean of
the seven tied examples on list 2s. Count any losses on true 4s.
This is an exploratory use of the known product on the same line.
