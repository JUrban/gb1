# Is an optional visible ending a better predictive model?

26 December. Follow-up to [the single-outline result](edges.md),
before fitting a mixture. The most useful test of an optional
ending is whether it improves a prediction about new handwriting.
A visually unmarked component could be a genuine omitted ending,
a different way of writing it, noise, or a poor cutting. Do not
interpret a fitted mixing proportion as a rate of omission.

## Single-example experiment

Use the identical gallery, spellings, query-page exclusions and
pair balance as the first shared model. Predict a base or its
extension from a **single** new example without seeing any examples
of either form. The training observations are the other pairs.
Group weights give each pair equal influence and each side equal
weight within a pair.

Compare two models separately for s, n, e and r. Both start with
the same normal distribution of base shapes. Its center and diagonal
variance come only from the training bases. Every extension in
model one shifts that center by a fixed vector. In model two
some extensions instead use the base distribution unchanged.
Learn the shift and the second model's mixture weight separately
for each ending from other stems. Use the same variance for all
components. Give both spellings prior probability one half.

Use four measurements near the end of the outline: share of total
ink in the outer quarter, vertical span there relative to full
height, mean ink thickness there relative to whole-word mean, and
the mean number of vertical runs per column. Crop at intensity 80
as before. Compare with the corresponding left edge as a control.
Floor each variance at 0.0001. Initialize the shifted proportion at
0.75, take 50 expectation and maximization iterations, and keep it
between 0.05 and 0.95. Do not adjust thresholds after looking.

Primary outcome is balanced negative log probability of the true
spelling in natural units, averaged over spellings then pairs then
the four endings. Report the two models against the equal prior,
accuracy with half credit for ties and number of pairs where loss
falls. A useful optional model must reduce mean loss on the right
against both simpler predictions and beat the left control. Also
report calibration on controls differing only in direction. An
improvement in this corpus would justify testing the mechanism on
another corpus, without modifying any locked H39 arm.
