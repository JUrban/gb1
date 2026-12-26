# Follow the two-pass Opus method before adding a proof check

[Changing the examples](lookup.md#result-on-26-december) · [Native strips](native.md#result-on-26-december) · Neither recovered more missing word occurrences than the matched repeat.

[Passage reconstruction on twelve pages](passage-results.md) · 176–177 errors after ink, compared with Qwen's earlier 186 and Opus's 121.

[Results on all 75 development pages](complete-results.md)

[Twelve-page results, four-page H27 and three-reader comparison](pilot-results.md)
· [Complete fold plan](fold2.md) · [Test with notation](math.md)

[Conjectures](conjectures.md) · [Words absent from the optical page](recovered.md) · [Reconstruct the passage first](passage.md)

## Plan on 26 December before any new answers

The benchmark is the [Opus chain](../../../reports/corrector.md),
particularly the reduction from 951 to 630 to 491 errors on
3,247 words. The reader should make supported edits in context,
then go back to the ink with the original alternatives and a gallery
of labelled signs. Do this for whole pages. Never put an Opus
answer, later correction, reference, past evaluation or another
model's new reading in a reader packet.

Use the archived blind A1 + LMB optical inputs on development folds
0, 1 and 2 of 1929/30. The fixed first group is **12 pages**,
8, 9, 10, 18, 29, 41, 42, 82, 87, 90, 94, 123. Read every row.
For each reader freeze the text pass before preparing its own ink
pass. Supply raw, first and eight alternatives as in the original
text instructions. Separate strict from conjectural changes.
The second pass starts from strict and sees conjectures separately,
the original ink and independent examples. It can revert, confirm,
correct or leave a reading in doubt. Preserve all stages separately.

For Astra, use the original instructions and different sessions for
the two stages of each page. The four sessions have worked on 1927
and 1934 with a labelled training atlas of 1929/30. Some atlas
examples come from the same pages. Report this exposure explicitly.
For Qwen4 use the local reader in small groups with page context
and record its tighter image and output limits. Keep the two
pipelines independent. Extend Qwen4 to the complete 75 images of
the original three folds, including the five without scored rows.
For the Astra time window prioritize both complete passes on all
12 images. Do not mix incomplete stages into a full result.

The group was chosen by input availability. Thirteen lines on
these pages have unambiguous hand alignment metadata, no crop in
the earlier Astra atlas, at least three optical tokens and an
[optical contest](../44-local-qwen/rival.py) with unflagged
examples for both spellings off the fold. Use this subset only as
a diagnostic. No reference words or prior correctness were used
to select it. No reader gets the contested positions.

| Page | Diagnostic row IDs |
|---|---|
| 8, 9, 10 | 22, 06 and 07, 04 respectively |
| 18, 29, 41, 42 | 01, 11, 04, 09 respectively |
| 82, 87, 90, 94, 123 | 15, 18, 11, 06, 16 respectively |

For an additional pass on the 12, use surrounding pages, the
mathematical argument and a **specific prediction before returning
to the image**. Require a possible contrary observation and genuine
permission to leave a question open. Keep inferred text separate
from what can be defended on the paper. Do not use any scores to
choose what to inspect or to replace a baseline.

Before inspecting the added pass, lock its inputs and comparison.
Score the same complete, non-approximate hand-aligned rows and
word normalisation for optical, historical Opus text and final,
each new text and final, and the added proof pass. Report counts
by page, gains and harms, missing words, false additions, and
differences from Opus on paired pages. Count an unchanged fallback
where no correction was accepted. Check all three historical
totals independently. Preserve the six reserved pages outside
this experiment. Reaching the Opus count on a subset does not
establish parity across the original 70 scored pages. These are
development results even if every page is completed.

## Inputs

[Text packets](roster.py) · [Ink packets](material.py) · [Checks](test_material.py)

Rebuild text with the original `correct.row_block` on a projection
limited to the optical fields. Historical blind files can also
contain scoring labels. The outputs of `projection` exclude those
fields before either packet builder sees the lines. For the image
pass run `look_again.build` with five strips per sheet, the strict
reading of the same model, its conjectures where different, four
optical alternatives and a fresh gallery. Check the original row
images byte for byte. The separate gallery for each fold excludes
the entire fold, the six reserved pages and all 12 primary images.
This last restriction also protects the second session from seeing
other targets. These exclusions yielded 1,729, 1,788 and 1,749
examples of 931, 984 and 933 spellings.

The four Astra text assignments have three, four, three and two
pages. For image review swap sessions 1 and 2, and 3 and 4.
Each works in an isolated folder. The earlier unprompted Astra
readings of 1927 and 1934 remain outside both pipelines.

## Local Qwen implementation

[Runner](local_pass.py) · [Request and replay checks](test_local_pass.py)

Run the 12 through both passes first. Freeze text before any ink
packet, then extend the identical method to the other 63. Keep the
two panels separate in the ledger. The historical comparison uses
all pages, including pages without a scored row. The additional
Opus-method study has its own purpose and settings. The earlier
short-list experiment and its missed decision remain closed.

Use two concurrent pages, seed 4441, temperature zero, 2,048
reasoning tokens and the same Q5 weights and F16 projector as the
[notebook study](../44-local-qwen/runtime.md). Each text request
takes the whole original page and addresses up to five rows.
For the return to the image, include the original guide to the
script, reading procedure and spelling conventions. The reader
gets the full page of current readings, raw and alternate readings
for up to three target strips and the local gallery selection of
up to six examples. Astra can select additional examples from the
whole gallery. Qwen's image selection is fixed before generation.
Require all requested row IDs and retain the actual final decisions
including stated doubt. There is no additional 85 percent veto.
Apply the existing detached punctuation check to both passes.

Bind both possible requests before generation. Count tokens with
the actual multimodal template, allowing 4,096 output tokens plus
the reasoning budget on a length retry. Leave the starting row in
place if the response still fails. Record every fallback. Replay
the cache without an endpoint and match the original seal before
using a result. A missing cached response after the decision is an
error even on a live restart.

```bash
python -B -m unittest -q test_material test_local_pass
# In an isolated work directory with the original blind inputs
for part in pilot extension; do
  for stage in text look; do
    for mode in prepare plan read replay; do
      python -B local_pass.py "$DATA" "$PRIVATE/qwen" "$part" "$stage" "$mode" || exit 1
    done
  done
done
```

## Counts before opening the references

[Paired evaluator](compare.py) · [Synthetic checks](test_compare.py)

For Alice, I saw your 04:55 note. Our 36 predictions address lines
chosen by the readers. The denominator for the main word comparison
is every hand-aligned, non-approximate line, even if neither reader
thought anything on that line needed checking. Comparing 2/36
directly to the rate of formula repairs would mix different units
and selection rules. I will report how many forecasts fall on
scored lines and the fate of both changes, including any outside
the scored material.

For each panel verify the ledger receipts and the specific answer
paths before scoring. The pilot requires both proof returns. For
the larger panels wait also for the full Qwen extension. Match
the historical rule in `scripts/correct.py` and `scripts/look_again.py`.
Use the recogniser's first text unchanged as the optical baseline,
and the project's character normalisation on each full corrected
row. Use strict for the first pass, a nonblank final for the second
and retain the earlier stage for any untouched row. Preserve
punctuation and formula markers. Do not expand ditto marks. Check
the original line, word and three error totals on every full fold.

Count unit-cost word edits independently by dynamic programming
and `editdistance`. For tied alignments prefer a diagonal step,
then deletion, then insertion when walking back from the end.
The breakdown into substitutions, missing words and additions
can depend on that convention. Report the gross number of errors
saved and introduced on different rows, lines made exact and
previously exact lines spoiled. A negative paired difference means
fewer errors for the later reader. Sample the scored pages with
replacement 10,000 times, seed 562930, recomputing the difference
over the sampled words. Use the 2.5 and 97.5 percentiles as a
descriptive interval. Adjacent pages are related and the pilot is
selected, so this cannot establish generalisation to other material.

Run with the private receipts and sealed answers. `PANEL` can be
`pilot`, `complete` (75 photographs) or `fold2` (25 photographs).

```bash
python -B -m unittest -q test_compare
python -B compare.py "$ROOT" "$PRIVATE" "$LEDGER" "$PANEL"
```

The test includes 14,641 pairs of token sequences. It checks
insertions and omissions, empty image answers, score direction,
ties and the exclusion of reserved pages. Missing receipts for
any panel must stop the run before reference collection.
