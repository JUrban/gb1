# Which strokes explain a vote for a closing sign?

Worker through 87264aac. [Study 107](../107-same/README.md) found a
false closing vote at the u in `u·y` versus the u in `R(u,v)` on
page 50. I suspect the descending y. The [earlier reversal on page
53](../106-transfer/README.md) also involves an x followed by a comma
and a y. I have seen those results, page 50 and the typed edits.
This is a diagnostic on known development cases.

## Freeze before measuring

* Use all 17 letters in the 1927 set without an immediate closing sign
  and all 16 distinct positive partners in the 18 comparisons that
  ask about the right side. Use the fixed 85 centres of study 106.
  On rectified crops, identify the first sign after each of these 33
  letters. For negatives also identify the next glyph after that sign
  (for example the y after the comma). Record regions by hand with
  the typed readings available. Publish them before computing changes.
  Report ambiguous or touching strokes. Mark the visible part even if
  a glyph extends beyond the detector's field.
* Keep the 1929/30 training set and the nine test positions fixed.
  Within each region restrict the intervention to ink and its edges
  (grey below 75% of the patch median, dilated by two pixels).
  Omit these gradients before computing the old normalized histograms.
  Repeat with the same gradient mass spread equally over the nine
  directions. Neither experiment changes the scan or training data.
  Check the unperturbed features against the original implementation.
* At p. 50 measure the strict closing vote against the other u after
  suppressing the dot alone, the y alone or both at the first u. My
  prediction is that removing the y alone breaks the vote and removing
  the dot alone preserves it. Keep the other u untouched. Repeat for
  p. 53's rank reversal against the real closing sign. Check also the
  effect of perturbing the other member alone.
* Report changes in nominal scores and in the 18 rank decisions.
  Count how often the positive score falls when the actual parenthesis
  is suppressed. Compare how often it falls at the negatives when
  suppressing the first sign, the following glyph or both, including
  a breakdown for following y. Repeat the 18 comparisons with one
  member changed at a time. Count changes in decisions, including
  passes. Give the number of distinct sites and photos.

An intervention measures what this particular recognizer uses. It
cannot by itself establish what Bernays wrote or how a human would
read it. No edition, benchmark or training changes.
