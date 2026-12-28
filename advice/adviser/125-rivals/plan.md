# Can we raise an objection when all three stages agree?

On `ef19bc54`. [122](../122-contrasts/README.md) found 27 shared
differences from the reference with both words in a distant passage.
We knew the missing alternatives from the key. [124](../124-qwen-contrasts/README.md)
asks what to do when given two words. Here the procedure must supply
its own second word and decide **where to spend reviews**. I know
the earlier counts, the page 87 dispute and several other examples.
This is development work. No new counts or proposals inspected yet.

## Input before scoring

* Project the 540 development rows of [68](../68-witness/README.md)
  to A1 + LMB, Opus text, Opus final and location. Start from
  **every** alphabetic final word of at least five letters forced
  to the same word in each earlier row at a unique position on
  every optimal alignment to final. Include repeated tokens and
  agreements with the eventual key. Report shorter cases separately
  only when tracing the 27. The earlier stages are dependent.
* Use [122's index](../122-contrasts/cards122.py) with the same page
  distance greater than four and five physical row positions.
  Omit the six reserved pages before loading. Use only 1929/30
  German T/M text. Never use the target page in retrieval. The
  query sees the final machine row with that token blank, plus only
  available **final machine** rows up to five positions either side.
* A rival is a different word at least five letters long satisfying
  the worker's [common prefix condition](../../../scripts/scholar_loop.py#L1345-L1353).
  Require a window with both words in the primary test. As a coverage
  comparison allow the rival alone anywhere distant. In each case
  count at most one proposal per site, even if many forms occur.

## Ranking and cost

1. At each occurrence count how far the **exact local construction**
   continues from the gap to left and right, at most two tokens per
   side. Sum the lengths. Stop on a mismatch, boundary, non-letter
   or either of the pair. Use the same physical row. Compute the
   best matching length of the current word anywhere distant too.
2. Within each search take the best rival by matching length minus
   the current best, then matching length, then number of shared
   non-stop stems between the masked query and its five-row window
   excluding both candidates' stems. Use more supporting pages,
   then lexical order and earliest evidence to break ties. Order
   sites the same way through page count, then a stable shuffled
   tie by address. No key, question logs or later votes for ranking.
3. Primary measure is how many single-word substitutions would
   save an edit in the **first 25 reviews** in the joint search.
   Show 10, 50 and all too. Compare with the wider search, and
   with a context-free choice and ordering by how many pages
   exhibit the joint pair. Report whenever no alternative exists,
   how many would do damage or tie, and the yield of requiring
   positive local advantage. Count source pages and shared evidence
   rows. A review does not authorize an edit.
4. Freeze the proposals before opening the scorer. Measure each
   change in isolation by whole-row token edit cost as in 122.
   Also count how often the forced reference alternative was in
   reach, among the 93 inherited differences of 68 and the 27
   above. Report the familiar 87.23 separately. For sensitivity,
   exclude 87 and 100 as targets and repeat with all 540 target
   rows' **pages** removed from the evidence index. This last cut
   also excludes other lines on those pages.

I expect at most three repairs in the top 25 of the joint search
and more damage than repairs even with a strict local advantage.
Do not recommend automatic changes from a small positive result.
Keep generated proposals and archive keys outside Git.
