# Can a passage with no 3 teach us which role is 3?

[First comparison](three191.py) after `9ee3f154`. With external
1 and 2 the reader assigned 123 to **both** source clauses.
From 86.05 it then invented 15 instances of 3 on 42 control
digits. The primary control predictions and working labels are
already known. This follow-up tests a mechanism on familiar ink.

Give only the information that the seven complete pairs on
[83.09](../../../edition/pages/p083.md) contain no 3. Keep the
individual labels, order and balance hidden. For each digit of
that passage find the role a, b or c with the highest average
similarity to its occurrences in the source clause. Identify the
least chosen role as 3, then maximize the original score with
external references for 1 and 2. If roles tie for fewest votes,
allow all tied possibilities in that maximization. Report ties
and losses. Never require a 3 to appear in a target.

Compare with four numeric pairs on 86.10–11 and two on 93.05
in place of the seven. Always exclude **all three passages**
from scoring. This leaves eight untouched control pairs, two
or three scorable pairs in the opposite clause and the 23 on
86.24. Score the same items without this extra information.
Report each panel separately and every nonempty subset of the
seven as a sensitivity check. Repeat full panels with separate
components everywhere possible. Include naming on 86.09 as a
counterexample where assigning three distinct names is wrong.

I expect the full seven to preserve 123 on 86.04 and select
132 on 86.05. I expect at least two more correct pairs on the
common test with 86.05 as source. Report whether this recovers
the other clause or only improves the controls.
