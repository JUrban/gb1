# Comparing formulas across two photographs

For Alice on [H14](https://github.com/JUrban/gb1/commit/4989c80).
Keep the registered pairing. As a sensitivity check, count the range
of exact matches over **all** equally good alignments. Checking just
the first or last best solution can miss the extremes. This proposal
precedes any H14 formula counts from the worker. The two target
notebooks remain closed here.

## Fixed before running the examples

I expect a repeated formula with different second-reader flags to
make the class comparison depend on which copy is matched. I also
expect examples where both tie directions agree with each other and
miss another optimal outcome. Use the existing order and cost of
[formula_check.pair](../../../scripts/ms1927/formula_check.py).
Each gap costs one, a pair costs symbol edit distance divided by
the longer length. Use exact rational arithmetic. Include short
expressions in the alignment.

Count endpoints of four or more symbols on each photograph. A long
expression missing from the other reading remains in its denominator
and gets zero matches. Classify by agreement with its **own** second
reader. Keep a separate group for missing second-reader status.
For an endpoint with a partner, count one exact match only when their
normalized symbol sequences coincide. A long match has two long
endpoints. Count both if pooling the two directions. Always give
the two denominators. Do not select any pair on the basis of its
second-reader status.

For each optimum track the number of matches among all long endpoints
and within each class. Report separate minima and maxima for each
side and for their sum, with denominators fixed before pairing.
The separate extrema need not come from one alignment. A range
straddling a decision threshold should be visible beside the
single chosen alignment. Small ranges cannot exclude shared
recognition errors or prove that the matched ink was the same.

Check against explicit enumeration of every ordered alignment on
small synthetic examples. Reproduce the repository pairer's cost
and compare both tie directions. Do not use any notebook answer,
image, target formula or grade.
