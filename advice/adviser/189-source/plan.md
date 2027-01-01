# Study 189 · When a parallel passage is misleading

Start at `90f6cd11` with worker through `f99f1a49`.
[188](../188-parallels/README.md) assumed the parallel supplied
one each of 11, 12 and 21. Both trios could then be named from
the ink, and they gave 14/15 correct on the opposite pages.
How costly is a false assumption and can the scholar detect it
before using a passage? These development boxes and many of the
individual readings are familiar. Freeze this before testing swaps.

## Simulate a single change to the examples

Keep the three sources on 83.09 after the arrow and the three on
86.09. Replace each source box in turn with each *other* eligible
[box](../162-count/matrix.tsv) on its own page outside that trio.
Use the five and ten boxes from 188's target list. No 3s or clipped
boxes. Thus each donor appears once in each slot. This gives 12
same-label controls, 24 duplicates and nine insertions of 22.
Read only the ten targets on 86 when the source is 83, and the
five on 83 when the source is 86. Keep page 93 out of scoring.
Score the two unmodified trios separately. No image editing.

Shuffle the three examples. As in [188](../188-parallels/labels188.py),
assign 11, 12, 21 once each by similarity to 35.11 and 40.03a,
then read each target independently by position. Use the primary
cut throughout except for the source checks below. Keep ties
within 1e-10 open. If no unique naming wins, use 187's independent
reader with the two original digits. It scored 6/15 on intact pages.

## Three source checks

Before looking at any target scores, flag a trio under each rule
separately. No test-page label enters a flag.

1. **Cuts and views.** Require the primary assignment to win in
   each of 188's four splits and both gradient views separately.
   Flag any tie or disagreement among the eight assignments.
2. **Denominators.** Keep the primary split, average both views
   and repeat the assignment with each of the eight denominator
   2s on 40. Flag a tie or disagreement.
3. **Repeated 1s.** For each side the proposed names predict
   two examples of 1 and one of 2. Is the pair assigned 1 the
   closest of the three pairs of halves on that side? Compare
   mean cosine over both views on the primary split. Flag a tie
   or failure on either side.

I expect the first check to flag at least 22/33 changes of label,
at most 3/12 controls and neither original. I expect duplicates
to produce more flags proportionally than insertions of 22.

## Outcomes

Report counts of correct whole target pairs by direction and
group. Each source swap gets one trial on every opposite target.
Compare each change with the mean over same-label controls for
that slot and page. I expect a drop of at least 15 percentage
points on average over the 33 changes, weighting each change
equally. Also report the drop by donor type.

For each warning try falling back to 187's independent reader
on that entire trial. Count fixes and harms against always reusing
the parallel. I expect cuts and views to improve the total on
changed trios without losing more than five correct pairs on
controls. Report any confidently wrong example. The same marks
recur many times. No edition or benchmark changes.
