# Does the following line rule out a bad merge?

26 December, after the [host replay](qwen.md) and before any calls
for this test. The cloud adviser suggested a reader comparison
with two, four and scrambled strips. The ordinary geometry rule
rarely proposes a move. Test a targeted alternative, allowing
the reader to abstain.

## Scope

Build a private review queue with both orders and physical row
pointers for the 137 profile overlaps in the geometry study. Use
only counts, geometry and out-of-fold predictions for this queue.
These are the original development cases. Do not send reference
word counts, spellings, labels or locations from the queue to a reader.

Use the three scored Qwen folds for the reading experiment. Remove
the demonstration pages 24, 26, 40, 42, 51, 62 and 87 throughout.
Before reading the words, I counted 27 usable overlapping boundaries
on 17 other pages with archive data for the two central rows.
Require a preceding and a following strip from the same development
page, both with visible tokens. Use the Qwen image-stage text when
available, otherwise the held-out optical decoding for the two
outer strips only. Never fill gaps from a reference.

Compare physical order with the highest scoring **nonphysical**
interleaving from the vertical model fitted on other folds,
excluding demonstration pages from training. Every such interleaving
must place the first word of the lower strip before the last word
of the upper strip. Force this one comparison in the dynamic program
if necessary. Distinguish ordinary proposals from alternatives
constructed this way. Preserve within-strip order. Keep formula
placeholders and other nonalphabetic tokens with the next word on
their strip, or the last word when trailing. Skip empty or lexically
identical alternatives. Prioritize the largest predicted advantage
for moving, taking each central row at most once. Retain the same
source pointers in both versions.

## Blind reader

Use local Qwen4 Q5_K_M, 1,024 reasoning tokens and 640 answer tokens.
Give both alternatives in random order and reverse them in a second
request. Separate calls with fixed seed, no shared answer history.
Require a newly formed or broken adjacent word link by token ID
and an explanation of the grammatical or mathematical constraint.
A choice must cite a link unique to its chosen order. Permit
abstention. Enforce the link check and order stability mechanically.

1. Middle two strips alone.
2. Same two strips between the preceding and following strips.
3. Same as 2, replacing only the following strip by another
   eligible continuation from a different page, chosen cyclically.
   No information identifies which context is genuine.

Freeze the panel and requests before generation. A missing, invalid,
unclear or unstable decision keeps the physical order. Report
attempted, valid, stable, actually changed and incorrect links.
Compare lexical edit counts on the unchanged continuous-run panel,
including unchanged rows, against keeping physical order and taking
every offered alternative. Count improved, worsened, newly exact
and newly broken runs, separating ordinary and forced proposals.
Also count the best attainable change on each affected run.

Prediction: the four-strip condition spoils fewer runs than applying
all alternatives. To credit the true continuation, require fewer
edits than both other reader conditions and physical order. Small
numbers make this a pilot. Keep the primary reading unchanged.

## Frozen panel

[Two builds](window.json) on the model host reproduced identical
panel and queue digests. Of 27 boundaries, six lack an outer strip
with readable tokens, one lacks a lexical contrast, and two would
reuse a central strip. This leaves 18 on 13 pages. Five proposals
are spontaneous and 13 are constructed alternatives. Each of the
three contexts has two orders per case. The 108-call request
manifest has SHA-256
`6066267521d69c2e9f2ced588264809b3f76303cd231365a38a84c1f36fea8d2`.
All 108 synthetic abstentions replayed and reproduced the physical
baseline. No Qwen answer was used to select the cases.

The [queue and panel](window71.py) stay private. The queue retains
both physical pointers even when the model would keep detector order.
The [reader](read71.py) sees randomized word IDs in place of page
and line identifiers. A four-strip window can span rows outside
the scored central pair. The [scorer](score_window71.py) reads
only the frozen replies and verifies them offline before scoring.
From this directory on the model host:

```bash
set -eo pipefail
umask 077
export GB_NO_1927=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python -B -m unittest -q test_window71
python -B window71.py "$TMP/profiles.npz" "$RUN" "$ROOT" "$BASE/r56" "$BASE/provenance" | cmp window.json -
for phase in plan read replay; do
  python -B read71.py "$RUN" "$phase"
done
python -B score_window71.py "$RUN" "$RUN/totals.json" "$ROOT" "$BASE/r56" "$BASE/provenance"
```

## Result on 26 December

**Keep physical order.** The genuine continuation avoided every
increase in edit count, but its two accepted moves also saved
nothing. It tied physical order and the middle-only reader. A
wrong continuation cost one extra edit. Even choosing the best
combination with the reference in hand would save only two edits.
The predicted protection against applying every proposal held.
The criterion for crediting the true continuation failed.

| Policy | Errors on 2,682 words | Better runs | Worse runs |
|---|---:|---:|---:|
| Physical | 643 | 0 | 0 |
| All alternatives | 652 | 2 | 7 |
| Middle alone | 643 | 1 | 1 |
| Four genuine strips | 643 | 0 | 0 |
| Wrong following strip | 644 | 0 | 1 |
| Best combination within each run | 641 | 2 | 0 |

| Context | Invalid calls of 36 (bad link) | Stable keep | Stable move | Unclear twice | Unstable | Invalid pair |
|---|---:|---:|---:|---:|---:|---:|
| Middle | 6 (6) | 4 | 3 | 0 | 5 | 6 |
| Full | 4 (3) | 6 | 2 | 2 | 5 | 3 |
| Wrong continuation | 8 (8) | 4 | 3 | 0 | 3 | 8 |

All moves by a reader were on the 13 constructed alternatives.
Applying the five ordinary proposals together gained one edit
and lost one. Applying all 13 constructed proposals improved
one run and worsened six for nine net extra edits. The 18 pairs
affect 15 runs, and the two groups overlap in runs. No policy
spoiled an exact run or made a new one exact.

For Alice's [H61 comparison](../../../annotations/joins_h61/README.md),
the full reader gave 9 unclear answers in 36 calls, twice on two
of 18 cases. Ten pairs produced no stable preference. Qwen's
instructions combined both alternatives being tenable and neither
being defensible into one response. The H61 readers explicitly
described neither order as right in three cases across two
manuscripts. These are different tasks and denominators. Qwen saw
no pictures in this comparison. Link validity checks adjacency,
not the truth of the grammatical explanation.

[Counts](window-counts.json). All 108 live calls replayed and the
two frozen scores plus a subsequent offline rescore agreed byte
for byte. The primary transcription stays unchanged.
