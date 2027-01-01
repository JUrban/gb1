# Study 187 · When should we doubt a complete set of indices?

Start at `c953cf23` with worker through `f99f1a49`. This is a
retrospective development test. [186](../186-locate/README.md)
already found two 11s that looked like 12 and 21. Can we recover
them by looking across the formula? Can we tell when assuming
one each of 11, 12, 21 and 22 would conceal a repetition?

## Freeze the examples

Take the first four two-digit boxes of 83.09 and all four fully
numeric pairs on 86.10–11 from [162](../162-count/matrix.tsv).
These are two actual sets. Keep the clipped 22 after the arrow
on 83.09 out. Hold out the order of the boxes, including line
and position. The four candidate indices are supplied.

For each page and each of its four boxes substitute each of
the four boxes from the **other** page. This gives eight sets
where the index stays the same and 24 with one missing index
and one repeated index. Both kinds change the handwriting and
introduce exactly one box from a different photograph. Use all
eight real boxes, never a second copy of the same ink in one
set. These are simulated changes. Do not edit any page.

## Decisions

Use 186's 1 on 35.11 and 2 on 40.03a, primary vertical split.
Score a proposed index by summing cosine similarities for the
two digits, averaged across both gradient views. Sum across the
four boxes. Withhold position and donor identity from scoring.
Shuffle and check every permutation of the input order.

* Compare independent choices with the best of all 24 complete
  assignments. Count correct boxes and exact sets, with ties at
  1e-10 left open. I expect imposing completeness to recover at
  least six of eight boxes and improve on independent readings
  on the two originals combined. Report each photograph.
* Score all 144 assignments containing exactly three distinct
  indices. Take the best such score minus the best complete
  score. Flag a possible repetition only if this difference is
  positive beyond 1e-10 **in each view separately**. Show the
  cost in false alarms on both originals and matched controls.
  My target is at least 16/24 changes flagged, at most 2/8 false
  alarms on matched controls, neither original flagged.
* For each change, compare the difference on the averaged
  scores to that of the control at the same position. I expect
  the change to score higher in at least 16/24, ties worth half.
  Also compare to using a small lead over the second best
  complete assignment as a warning. Count how often allowing
  exactly one repeat gives all four indices correctly when
  there is one. Count collateral errors on the three untouched
  boxes when completeness is imposed.

Repeat with 186's cuts moved two pixels either way and with
components where available. The same eight marks recur throughout.
Keep the two page directions visible. No edition or benchmark
changes.
