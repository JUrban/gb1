# Does either spelling tell us where to look?

At 36918218 after H84 (d31bbbfa). Study 89's mirrored reveal narrowly
beat the real one in balanced choices, while the raw count favored the
real one. Use its frozen predictions again for diagnosis. Separately,
test the same style of forecast on new spelling pairs. I checked counts
in the index before writing this plan. I know some results on related
endings from study 41. These are development examples.

## New challenges

* Use the study 89 hand-label exclusions and camera component selection.
  Keep alphabetic pairs w versus w + one of n, s, e, r, with at least
  three letters in w and each spelling on two or more pages. Exclude
  all control words and all four options of study 89. I count 50 pairs
  before component checks. Keep repeated questions about one outline
  but count distinct queries too. Exclude page 68 and the six reserved
  pages. Drop missing, shared and frame-clipped components.
* Use both words as queries. Exclude all references from the query's
  photograph, including facing pages. Balance the two banks within each
  question. Use the first example in page/row/index order per other
  photograph, then take the first k, where k is the smaller number
  available, capped at three. Without a reference on both sides record
  a skip. Register each to the visible top three quarters as in 89 and
  freeze the highest visible cosine per spelling. Store forecasts and
  locations before scoring any new lower regions.
* The reader can ask one question about the lower band. Tile the left
  half into twelve 12 by 8 rectangles, x = 0,12,24,36 and y = 4,12,20.
  Pair each with its horizontal reflection. Skip the first four rows
  to avoid testing simple continuation at the cut. Use mean blurred
  ink on the left minus the right. Pick the pair with the largest
  absolute difference between the forecasts, ties in y then x order.
  If more ink is observed on the left favor the spelling predicting
  a greater left-minus-right value and vice versa. Abstain if the
  forecast difference or observed contrast has magnitude below .02.
  Score abstentions as half. Record coverage and the subset on which
  both forecasts make opposite predictions of magnitude at least .02.
* Primary measure is correctness of that one question, averaging over
  queries per spelling within each pair, then sides, then pairs. Prefer
  it for future review if it reaches .55 and beats the same question
  at a fixed location (x = 12, y = 4, near the outer ends) by .02.
  Also compare replacing the visible choice with this decision only
  when the top cosine gap is at most .05 and the rule decides.
* Report visible, blank, real and mirror accuracies and the mean
  signed change in correct-minus-rival cosine margin (real minus
  mirror). The last quantity cancels any effect of adding height or
  ink mass shared by these two observations. Apply the same checks
  to the old controls with their original averaging. Keep a case
  where both spellings give the wrong side. This is a test of two
  supplied possibilities with known locations, far from an open read.
