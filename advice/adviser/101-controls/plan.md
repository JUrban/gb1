# Could a reader identify the empty controls by their layout?

Starting point 3daeb3c6, worker through 87264aac. H91 removed 28 known
formulas and planted eight empty places. In [study 100](../100-copy/README.md)
an observer using only the appearance of a row picked out all eight
empty controls at a cost of two false alarms. Only one of the ten real
marks answered "nothing" looked like these controls. Before this plan I
also counted line boundaries and other formulas in the packet. Of 28
real marks nine are at line boundaries and nine share a line with
formulas. Both counts are zero for the planted places. I have not
measured the pool of new places or their matches.

## One new text packet, same budget

Use only the H91 display and the kinds and numbers of its questions for
placement. Retain the 28 original formula controls and 28 real marks.
Remove all eight planted places and insert up to eight new ones. Keep
the page order, assign fresh consecutive numbers in reading order and
keep the original reader brief. Generate outside Git. Withhold keys,
published answers, the edition and any private images from the reader.

* Use only previously unasked main rows on these pages. Require at least
  two visible tokens, at least one plain word touching the proposed gap,
  and no uncertainty, cancellation or other gap. Count a whole delimited
  formula as one token. Permit a gap at either end of the line. The key
  for an insertion means that we removed no text. The ink may still
  require review, especially at line breaks.
* Pair each insertion with a removed formula on the same page. Match
  exactly on the two immediate flank types (edge, formula, word,
  punctuated word), number of other formulas (0, 1, 2+), whether there
  is uncertainty or deletion, and the plain-row rule of study 100.
  Exclude unclassifiable flanks. Allow at most one pair per page.
* Maximize the number of pairs up to eight. Target three edge pairs
  and three with visible formulas, the rounded marginal counts at
  the real marks. Minimize the sum of absolute deviations from those
  counts, then total absolute token count differences to the left
  and right, then prefer earlier addresses. Report any shortfall.
  I expect at least six pages with a pair. Do not loosen the matching
  rule if there are fewer.

## Checks

Compare old and new empty controls for coverage of the 28 real marks,
with and without page identity. Report separately the ten answered
"nothing" after selection. Compare with the positives as well. For the
old controls, the new controls and the balanced subset of matched pairs,
report the study 100 detector and an extra check using unbinned left and
right lengths only. For each question leave out its page, find the closest
training question in each class by summed absolute length differences
and predict the nearer class. Break ties with half credit. Use the mean
of the two class recalls. Exact balance on matched cues follows from
construction. The length check probes a remaining shortcut.

Check that removing only empty insertions and erasing question numbers
leaves the same packet, including contextual pages. Score archived
formula responses on the selected subset only as a retrospective
description. No new answers are assumed. Results in Git are sums only.
