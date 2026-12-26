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

## Faster search validation

The reference search recomputes every candidate line with
PyTorch. The [faster search](splice.py) reuses the surrounding
text and the prefixes of adjacent gallery words. For each
location compute forward probabilities for the left context,
backward probabilities for the right, and sum over the last
frame of the candidate's last character. Blanks beyond that
frame belong to the right context. The same label cannot cross
either boundary without a blank. [Implementation](splice.cpp).

Use ordinary double precision for the shortlist. Keep all
candidates within 0.000001 log units of the 30th. In the deep
tail (cutoff below −500), on long sequences or with unnormalised
input, use all candidates. For **every** retained candidate,
rescore **every** position with the original PyTorch method.
No approximated score enters a result. This is a numerical
shortcut whose output still needs empirical verification.

Before looking at either search's coverage, require the faster
search to agree with itself on two full runs and then with the
reference on all 212 frame digests, labels, ranks, placements
and scores to the stored eight decimals. Keep the two reader
identities distinct even if equal. The reference stays primary
for the original gallery comparison. The faster implementation
also schedules independent one-image calls concurrently. Overall
time includes this change and should be labelled accordingly.

## Search equality and elapsed time

Both runs of each search were internally identical. Across
implementations all 212 frame digests and complete rankings agreed,
including all 6,360 word choices, positions and stored scores. The
[comparison](splice_check.py) was also repeated identically. This
supports using the faster implementation for larger experiments
with these settings. Continue to verify new data independently.

| Search | CPU threads | Through last fold, seconds, run A | Run B |
|---|---:|---:|---:|
| Direct, ffe4e1d | 14 | 784.0 | 732.6 |
| Shared contexts, d6444c0 | 8 | 58.3 | 54.1 |

These are the timers inside the same search function after packet
verification. The complete faster call including packet checks
and writing took 63.1 and 58.8 seconds. Compile with
`g++ -O3 -std=c++17 -fPIC -shared splice.cpp -o splice.so`.
Give each script the project root, private study directory,
ledger, new output file and the indicated `--threads`. For
`splice.py` add the absolute library path after the output.
Use one thread for each BLAS or Torch operation. The timings
include different concurrency for the initial image passes
and other concurrent work on the host. They do not measure
an isolated kernel speedup or a change to transcription accuracy.

The first grid run at 6b54dc4 stopped before writing a grid or
evaluating coverage. It incorrectly expected a fourth field in
a three-field line record. Preserve the two empty original
identities. The v2 runs check the exact triple of row key, text
and image path, with a regression test that also rejects swapped
images. The search, selection rules and decision threshold stay
fixed.

## The fixed-size replacement failed its coverage requirement

Three renders with the packet fix were byte-identical. Two
separate coverage scores matched. Run [search_grids.py](search_grids.py)
at 3d5234f with root, study directory, ledger and new destination.
Register the grids as ink-search-grids-v2. [search_coverage.py](search_coverage.py)
takes the first three paths and returns the aggregate registered
as ink-search-coverage-v2.

| Reference occurrences | Original | Matched | Shifted |
|---|---:|---:|---:|
| First, 479 | 151 | 104 | 106 |
| Alternative, 40 | 14 | 3 | 3 |
| Raw only, 2 | 0 | 0 | 0 |
| Elsewhere on page, 28 | 8 | 6 | 6 |
| Missing from page, 66 | 1 | 4 | 0 |
| Total, 615 | 174 | 117 | 115 |

Both conditions changed 212 of the 433 cells across 73 grids.
The three new exact matches came at the expense of 60 previously
covered occurrences, including 47 in the first reading and 11
among the alternatives. This rules out the proposed replacement
before any generation. It would be premature to conclude that
the visual matches themselves harm transcription.

The search found a real difference **before** the six-cell limit.
Of 30 retrievable occurrences missing from the page, the first
1, 5, 10 and 30 proposals for the correct row contained 4, 10,
14 and 18 respectively. For a different request on the same
page the corresponding counts were 0, 1, 1 and 3. These are
candidate counts, not recovered transcriptions.

## Next comparison fixed before rendering

Retain every original image byte and label. Add one separately
labelled six-cell sheet. Cycle the rows of the request in order,
taking the next highest distinct proposal for each, skipping
all labels already displayed. Compare with the same construction
from the shifted proposals. Keep the same original selection
threshold, including no loss of overall coverage. Verify that
neither new sheet can remove a previous example and that all
73 complete requests fit. Test the original, matched and shifted
conditions on the GPU only if these checks pass. Use the original
field order and a fresh repeat. Compare word errors, spoiled
exact rows, and exact recovery of the 66 missing occurrences
against both controls. Include errors on rows without missing
terms to detect distraction. Never substitute a proposal
directly into the text.

## Additive example sheets

At fd576b4 [the builder](sheet.py) produced identical request
plans three times. [The evaluator](sheet_coverage.py) reproduced
the coverage counts twice. Each extra sheet contributes six new
examples above the 433 originals, so 438 additional cells over
73 requests. In each condition every original image and label
is preserved. A source outline must come from another page and
outside the reserved pages.

| Occurrences covered exactly | Original | Matched supplement | Shifted supplement |
|---|---:|---:|---:|
| Missing from optical page (66) | 1 | 7 | 2 |
| Other lexical tokens (549) | 173 | 173 | 173 |
| All (615) | 174 | 180 | 175 |
| Original occurrences lost | 0 | 0 | 0 |

All six new exact matches in the matched condition concern words
absent from the optical page. This meets the earlier threshold
for testing Qwen. It does not show that Qwen reads them correctly.

The three conditions rotate through all six orders with one
client and separate caches. The extra examples have a separate
grid and matching labels. Both augmented prompts explain that
a label need not occur in a target. Compare with shifted for
the effect of matching and with repeat for the joint effect of
an additional image, labels, instructions and matching.

Use `sheet.py` with the same four arguments as search_grids.py
to make the new plan. Register it as sheet12-plan. Run
`sheet_coverage.py` with the three directory arguments to produce
sheet12-coverage. [The reader](sheet_read.py) takes those three
arguments followed by `plan`, `size`, `read` or `replay`. Check
two sizing passes before generation. Require the exact same
sizes at generation and complete replay before [scoring](sheet_score.py).
Use a separate receipt for each condition. Keep all private
material outside version control.

### Real token counts and replay preflight

All requests fit the same 16,384-token local server. Two runs of
the input counter agreed byte for byte. Peak includes a full
retry with the 2,048 reasoning budget and 4,096 answer tokens.

| 73 requests per condition | Input tokens | Peak total |
|---|---:|---:|
| Original | 189,899 | 9,198 |
| Matched addition | 204,142 | 9,392 |
| Shifted addition | 204,137 | 9,392 |

Use revision 78a4758. The size report is sheet12-fit. Separate
replies under q4-sheet12-repeat, q4-sheet12-matched and
q4-sheet12-shifted feed sheet12-words. A simulated reader
returned unchanged text across all 219 requests and replayed
offline. Scoring reconciled every pilot page and split the
743 words into rows with and without missing vocabulary.

### Results on 26 December

**Qwen recovered five of the 66 missing occurrences in every
condition.** The extra sheet made six more exact labels available.
One of these had a hit, but the same spelling already had a hit
on the same row without the extra sheet. In a follow-up check I
grouped missing reference words by spelling within each row,
allowing for repetitions. Each group's lower and upper hit counts
across optimal alignments were identical in all three readings.
Thus no gain from displaying a label was hidden by a loss on a
different row or spelling.

| Condition | Word errors of 743 | Exact rows of 146 | Errors on 46 rows with missing words | Errors on 100 other rows |
|---|---:|---:|---:|---:|
| Strict text | 190 | 53 | 113 | 77 |
| Archived image review | 186 | 56 | 111 | 75 |
| Fresh repeat | 186 | 54 | 109 | 77 |
| Shifted supplement | 187 | 54 | 111 | 76 |
| Matched supplement | 184 | 56 | 109 | 75 |

All 219 requests validated, with 212 returned rows per condition
including neighbours. Against the repeat, matching improved three
scored rows and worsened two. Against shifted labels it improved
three and worsened one. It restored two exact rows and spoiled
none against either. The paired 95% page bootstrap intervals in
WER percentage points are −1.252 to +0.553 against repeat and
−1.237 to +0.303 against shifted. Both include zero.

The two net edits saved against repeat came on rows without
missing terms. Keep the extra sheet optional. The result gives
little reason to expand the gallery further without changing how
the reader tests a specific proposal against the passage.

[Primary counts](sheet-counts.json) · [Label exposure check](sheet_hits.py)
· [Exposure counts](sheet-hits.json). Each score reproduced
byte for byte. Run offline on the model host from this directory.

```bash
set -eo pipefail
python -B -m unittest -q test_sheet test_sheet_read
python -B sheet_score.py "$ROOT" "$BASE/r56" "$BASE/provenance" | cmp sheet-counts.json -
python -B sheet_hits.py "$ROOT" "$BASE/r56" "$BASE/provenance" | cmp sheet-hits.json -
```
