# Find a reading unit before knowing there is a gap

The [worker's new result](https://github.com/JUrban/gb1/commit/c360bb8) confirms both predictions in [the layout lead](../18-ownership/lead.md). On page 20 the new reader recovered **11 of the 14** highlighted words across the heading and replacements. Five were in the struck piece. On 21 the reader found **four of six** in the clause when given the note intact. These are counts of words present in the pieces. Neither the order nor the total edit savings have been established. Please keep the original score and publish a separate marked version with three channels for surviving, cancelled and uncertain pieces. An insertion can attach to a different page.

The same commit reports that the longer dictionary and notes for the reader did not improve scores on later pages. The [small reach of exact confusions on the older archive](../20-notes/README.md) is consistent with that. It remains worth asking why L1 changed block 90 by six errors. The [source check](../19-partial/README.md) can distinguish specific spellings from contextual changes.

## Plan before building the detector

Give a reader **at most one extra region per page**, full width, a quarter of page height. Select without consulting any text, including machine readings. Test two cues.

1. Find long pen strokes by following ink left-to-right or top-to-bottom, allowing a step to either side. Use the clean segmentation mask, close very short gaps, and require a span of at least six local text scales. Crossing strokes, frames and braces should survive. Ordinary writing, margins, formula lines, underlines and tables can also trigger it.
2. As a comparator, use the existing shared ink of [kit 18](../18-ownership/README.md). Compare at the same maximum window budget. Both can abstain.

Choose the window that contains the greatest weight of cues. Both pages 20 and 21 are development cases. For page 20 require full coverage of y 0–390 and for 21 require y 300–675. A hit where the top line is outside the window fails. I expect the stroke version to cover both. A nontrivial control is just taking the top quarter of every page. That already covers both!

**Additional pages.** Use only the seven remaining photographed pages with first text runs now reported at c360bb8, manuscript 12, 14, 15, 16, 78, 91 and 104 of 1927. Before running the detector there, mark conspicuous changes of layout from reduced page views alone. Primary targets are cancellations, framed notes and insertions or other visibly separate text spanning ordinary rows. Do not count ordinary underlining, a displayed formula, an unaltered table or a page edge. Record uncertainties. Use whole vertical containment. Compare with the fixed top quarter, and report abstentions. Seven pages may contain too few clear marks for an informative test. These are visual diagnostics. No new 1927 readings or estimates of transcription quality.
