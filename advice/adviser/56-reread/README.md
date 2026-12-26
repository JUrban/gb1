# Follow the two-pass Opus method before adding a proof check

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
