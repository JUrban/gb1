# Could two strips be pieces of one sentence?

After [study 70](../70-context/README.md) and the updates through
[006e4070](https://github.com/JUrban/gb1/commit/006e4070). The
[1934 replay](../63-links/host.md) preserved matches when requiring a
direct link. Even a direct link leaves an ordering problem when a
segmented row contains words on both sides of another row's writing.
Test the smaller question on real 1929/30 pairs with a working key.
No change to the reader, edition, training labels or benchmarks.

## Freeze before counting

* Every adjacent pair of segmented rows on the five development folds
  with at least one alphabetic word assigned to each in the working
  hand alignment. Use positions of non-editorial word tokens in the TeX
  block as the order key, retaining cancellations. Separate pairs with
  approximate assignments. Keep the three known pages 26, 42, 51 out of
  the main result. I have examined these three examples including their
  horizontal profiles, and know of other layout issues from earlier work.
  Report folds 3 and 4 separately, outside the earlier underline test.
  No reserved page. This is a development diagnostic.
* Compare top to bottom with interleaving the words from left to right.
  Supply only counts per strip, no letters, token positions, marked
  underlines or word rectangles. Require a vertical overlap of at least
  half the shorter strip and little contention for the same x columns.
  Count ink pixels assigned to the row at each x. Subtract 0.2 page
  scales, clip into [0, 0.4 scales] to suppress broad rules and cap thick
  strokes. Allow at most 10% of the shorter occupied column count in
  common. Abstain to ordinary order if either profile is empty.
* Use the largest gaps of at least half a scale between occupied columns,
  up to word count minus one, assigning one word per piece. Allocate
  spare words greedily by greatest mass divided by current count plus
  a half. Place each at the median of its equal share of the piece's
  mass. Preserve within-strip order and break ties by earlier position.
  Compare against equal shares without gaps, and removing the contention
  check. Also show the half-overlap check alone as a review queue.
* Primary outcome is the number of **wrong cross-row word pairs**,
  compared with keeping the original order. Count exact fixes and damage
  to ordinary boundaries, including failures that move words but miss
  their precise slots. Predict fewer wrong pairs beyond the three pages
  and at least one exact fix there. Show how much a perfect gate could
  save with these same predicted placements. Use overlapping adjacent
  pairs as local comparisons, with page breakdowns for moves.
* Separately, where both rows are scored in the archived three folds,
  use each reader's **own** output counts and order only their alphabetic
  words. Score unit word edits against the token-sorted pair. Predict
  the effect on the final reading outside the three pages is small
  (at most five edits saved). Distinguish layout changes from corrections
  to word identity. These local scores are not a page error rate.
