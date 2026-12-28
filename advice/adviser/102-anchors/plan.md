# Do the two handwriting readers point to the same span?

Worker through 87264aac. Starting at ee8a8a4c. The point test of
[study 99](../99-same-ink/README.md) led to a narrower check in
[same_place](../../../scripts/loop_marks.py#L363). For ranges, the two
boxes expanded by 40 pixels need only touch, or their centres must
lead to the same ink component. Neither condition requires agreement
on the first and last signs.

H90 asked for the x of those two signs and a common y, or the two
flanking items for an empty place. Each reader supplied 30 ranges
and 12 points in 42 replies. I know the worker's totals including
two location conflicts and the results of studies 99–101. I have
not measured endpoint errors, run these span tests or checked the
1927 images at these locations.

## Predictions before measuring

* Take adjacent pairs of located letters in each row on 1929/30
  development pages 122 and 123. Use the x extremes and mean y of
  the two centres. Compare each locator with hand centres for the
  same pair, the pair shifted by one letter, and the next disjoint
  pair. Also compare with just the first letter. Use consecutive
  numbered blanks with strictly increasing x only. These are
  constructed spans, not independent new annotations. Count separately
  by locator. I expect the current rule to accept most one-step shifts
  and the endpoint tests below to reject at least 80% of them.
* Compare current matching, a strict check requiring **both** ends
  within 25 px horizontally and 35 vertically, and a rescue where an
  end within twice those bounds also counts if both end points lead
  to the same connected ink within the worker's default 30 px reach.
  For two single points keep the worker rule. Use the same y at both
  ends. Missing coordinates remain unknown. For interval-validity
  tests evaluate each rule directly.
* Rebuild wide pages from the original 1927 photographs, reuse the
  worker's ink definition and check all 28 H90 location decisions.
  Test on the eight hidden formulas and six hidden empty places
  separately. I expect at least one genuine control to fail the
  strict check because the end of a formula is hard to specify.
  Count how often the current rule and each tighter rule would pass
  a simulated truncation to one end on formula controls with two
  range replies. Keep control and artificial results separate.
* Only after measuring those locations, group the real questions by
  the H91 outcomes, in particular the eight open cases answered
  `nothing` by the argument reader. Check how often the ranges overlap
  but the endpoints disagree. These are candidates for a new localization
  check. A difference in extent could also reflect a real reading
  disagreement. No automatic decisions or changes to the edition.
  Publish sums only, without pictures, row addresses or answers.
