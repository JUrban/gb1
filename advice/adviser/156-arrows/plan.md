# Study 156 · Can the arrow locate its own formula?

[155](../155-local/README.md) supplied boxes and letter centers on
pages 31–35. Test an alternative on the same 13 Hertz figures.
Start at `12f8363f`. Worker through H113. No edits to reading or marks.

1. Use one camera example of an arrow, 31.05. Search the entire
   rectified page for scaled versions. Look for aligned ink to either
   side. No row boxes, names or target rectangles during detection.
   I know these pages and checked component sizes near the known final
   letters. They are for development, including any parameter changes.
2. Link detections to the *existing* edition rows after searching.
   Keep the row IDs of contributing premises, the last premise and the
   result from 155. Supply the last premise and result readings. Reread
   the upper lines from their newly located letters. Compare to study
   155, both with centered shapes and with study 154’s symmetric ending
   matcher. Count missing lines as misses. This isolates localization,
   without testing the choice of proof or which lines participate.
3. Freeze the detector before looking at the next photo or its output.
   Pages 36 and 37 share one different photograph. I know of a layout
   change and counted formula shapes in the edition, including 34
   single-arrow, plain lower-case shapes. I have not inspected the
   images or read those lines in this study. These are development
   pages, outside the reserved photographs.
4. Before running detection there, mark centers of live, horizontal
   right arrows on the entire photo by eye, including arrows in more
   complex formulas. Record exclusions or ambiguity about cancellation.
   Use one-to-one matches within 30 camera pixels horizontally and 20
   vertically. Compare precision and recall of the frozen detector with
   fixed-size and horizontally reflected templates. Count searches
   against every mark, including nearby ones. Inspect errors. Where
   possible, also check whether the detected group left of a single
   arrow has the right number of letters. Any changes after transfer
   are exploratory.

## Freeze before opening the transfer photograph

On development pages I adjusted the threshold and check for a thin
shaft and broad tip after seeing letters retrieve as arrows. The search
requires a correlation of 0.67, raised to 0.75 for the two narrowest
widths. The same thresholds by width apply to all three modes. A
profile check follows the template direction. Count **all** retained
peaks, including those without nearby ink. For the main comparison
use maximum-cardinality one-to-one matching, breaking ties by total
squared distance. Include live right arrows irrespective of length
or whether they occur in formulas or prose. Also report narrower
tolerances of 15 horizontally and 10 vertically. For plain sequents
check left counts without using the reference count to merge shapes.
For 31–35 the detector output now gives 25/30 with detachment and
distinct endings. This score is for development.

## Manual transfer key before running the detector on 36–37

[Centers](centers.tsv) are page, visual group, x, y and letters,
with x,y at half resolution rounded to pixels. Multiply both by two.
Final letter comes after the arrow. I read the two full images by
eye and cross-checked the edition rows. This gives 44 + 9 live arrows.
Exclude the crossed-out formula near (684,1178) in the half-size
view of 36. Include the last result at the bottom of 36, the mixed
line at 37.12 (formula present in the alignment note), and A → B on
37.23. All 53 are simple enough to check left length. The letters
serve to check locations and counts only. This is a single adviser's
image annotation, not a new edition or benchmark.

## Follow-up after locating 52 arrows out of 53

Detachment helped on the development photos but hurt the counts on
36. Test removing only horizontal strokes (apply the same rule removal,
disable clipping tall components). Inspect the extra components and
the missed detection. As a separate diagnostic, read every group with
examples from **31–35 only**, including the mixed line on 37.12.
Use the single lower-case sequents in 154's source inventory. Link
by the same rule as the replay. For each variant, keep earlier groups
with matching left count and a final component. Read each new letter
by its nearest ink example in the pooled alphabet. Compare with the
mean similarity by name and the most frequent earlier string at the
given length. Report the 52 lower-case questions, including misses,
and what would be emitted elsewhere. Identify recoveries of whole
strings absent from the source inventory. This extension is exploratory.

## After transfer

Five length errors with tall-component clipping sit by the column
divider. The remaining three extra initials after horizontal cleanup
look like the previous formula's last letter. Test two simple guards
on both sets of pages. Before associating letters, discard vertical
components over 220 pixels high (twice the clipping threshold) and
taller than wide. Separately, stop a leftward search before a component
already assigned as a final letter. Keep all peaks and thresholds.
