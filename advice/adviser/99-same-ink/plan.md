# Do two matching readings refer to the same sign?

Worker revision 906d30d4, following [study 86](../86-place/README.md).
I have read the scoring, decision and publication code, the H84 notes,
the H76 totals, the letter locator instructions and a few example rows.
I have not run the new comparison. The concern is that a pair of points
up to 80 pixels apart in both axes counts as one place, even before any
ink is checked. The publishing path also appears to omit the place flag.

## End to end

Recreate H84 from the ten questions and eight controls under
`annotations/gaps2930/unread_marks_h84`. Run the worker's score and
publication commands against temporary copies using the published H84
thresholds. Check decisions, printed text and reasons against the archive.
Compare with calling the decision function with the location result
explicitly. For a counterfactual on 67.01 change only the second reader's
answer field to match the first. Keep the two different coordinates. Do
both paths withhold an apparent agreement on the wrong physical basis?

## Physical controls

Use the formula locators for a different task. Give stage 8g just the
points they would cut out. Measure how often it accepts the intended
site and how often it accepts another position on the same line. The
positions come from formula skeletons, independent of stage 8g. These
are stress tests, not an estimate of reader error.

* H76 on 122 and 123. Compare each of the two locators to the 39 hand
  centres. Compare that same point to the *next* hand centre on this
  row by blank number, and separately to the next hand centre with the
  same typed symbol, if available. Keep the two pages separate. Count
  unplaced points. The locators share the key and are paired.
* Other published H78–82 rows. As a challenge for repeated letters,
  take only blanks where both locators chose the same numbered mark,
  and that mark is used only once by each on this row. Compare to the
  next such blank and to the next such blank bearing the same typed
  symbol. Use Opus for the first and Sonnet for the second. The mark
  numbers distinguish ink pieces in the locator task. These are
  weaker labels than the hand centres.
* Convert locator points to the nearest integer with Python round.
  Use the 8g rule with and without ink, its zero padding version with
  ink, and the existing locator tolerance (25 horizontal, 35 vertical)
  for two points. No threshold search. Report H84 separately including
  ranges and absence answers. Expect the 80-pixel rule to accept some
  wrong neighbours. I would try the narrower tolerance for single
  letters only if it keeps at least 95% of the hand-centred positives
  and at least halves wrong next-position acceptances on both pages.

All images and staged reader folders stay outside Git. No changes to
the edition, published reader answers, scripts or benchmarks.
