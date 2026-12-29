# Study 132 · Predict a missing sign by reading the proof in both directions

Follow-up to [131](../131-selection/README.md). I have seen the photographs,
the transcriptions and H26c. This is a feasibility check on familiar material.
The old alignment at 51.04 says P with a bar twice. The later reading has
a line over each whole conclusion, with no bar on the P. It also needs the
two premises on 51.03 that occur only in a note there. I expect the latter
reading to be forced by both arguments.

Before running the detector or solver, mark approximate centres and formula
contents for all live formulas **inside the 21 diagrams counted by conclusion
in H26c**, plus the transcribed example at 50.20. Mark the immediate parents
separately. Include the inference at 49.11 as both conclusion and premise.
Exclude prose, crossed-out work, the unruled derivations and the vowel tables.

* Infer a bar above each centre from the photograph. At half page resolution
  test 91 columns about the centre, offsets 9 through 35 pixels above it,
  slopes from −0.08 to 0.08 in 0.02 steps, ±2 pixels vertically. Require
  ink in at least 85% of columns and a centre above. Link the nearest one
  or two levels in that column (within 65 horizontally, 25–78 vertically
  per step), stopping after a derived premise. Compare taking the same
  neighbours without testing the ink. Expect ≥18/22 exact parent sets with
  fewer false links to non-conclusions.
* Hide the polarity of the final letter in each binary statement. For a
  unary assertion hide existence versus emptiness. Compare the two options
  by finite sets of inhabited membership types. Require consistent premises
  entailing the conclusion. Abstain on both or neither. Score past evidence
  alone, then add use as a premise below. Repeat with hand-linked parents
  to separate reading from grouping. I expect ≥17 correct conclusions from
  recovered links, and at least ten additional correct sign choices when
  looking down the page. Count new errors too.
* No existential import by default. Expect 50.20 and 50.24 to need it.
  Separately add existence of the subject in 50.20 and of P in 50.24
  from the Aristotelian discussion. Check sensitivity to deleting 51.03.

This tests conditional inference given manually located expressions and two
choices per sign. No claims about autonomous recognition, and no changes to
the edition, reference or benchmarks.
