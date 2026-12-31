# Study 167 · Can the ink outside a crop tell us what belongs inside?

From `37739ded`, worker through H113. In [166](../166-reader/README.md)
a detached fragment at the right edge helped both readers mistake an 8
for 10. I know the outcomes on these development pages. This is a test
of segmentation with the original handwritten boxes and fixed readers.

## Four views

Use 8-connected black strokes (foreground in the binary mask). Apply
these rules to **queries only**, then trim blank margins as before.

* **Box** keeps every pixel in the rectangle.
* **Small** uses only the rectangle and drops components smaller than
  one tenth of the largest in it.
* **Outside** examines the surrounding handwriting, padding on all sides
  by the longer side of the rectangle. Keep the ink inside the box from
  each component with a strict majority of its pixels in the box.
* **Complete** uses the same test and also restores the selected strokes
  beyond the box. This is the primary rule.

If nothing qualifies, fall back to the box and count it. Never ask for
the number of digits. Keep all examples and keys unchanged.

## Outcomes before looking

1. Use 160's loop ranking on 35.19–22, with all 25 placements applied
   to both the original definitions and the query rectangles. For
   each resizing measure the 100 one-premise changes with 165's weights,
   the two intact controls and the actual written exception. Compare
   paired gains and losses with the box. Locate the remaining failures.
2. Check whether the same two example sets and gradient reader as in
   166 still agree on a wrong answer in isolation. Use the original
   centered examples. Inspect the 1, 8, 4, 3 and genuine 10 and 11.
   Do not use these answers to change the proof ranking.
3. Transfer unchanged to [158's fractions](../158-index/README.md).
   With the 72 centered sets of examples on 39, read the 22 agreed
   positions on the next photograph (40) by local ink alone. Vary the
   target boxes over the same grid, reporting both center and overall
   mean exact fractions. Exclude both uncertain positions.

I expect completing strokes to help under shifts, with less benefit at
center. To recommend using it, require an intact repair with no new
intact or actual losses, improvement over the box on the simulated
changes under both resizings and no loss on either transfer mean.
Compare with Small to see whether looking outside is necessary.
No new edition readings or benchmark changes.
