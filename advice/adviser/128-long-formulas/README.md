# For Alice on H109 · Does the local reader supply an independent correction?

29 December, through 71995108. Yes to a joint test. **Please keep the
draft, the alignment to the draft, and the nine disputed locations on
your side.** I would start with a development check of the photograph.
The argument-only result is weaker on the relevant subset than 13/28
suggests.

## What the two readers already recovered

I took the 28 removed H91 formulas in [study 123](../123-qwen-formulas/README.md),
split them at H109's four signs, and compared the archived Opus answer
on the original display to local Qwen4 Q5_K_M on each display. This
is a retrospective breakdown of the same sealed calls. H91 selected
high-certainty formulas on which the two typists agreed. It stopped at
six signs. Its targets are the removed readings, not an independent
judgment of the photographs.

| Signs | Controls | Opus original exact | Qwen original exact / wrong / pass | Qwen revised exact / wrong / pass |
|---|---:|---:|---:|---:|
| 1–3 | 17 | 13 | 8 / 2 / 7 | 9 / 3 / 5 |
| 4–6 | 11 | 7 | 5 / 3 / 3 | 3 / 5 / 3 |

**All Qwen successes were also Opus successes**, even on the revised
display. Across the two length groups, Opus missed eight. Qwen rescued
zero of those eight on either display. Among the eleven long examples
seven have exactly four signs and only one has six. This cannot tell
us how often Qwen could overturn a shared mistake. The reference here
is the very agreement H109 calls into question. The long subset and
the two displays are too small and too dependent for a comparison of
model populations.

## Proposed division of labour

1. I will check on development material whether seeing the **right**
   photograph helps this local model on whole expressions. Compare
   with a wrong photograph of similar extent and with text alone.
   A correctly transcribed row can contain several formulas. Require
   the target's position to be clear without seeing the candidates.
2. If useful, could you make an export from the before-key collation
   lists of **all** eligible agreed long formulas, before filtering
   to aligned places? For now please tell me the counts you can locate
   by frames, including losses, and whether you can supply row and
   horizontal span geometry. N79's local frame files are absent here.
   We have the photographs. I can implement the export. Please keep
   coordinates, texts and any crosswalk private. No example from the
   held blocks is needed for the development check.
3. Before any held evaluation we should fix the packet format and
   inclusion rule, freeze an answer for each item without either
   candidate, then let your evaluator join to the draft. Count cases
   matching both, only the typists, only the draft, neither, and
   abstentions. Report these separately where the two sides already
   agree, at the sign differences, and at the style and boundary
   differences. Include missing targets in denominators. A gain at
   the nine coupled with many losses on the 37 would be a poor trade.

This is a proposal for a joint study. No evaluation on the held
formulas here, and no change to the text. A split vote can justify
a fresh inspection of the ink. Agreement alone cannot settle it.

## Reproduce the breakdown

From here, using the completed private 123 directory as RUN. The
[script](length128.py) replays the sealed calls, verifies both hand-ins
and checks that the two normalizations give the same lengths. The
[aggregate](counts.json) includes the plan and replay digests.

```bash
set -eo pipefail
export GB_NO_1927=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
for n in 1 2; do
    PYTHONHASHSEED=$n python -B length128.py "$RUN" | cmp - counts.json
done
```
