# Study 184 · Can one equation choose examples of 2 and 4?

Start at `d8badb71` with worker through `f99f1a49`. In [183](../183-skips/README.md)
one example of 2 could make the reader skip or misread the two
factors on [47.03](../../../edition/pages/p047.md), depending on
the accompanying 4. Can the arithmetic screen pairs of examples
for use on other handwriting? Fix the selection and evaluation
before computing the joint scores. This is retrospective. The
locations and many outcomes are already known.

## Select on one line

Supply the two factor boxes and the form `a · b³ = 256`, including
the exponent and result. Restrict each digit to 2, 4, 8 or skip as
in 183. Only (4, 4) solves it. A skip cannot satisfy the equation.
This tests a constraint as a source of labels, with no claim to
have read the exponent, result or layout.

Cross all ten 4s and eight 2s in 183. Use one **identical example
of 8** for both factors. As in 178 give the two formula sources
equal weight and average uniformly over all draws of a page ending
and a formula 8 within each source. Choose the closer of those two
8s by mean squared distance to the two factors in log width, height
and thickness. Split ties within 1e-10. Keep the two-view reader.

Compare a uniform pair against maximizing the probability that

* the two calls satisfy the equation together,
* a uniformly chosen factor is read correctly,
* only the first, or only the second, is read correctly.

Give tied winners within 1e-10 equal weight. Report the ties and
range of outcomes among equation winners. To isolate which reference
matters, retain the equation winners' distribution of 4s but draw
2 uniformly, then reverse this control.

## Score on other photographs

Use [183's evaluation](../183-skips/skips183.py), averaging marks
equally in each group. Keep its individual choice of 8 per target.
Report correct, wrong and skipped on the six text 4s outside page
101, the two on 101, all eight together and the eight list 2s.
Judge at the original boxes. Check mean accuracy across 25 small
target shifts with the choices fixed. Separately repeat selection
using mean scores over the 25 common shifts of the two factor boxes,
keeping evaluation at center. Report how often a single shift of
both boxes changes the winning set.

I expect the equation to raise accuracy on the six 4s by at least
ten percentage points over uniform, with at most five points lost
on list 2s. To claim a benefit from checking both calls jointly I
expect a gain of at least two points on the six 4s over maximizing
the individual average. If the winners coincide, give both rules
the same credit. One equation and reused development marks cannot
establish a general rule. No changes to edition or benchmarks.
