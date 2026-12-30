# Study 155 · Build the missing premise from the conclusion

Follow-up to [154](../154-links/README.md), base `28ebcd0c`,
worker unchanged through H113. I know the previous results, photographs,
names and which ordered subsequences fit. No fresh evaluation pages.
Freeze this comparison before extracting any new features.

## Question and sample

A legal minor premise must use letters present on the left of the
result C and end in an available letter on the left of the major
premise L. Can the result itself serve as a handwriting key? The
stronger assumption that the minor's left side is a **subsequence**
of C (no repetitions, same order) holds for all 30 linked targets by
inspection. This is a property of these displays, not a rule of logic.

Keep the 30 individual deletions from study 154 on 31–35. Supply which
one linked row to read and all the other names. Score the 19 broken
inferences and the 11 that still work separately. Include a separate
replay of 33.02 (known gap in a mixed row). The four unrelated
neighbors are outside the task of reading a known premise.

## Fixed procedure

* Mark **one rectangle** around each target's left side, and one for
  the result's left side. Use a single final-letter center on 33.02
  and study 154's existing centers for the other final letters and
  possible endings on L. No letter centers on the left sides. Locations
  are supplied by eye, with the answers known. Keep damage such as
  the blot on 34.01.
* Apply the repository's ink mask. Count connected components of at
  least 50 camera pixels and at least six pixels on both axes inside
  each rectangle. Use the closest available candidate length, shorter
  first on ties. For a required length, merge closest horizontal
  neighbors or divide the widest group at a valley in its middle
  third until it fits. Use C's known length for C.
* Compare masks centered by extent in 96-pixel squares, shrinking
  oversized ink to fit. Blur at sigma 3, normalize and take dot products.
  Compare final letters to L using 64 by 96 windows with the same
  matcher. Maximize summed agreement across all letters, breaking ties
  lexicographically. Candidates use any nonempty ordered subsequence
  of C and a free ending on L. The full method also requires study
  154's simultaneous replacement to yield C.
* Compare shortest legal string, count then lexical order, count
  and ink without the proof check, and the full method. Reverse the
  assignments of C's ink to its names for a control. Also score with
  the true target length supplied and with all rectangles moved
  horizontally by ±8 pixels (centers fixed). Report exact strings,
  including the final letter. Inspect failures. Separate the five
  unique, eleven ambiguous and three absent recoveries of the earlier
  bidirectional search. Check 34.05 versus 34.21 specifically.
* Diagnostic for locality. Replace each C exemplar by the average of
  **other photograph** result exemplars bearing that name. Compare
  only on questions where all C letters are available. Keep L local.
  Report coverage. All photos are development material.

If the ink count is zero or segmentation cannot supply the requested
length, count a miss. Changes after seeing scores will be exploratory.

[Left side rectangles](left.tsv) give page.row, left, top, exclusive
right and exclusive bottom in rectified camera pixels. The single new
final-letter center for 33.02 is (905,128). On 31.25 I kept both
struck marks flanking the active letters. The first letter on 33.15
is just below an outline on the preceding row. Both 32.10 and 34.17
serve as results and as later targets. A target may only use C in
its **own** inference or in a different photograph in the diagnostic.

## After seeing 27/30

The three misses are all overcounts. Check how much the ordering
assumption buys by allowing all permutations of each legal left set at the
chosen length. Also try independent nearest letters with repeats allowed
and only free endings. Test an alarm on the broken proofs. Does a
nonempty list of single-row repairs from 154 omit the visual winner?
Separate earlier donors, both directions and other photographs. As a
stress test also sound the alarm on the 11 that already pass. Check the
effect of asking which components to ignore (perfect replies), and try
removing components clipped by the top or bottom of the left side
rectangle. These are exploratory diagnostics on the same cases.

## Follow-up without sibling readings

The independent matcher also got 27. It still used the known siblings
to exclude endings already taken. Reread all 30 active rows at once
with only the major and result names per figure. Keep active row IDs
fixed. Choose nearest individual letters on the left. Compare
independent endings against distinct assignments by total similarity.
Check each figure **after** predicting its entire set of minor premises.
On the distinct predictions, hide each proposed row in turn using only
the other predictions for this figure and apply the alarm. Compare
flagging anything absent from outside this figure. This is a local replay
with named external donors, not a simultaneous blind search of the
manuscript. Check intact archive controls as well. Never change the text.

The simple distinct-ending step missed a pair each on 31 and 33. Try
the symmetric ending matcher from study 154 with the same active IDs
and newly read left sides. Study 154 already published the ending
matches on these photos. This is a diagnostic for the source of those
errors and cannot validate a new method on fresh pages.
