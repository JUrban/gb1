# Study 185 · Does matching another 2 work?

Start at `8850c36d` with worker through `f99f1a49`. In
[184](../184-equation/README.md), the 2 in 256 selected a very
good denominator 2 for recognizing list numbers. A page number
often gave a poor choice in [182](../182-ending/README.md).
Here is the test before inspecting the new cuts or computing
their similarity. Earlier studies used the photographs and many
of the locations. The list outcomes of all denominators are known.

## Source marks

Search [the allowed 1929/30 rows](../150-renamings/find150.py)
in layers T and M for runs of at least two digits containing 2.
Leave out 256. I found two page references in the text, 52 on
57.11 and 62 on 66.25, and two-digit indices on 83, 86 and 93.
Use the 21 complete index boxes containing 2 in [162](../162-count/matrix.tsv).
That study already excluded the cut-off final 22 on 83.09.
Count both places of each complete 22. With both references
this gives 26 possible examples of 2 on five photographs.
These are working labels. Inspect the two references for usable
locations and commit their full number boxes before computing
choices. Document missing or unreadable numbers. Keep the index
boxes regardless of how well they separate.

Split each box automatically. Choose the column with the least
ink from 35% to 65% of the width inclusive, breaking ties by
proximity to halfway and then smaller x. Put this column in the
right half. Use [174's crops](../174-transfer/transfer174.py)
at center. Repeat with the cut two pixels left or right for the
source alone. Keep all target boxes fixed.

## Compare

Use [184's matcher](../184-equation/product184.py) over all eight
denominator 2s. Compare the nearest to the source 2, the source
itself, the fixed 40.03a and a uniform denominator. For numbers
other than 22, also match the **other digit** in the same box
to the eight denominators. This controls for local writing style,
ink and scale. The other digit never enters the reader directly.
Keep 40.p2 as the 4 and [178's draws of 8](../178-list/list178.py).
Split tied best scores within 1e-10 evenly.

Use 178's eight list 2s, eight 4s and the 2 in a sequence on
89.08 separately. Also score on the new two-digit indices.
Always exclude the whole source photograph. Average targets
within each group, giving each target photograph equal weight
within the index group and each mark equal weight elsewhere.
Average sources within photograph then photographs equally.
Repeat the weighting after excluding 22 for the paired control.
Report source results by photograph and sensitivity to the cut.

I expect matching the 2 to beat a uniform denominator by at
least ten points on lists while losing at most five points
on true 4s. For evidence that the identity of the digit helps,
require ten points more list accuracy than matching the other
digit on the paired subset. Report the gap to 40.03a, already
chosen with hindsight on these lists. Check whether that choice
also works on the new index targets. This is a small development
experiment with supplied locations, no changes to the edition or
benchmarks.
