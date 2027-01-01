# What fits inside the two new boxes?

Both page references are visible. [57.11](../../../edition/pages/p057.md)
has 52 after the parenthesized forms. [66.25](../../../edition/pages/p066.md)
has 62 before a dot and the insertion sign. Each [box](references.tsv)
adds three pixels on each edge of the two ink components and excludes
the following dot. Use half-open bounds on the rectified original,
as in [162](../162-count/marks.md).

The components of 52 overlap by 15 columns and those of 62 by 12.
A vertical cut can leave parts of one digit in the other crop.
Keep the [planned cut](plan.md) as primary. Before measuring any
similarity, add a check on **all** boxes containing exactly two
8-connected ink components, each with at least 10% of the larger
component's area (ignore smaller specks). Order by horizontal
centroid. Compare the tight crops of those components with the
vertical cuts on the same subset, keeping test inputs unchanged.
Also report how many boxes the check covers. This tests the cost
of using a straight cut, with no manual repair.
