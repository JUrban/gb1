# Study 180 · Where does the useful part of the 2 lie?

Start at `da7ead0d`, worker through `f99f1a49`. [179](../179-faint/README.md)
found a large persistent difference between the two examples of 2
on 40.03. The first bends back near the top. Does the reader rely
on that region when recognizing 2s in lists? Fix the comparisons
before scoring the changed examples.

## Keep the frame fixed

Use [178's reference comparison](../178-list/sources178.py) with
the same eight denominator 2s, default masks, list targets, true 4s,
reference 4 and draws of 8. Only change a reference 2. Starting
with its tight, cleaned mask, blank the top or bottom quarter of
rows (round to nearest, halves up). Keep the array dimensions and
positions unchanged, including during resizing. Never trim again.

For a second contrast remove the same **number of ink pixels** from
either end. Take a quarter of that mask's ink, rounded as above.
Proceed by rows from the chosen end and split the final row both
ways, left first and right first. Average those two scores equally.
Keep all eight trial weights and the two formula sources as in 178.
Report correct, wrong, skipped and false 4 rates. Repeat across 25
query placements. Keep references at center.

## Predictions

I expect hiding the top quarter of 40.03a to cost at least 20 points
of correct list 2s compared with intact and at least 10 points more
than hiding its bottom quarter. For a repeat I expect the same two
inequalities on position 5, the other strong example. Test at the
recorded boxes. Also report the top versus bottom contrast for the
other six examples, the result with ink counts matched, and any cost
on true 4s. The second 2 on 40.03 has little room to lose accuracy.

## Check without erasing anything

A straight cut makes a new edge. Use the original [gradient
reader](../166-reader/read166.py) and split each **intact** similarity
into contributions from the upper and lower halves of its padded
four-row cell grid. Preserve overlap and normalization. For each
list mark compare the first and second 40.03 examples, then position
5 against the second example. Report both views separately. I
expect the upper half to account for more of each mean advantage
than the lower half. These contributions need not match an erasure
effect. They can locate evidence without making a cut.

This is a retrospective mechanism test on development photographs.
It cannot establish the correct reading of a new mark. No edition
or benchmark changes.
