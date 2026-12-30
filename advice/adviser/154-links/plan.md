# Study 154 · Does this conclusion supply a premise?

[153](../153-contrast/README.md) asked for real neighbors that do and
do not link. Test Hertz's worked examples in 1929/30, pages 31–35,
before the denser two-column diagrams on 36. Worker through H113,
master `ac12762b`. I know the text discussion, masked formula layouts,
the upper-case restatement on 35 and earlier studies including [137](../137-hertz/README.md).
I have not checked these lower-case term lists or the photographs for
this experiment. Development only, no changes to text or marks.

## Selection and question

Freeze the [14 layout candidates](masked.tsv) first. Accept rows with
one plain sequent (single lower-case letters, one conclusion). Detect
a separator by a missing edition row between two such rows or by
underlining of the last premise. Take preceding contiguous sequent rows
as candidate suppliers, even if one is itself the conclusion of an
earlier block. This deliberately admits distractors. The manifest gives
page.result and the row/left-width pairs for the suppliers, last premise
and result. A width check already suggests 33.06 may be impossible.

Given each supplier's left side, the last premise L → q and result C → r,
hide **every** supplier's right-hand letter. Can we tell which of them
recur on L and where? A literal name match in the transcription is the
check, even if the line actually belongs to a different proof. A match
alone cannot establish dependence. Count repeated positions separately
when ambiguous. Keep all 35 queries including misses. Count expert and
machine material separately.

## Fixed comparisons

1. Mark the 35 final letters and 39 candidate positions on the original
   rectified photographs before scoring. Use [153](../153-contrast/terms153.py)'s
   symmetric two-width matcher. Compare each final letter with every
   position on L. Repeat moving all **supplier** centers horizontally
   by ±8 pixels. An independent reader always chooses the closest
   match. Include always choosing the first position as a control.
2. Enumerate nonempty partial one-to-one assignments from suppliers to
   positions of L. A selected supplier replaces its assigned letter by
   its own left side. Require q = r and the union of those left sides and
   surviving L letters to equal the set C. Assume distinct terms within
   L and C. Reject a block if there is no solution. Report how many
   assignments actually include all observed matches, and how many
   individual decisions are unanimous. No result-name evidence for the
   hidden letters beyond this constraint. Score separately per block.
3. Select a feasible assignment by summed similarity, and compare to
   preferring the latest rows in order (more suppliers, then later rows,
   then earlier positions). Since extra matches add score, also report
   mean similarity. Controls use an unconstrained maximum-cardinality
   assignment and the **width** of C alone, ignoring its letter names
   and final letter. Show false links, correct links, abstentions, wrong
   slots and exact blocks. Break remaining ties by the order control.
4. Inspect unexpected cases on the photographs and in the archived
   readings. Distinguish mistakes in the text from mistakes in this
   reconstruction. Any rule revised after inspection is exploratory.

## Placement notes before scoring

[Points](points.tsv) records the block, one-based index, x and y on
the rectified page. Upper final letters in reading order come first,
then L left to right. I marked the ink by eye, so placement is informed
by visible letter shapes. On 32.15 I used the intact end of row 12
above the small cancellation. On 32.27 I used the right group. On 33.25
I used the survivor to the left of the long cancellation on row 20 and
the darker short letter before the loop on 23. No exclusions.

The photo of 33.06 shows another supplier above 33.03 next to a colon.
The edition has a gap after the introduction on 33.02. Keep the original
block. Explore the effect of adding that supplier separately after scoring.

## Exploratory follow-up after the link scores

The note in [the alignment](../../../annotations/align/p033.txt)
and [32](../32-avoidance/README.md) already identified the formula
next to Beispiel. Try retrieving it without using the note. Given the
full names of the other premises, keep those ending in distinct letters
on L and check the rule. If the proof fails, try adding one sequent from
outside the whole block. Compare earlier sources with both directions,
and test removing the whole photograph from the donor pool. Compare to
allowing any sequent ending in a free position, without checking C.

Simulate erasing each upper row in turn on the other 13 panels. Include
the four unrelated rows. Does the proof break? If so, does just one
distinct formula repair it? Does it match the exact original string of
letters? Include errors when the true formula never occurs elsewhere.
Test also whether keeping just the latest rows up to the capacity of L
before matching the handwriting resolves the 34.17 problem.
