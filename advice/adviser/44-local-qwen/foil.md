# Qwen confirmed 58 of 79 spans against a different row

[Plan and replay](foil-plan.md) · [aggregate results](foil-counts.json) · [main trial](results.md)

**Do not raise a word's confidence on this reader's confirmation.** We rotated the strips within each development page by half the eligible rows. All 80 target images differed in bytes. We kept each question, context, target ID and gallery fixed and replayed the original request hashes successfully before the new calls. The 29 perturbed requests took 171.8 seconds and generated 11,249 tokens.

| Generated confirmation | Aligned strips | Other strips | Same span under both assignments |
|---|---:|---:|---:|
| At any stated confidence | 79 | 71 | 58 |
| At least 85 under both assignments | 72 | 69 | 55 |
| Entire check identical, including reason and certainty | 79 | 71 | 0 |

Thus 73.4% of the original confirmations survived on a different row. Even for the high-confidence subset, 76.4% survived. The exact reasons and certainty together never repeated verbatim. Counts are multiset intersections by page, row and span, before discarding invalid proposed edits. One aligned row and no reassigned rows had empty check lists. The generated reading changed on seven of 80 targets and the accepted reading on five.

**Score.** On the 61 clean rows, the text pass had 76 errors, aligned images 77 and wrong strips 75. Against the wrong assignment the aligned images helped no row, hurt two and tied 59. Both predictions held. These two errors do not establish an advantage to wrong images. Repeated outlines, neighboring text visible at the edges, serial ordering, numerical variation and limited editing can affect this test. It does show how often an apparently specific claim tolerates a different strip.

**Pipeline consequence.** For local image replies, `pipeline.py passes apply` keeps the original response and reasons in the pass folder, but ignores confirmed verdicts in the confidence lookup. Unsure verdicts and actual image edits keep their ordinary treatment. Other readers' answers retain the prior behaviour. The rest of the borrowed confidence table remains provisional. The running text, reports and answers of the published 1927 run were not changed.
