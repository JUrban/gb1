# Checks after seeing the planned results

Adding the full component score raised agreement from 40 to 44
signs with local list rules. On proofs it cut independent agreement
from 100 to 95, and raised joint agreement from 107 to 109. With
letters hidden and one answer per photo, both got 38/55.

1. On 47–48 report ties, the worst maximizing legal solution and
   the no-ink control. Repeat 100 times moving both target windows
   of each formula together by up to five pixels on each half-scale
   axis. Use Python Random, seeds 140000 through 140099, x then y
   in the order of the 22 centres. Keep the missing window at zero,
   the training image fixed and the local constraints unchanged.
   Compare baseline and full on the same shifts, including perfect
   and uniquely perfect counts. Repeat the comparison for the
   side-and-component model, where zero scores could tie.
2. On 49–51, a real bar can touch the letter or another line,
   so missing the component should not count against the mark.
   Try a one-sided update. At a nonzero full component measurement
   take the larger of the baseline and augmented log odds. Keep
   the baseline elsewhere. Replay the independent, linked and
   hidden-letter scores. Include an unconditional maximum control.
   Do not tune a threshold or treat these checks as new test data.
