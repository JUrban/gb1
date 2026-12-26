# Can word height on the page tell a line wrap from an insertion?

Exploratory follow-up after [the frozen comparison](results.json).
The fixed rule helped by 28 comparisons. Leaving out p.24 it cost two.
I saw the affected rows and the order keys. I will keep both the
original result and the first run of this follow-up. These are familiar
development folds, even though each fit leaves one fold out.

Test whether a pairwise logistic regression can learn when to move one
word past another. Compare (a) x positions and counts with (b) the same
features plus vertical displacement, once for each of the five omitted
folds. Exclude all three discovery pages throughout. Train on every
cross-row comparison on the other folds passing the half-overlap
screen, with at least one occupied column on each strip. No threshold
for contention. No letters or supplied word locations.

Use the same gap-based x estimates. Measure local y by the ink centroid
within a scale of each x, over the occupied columns. At 119.17 the lower
*Wir* needs to go before *haben*, but sorting on x alone puts it before
the preceding ten words as well. Test the value of local y in addition
to strip-center height. Use standardized features fitted only on training
folds and L2 logistic regression with C = 0.1, no balancing, no tuning.
Find the interleaving with the least expected number of pair errors,
preserving order inside each strip. Default to physical order for pairs
outside the screen. Report the same losses, page sensitivity and replay
on each reader's own counts. I expect an improvement over fixed geometry
on order comparisons, with no strong prediction on transcription.
