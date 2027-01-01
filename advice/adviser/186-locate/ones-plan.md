# Why did two 11s look like a single 2?

The [first run](locate186.py) gave 19/20 with 40.03a and
20/20 with the difference from the example of 1 on 35.11.
When allowed to skip by comparing both sides to both examples,
the reader answered on 10/20, all right. It also called the
right half of the first 11 on 83.09 and the left half of the
11 on 86.10 a 2. Both errors survived the component cut.

Before inspecting additional examples, try a second 1. Take
all eight isolated 1s in [162](../162-count/matrix.tsv),
six on 83 and two on 93. For each target box exclude the entire
target photograph. Draw a remaining source photograph uniformly
and then one of its 1s uniformly. Average exactly. For each side
and view take the larger similarity to either 1 and keep the
same 40.03a as the example of 2. Also try replacing 35.11 with
the drawn 1 alone. Retain the same decision rules and primary
vertical cuts. For comparison when the count is supplied,
also point to the side **less** like 35.11, using no 2 at all.

I expect adding an example to remove at least one of the two
false calls in expectation and cost at most one of the ten hits.
Report new mistakes separately and show the two errors by source
photograph. Also check the signed similarities for the 32 on
86.05, where the difference beat the lone 2. This is an exploratory
diagnostic on reused development data.
