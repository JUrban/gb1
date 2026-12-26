# Which spellings predict the same ink?

26 December, before measuring gallery performance or opening H39.
This first production model is deliberately small. It predicts
changes in a distribution of stroke features when a writer extends
a stem. It does not claim that every orthographic ending is a
Gabelsberger suffix.

## A control with other stems

Use only the expert-labelled gallery of the 1929/30 development
pages (2,269 images, 103 pages, SHA-256 of index
`3b173c61e38926f987164f62cadda2b11866b16169efbab09e6eb5236484d955`).
Verify filenames and exclude the six reserved pages before accessing
any image. Use every pair of gallery forms consisting of a base of
at least three letters, and that base plus s, n, e or r. Keep the
[earlier comparison of pairs](../41-endings/README.md) separate.
That task assigned two labelled alternatives to two pieces of ink.
This one predicts a **single** unknown example, with equal weight
for the two spellings and then for each spelling pair.

* Withhold both words of the target pair from training, also
  withholding the entire query page. Fit a shared prediction of the
  right and left edge from average handwriting on the remaining
  pairs. For each ending use the mean change in a grid of local ink
  densities from base to extended, and classify by distance to
  the two predicted profiles with equal priors. Compare a model
  using the rightmost 40% of the outline with a leftmost 40%
  control. Center the class means equally across stems. Keep all
  examples, with ties worth half. Require two other training pairs.
* Also test a transfer using **only examples of the base** from
  other pages. It predicts the extended form by adding the learned
  change to the actual base profile. Compare with seeing real
  examples of both forms on other pages, on their common subset.
  A candidate's availability is never a vote.
* Hypothesis for a usable stroke signal on new stems: right edge
  mean balanced accuracy above .55, and at least .03 higher than
  left. Report s, n, e and r separately, numbers of pairs with
  both query classes tested, ties and dropped examples. Never pool
  enough repeated tokens to allow one common expression to decide.
  The selection of endings follows earlier investigations on this
  gallery. Treat this as development evidence only.

## H39 in a line

Where both spellings have examples, scan the normalized photographic
row for each outline on a common interval about the marked position,
using local ink similarity. Compare the same number of examples per
candidate, up to three in gallery order. Repeat on the next distinct
row in physical order with wraparound and the original relative
position. Also record the difference after subtracting the shifted
preference. Report missing if the line cannot be identified or either
example is unavailable. This check is independent of the language
model and uses no recogniser scores.

Separately use the local no-1927 A1c checkpoint on the original
96-pixel detector strip, batch size one. Score both possible lines
by CTC, retaining identical known neighbours and suppressing other
disputed words. Repeat on the shifted strip. Publish coverage,
unusable positions, ties, signed preferences against both sources
and agreement with the other arms. Keep every variant separate and
freeze without reference selection. A better visual fit cannot
rule out an implied ending.
