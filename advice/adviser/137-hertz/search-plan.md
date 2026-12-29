# Follow-up after matching the supplied crops

Both sides together and the left sides alone already got 7/7 by nearest
match on hand-supplied locations. The solver only needed to distinguish
24 orders under the simultaneous rule. Can we find these formulas
**anywhere on page 44** without supplying target locations?

Freeze a second test. I know the page, including the crossed-out copy
of the second axiom use above the live proof and the prose below it.

* Read just the first seven source rectangles on 43, keeping the arrow.
  Use the full rectified mask of 44. Half-size both masks by averaging
  pixels. For each source, test width factors 0.9 through 1.4 and height
  factors 0.9 through 1.2 in 0.1 steps. Smooth both with Gaussian sigma
  1.5 at half scale and take normalized zero-mean correlation. Keep
  the best match at each vertical centre. No row boxes, image labels,
  or region prior on 44. No tuning after the first score.
* Compare independent maxima to the highest total score for seven
  different locations, centres at least 30 half-size pixels apart
  vertically. First permit any order, then require a legal order for
  simultaneous and sequential cuts respectively. Assume one use each,
  with the four concurrent uses printed in some vertical order.
* Score each axiom by its assigned position. Require the centre within
  20 half-size pixels vertically of the reference box centre and
  horizontal intersection over union at least 0.5. Also check order.
  I expect at least four of seven localized with proof constraints and
  a gain of at least one localization against independent search.
  This is a test of the retrieval step on one familiar pair of leaves.
