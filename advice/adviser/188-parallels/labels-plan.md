# Who supplies the three names?

In the [first test](parallel188.py), either named trio gave
8/8 on the original boxes without requiring a complete target
set. This assumes *all three* parallel readings are right.
Try reducing that supervision. The results on correctly named
examples and [186's choices of side](../186-locate/README.md)
are already known. This is exploratory.

Keep the primary cut. Give the example reader one 1 (35.11),
one 2 (40.03a) and the **unordered** inventory 11, 12, 21.
Use 187's sum of digit similarities to rank all six ways of
naming the three shuffled examples on each page. Use only the
examples when ranking. Do not supply target images, counts or
order. Abstain on a tie within 1e-10. Then read the targets
independently using the winning names as in 188.

* Compare with naming all three correctly, randomly assigning
  the three names (exact average), and giving the location
  of **just 11** before ranking the two remaining assignments.
  Also try giving just 12 or just 21. The simulated answer
  always agrees with the working reading.
* Show the number of correct target pairs on the other page's
  four originals, that page's remaining eligible pairs, and
  the two 12s on 93. The source group is always from a
  different photograph. Show every naming on the primary cut.
* For sensitivity repeat the rankings with all eight page 40
  denominator 2s equally weighted. Keep the target matcher
  unchanged. Report both the number of exact trios and expected
  hits on the eight opposite-page originals. Show the primary
  40.03a on the alternative cuts too.

With 40.03a I expect the location of 11 to suffice for both
trios, since 186 found 12 and 21 relatively easy to distinguish.
I expect at least one trio to be wrong for some denominator
without that hint. This only tests the cost of naming when
the example inventory really is known.
