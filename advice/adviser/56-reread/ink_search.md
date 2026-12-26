# Search the handwriting bank before the language model names a word

26 December. Register on the same twelve development pages after
the [gallery audit](gallery_audit.md), before scoring this search.
The [draft lookup](lookup.md) requires Qwen to name a rival. Here
the reader can also search by the ink. Alice's H31 scored fixed
word frames. We score each candidate on the **whole line** so
word boundaries are free to shift.

## Blind search

* Use the original local pilot's sealed text and image packets.
  Use only its actual image targets, 212 rows in 73 requests.
  Recompute A1 frame probabilities on the corresponding grayscale
  lines with each page's own held-out model. No stored frame
  object with extra fields, edited text, other reader, reference
  transcription or reserved page may enter the search.
* Eligible spellings are the exact labels in this fold's existing
  gallery absent as independent alphabetic words from the **entire**
  displayed optical page (raw, first and the eight alternatives).
  Also exclude those already in the current target reading.
* Start with the same strict text Qwen saw on its first return to
  the ink. Try each eligible spelling in place of one ordinary
  word, in place of two adjacent words with no intervening
  punctuation, and in a gap including either end of the line.
  Keep external punctuation and all formula marks. Rank a word
  by its highest whole-line CTC log likelihood across placements.
  Break ties by spelling and then the original placement order.
  Keep the top 30 distinct spellings and where each fits. Missing
  or impossible evidence contributes no proposal.
* Compute on CPU while the GPU reads the remaining pages. Use
  a single image per optical forward pass with the original
  padding. Run twice, require identical records and record model,
  image and request digests before touching the key.

## Comparison

For each request take the highest ranked proposal per target row,
skipping existing labels and duplicates. Replace at most one cell
per row, last non-current label first. Protect existing proposed
labels. Preserve every other cell and the grid size. A control
takes proposals from the next image request on the same page,
wrapping once and matching rows in order. Never use a missing
slot in a shorter control group as the reason to drop a target.
Cycle through the control group's targets.

Compare exact matches to the 66 missing word occurrences and
the other four vocabulary groups, including any lost coverage
and all 615 lexical tokens. Report top 1, 5, 10 and 30 proposal
coverage on the 30 retrievable occurrences before selection.
Measure changes against the original and the shifted control.
If real grids improve on both for absent words **and** preserve
at least the original total exact coverage, try the visual
comparison unchanged. Otherwise diagnose the losses first.
No prediction is promoted directly into the manuscript.
