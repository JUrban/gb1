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
