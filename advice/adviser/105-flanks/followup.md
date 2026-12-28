# Check the cutoff after the planned comparison

The separate averaged detector recognized both signs at only **6/49**
pair centres. Yet on a row containing a pair and a single around the
same letter it gave the missing sign a larger score at the pair 33/40
times. Training on the opposite band gave 18/40. There are only three
photographs with matched comparisons. With no labelled pairs in training
the direct band still gave 33/40, even when excluding whole photographs
containing any labelled pair from the training pool. The photo exclusion
and the four-way tables of predictions are additional diagnostics.

Before measuring the next result I propose one exploratory change.
Study 104's zero cutoff compares mean similarities to two classes.
A class with more varied examples can have a shorter mean vector.
Its similarity to *every* query tends to be smaller. Instead classify by
distance to the two unnormalized training means. For each score subtract
half the difference in squared norms (positive minus negative). This puts
the threshold halfway between the training classes' average scores. It
uses no query labels and changes no ranking within one photo on a given
side.

Report the offsets by fold in aggregate for the separate averaged model.
I expect a negative offset on both sides and recovery of more pairs, at
the cost of some false positives. Compare to making the same change to
the joint averaged detector and to a separate one trained without labelled
pairs. Repeat the existing grids. No search for a threshold. A good result
on reused pages would still need testing in another manuscript.
