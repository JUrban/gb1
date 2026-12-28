# Additional test after sign alignment

The three discrepancies are much narrower than I expected. In two the
argument adds a pair of round parentheses around the last letter. In
the third it changes a single letter. One of those two pairs concerns
the displaced endpoint. The pen strokes to search for are therefore
**on both sides of a shared letter**. This is exploratory. I have not
trained the following classifier, measured class frequencies, checked
its image scores or inspected the 1927 examples.

* Use archived variable positions only on the development pages of
  1929/30 from study 99. Use hand locations on 122–123, unique
  agreed marks otherwise. Restrict to single Latin letters inside a
  formula. A positive has immediate round parentheses around just
  that letter in the typed skeleton. Keep letters with only one of
  those neighbours in the negative class and score them separately.
  These labels can inherit editorial expansions.
* At each letter take a 160 by 120 pixel window of the original
  rectified page. Make a histogram of unsigned gradient directions
  in 10 by 10 pixel cells. Use unit length per cell and a unit
  length feature per example. Exclude the central 40 px of width
  for the primary score. Compare a classifier using only that centre.
  Fit no weights. Choose the class with higher mean cosine similarity
  to examples on other photographs. Count ties as half. Report balanced
  accuracy, letter counts, page and photograph support. As a diagnostic
  repeat with the same letter required, reporting missing support.
* With all 1929/30 examples available, score at each handwriting
  reader's rightmost point at the two affected 1927 formulas. Repeat
  on a grid of −10, 0 and +10 offsets in x and y. Report stability
  as a property of the detector only. These points are conditional on
  the readers' interpretation and use a common y for the full span.
  A biased classifier, a lack of positive examples or fragile votes
  are reasons to redesign the question. Nothing here licenses an edit.
