# Read the passage again with a line-specific word list

26 December, after the [extra examples](ink_search.md). For Alice's
stage 8b suggestion. The top 30 full-line CTC proposals contained
18 of the 30 retrievable missing occurrences versus three under
a rotation. Six extra gallery cells changed no missing-word hits.
Test whether Qwen can use the proposals directly. A high rank only
means that a spelling fits better than many other novel spellings.
It says nothing about whether a change is needed.

## Before generation

Keep all 73 image requests covering 212 rows from the same 12-page
development pilot. No filtering by score, reference vocabulary or
past correctness. Start from the sealed immediate [passage
reconstruction](passage-results.md) after image review. Give the
reader its argument sketch, page reading, target strip images and
target text with token addresses. Ask what the argument requires,
where the current reading fails and whether the ink supports a
specific repair over keeping the text. Allow abstention.

1. Empty suggestions, allowing free recall.
2. The 30 proposals ranked for this row.
3. The 30 proposals ranked for a different request on this page,
   using exactly the earlier cyclic rotation.

Allow one new lexical word per row, replacing one or two consecutive
ordinary tokens or filling a gap. A word outside the list is legal
in every condition. Protect formula markers and punctuation. Ignore
invalid edits and keep the original on any failed response. No retry.
Images, text, evidence requirements and response format are held
fixed. Do not tell Qwen which list it received. Include no reference,
other reader's answer, earlier scores or indication of which rows
will be scored. The optical lists were built on the original pilot
strict reading. Its proposed token offsets may be stale on a different
passage reading, so show spellings alone.

Use the local Qwen4 Q5_K_M server with 2,048 reasoning tokens. Rotate
through the six permutations of conditions. Verify the input digests
and context limits before generation. Require a full offline replay
before using references. Keep scores and all manuscript materials
separate. Release code, hashes and aggregate counts only.

## Decision

Primary comparison is word edits on the original 146 scored rows
and 743 words against shifted lists. Also require fewer errors than
empty lists and the frozen starting text for adoption. Report paired
page bootstrap intervals and runs of improved and worsened rows,
newly exact and newly spoiled rows. Count missing-word recovery on
the same 66 occurrences, separately tracking losses. My prediction
is more hits with matched than shifted suggestions, but an overall
gain is less certain. This is a development pilot with reused pages.
No change to the main reading.
