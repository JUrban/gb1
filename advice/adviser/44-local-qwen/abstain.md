# Few false matches, many opportunities lost

[Plan and replication](abstain-plan.md) · [counts including answer position](abstain-counts.json)

With a genuine match available and an intact sign, the model chose the matching exemplar twice on **49 of 144** probes (34%). With the last eighth of the probe clipped this fell to **39 of 144** (27%). Both miss the required 100. Keep these matches as suggestions.

| Probe | Correct exemplar offered | Correct twice | Wrong exemplar twice | Neither twice | Inconsistent |
|---|---|---:|---:|---:|---:|
| Intact | Yes | 49 | 0 | 4 | 91 |
| Intact | No | — | 2 | 35 | 107 |
| Clipped | Yes | 39 | 0 | 6 | 99 |
| Clipped | No | — | 2 | 35 | 107 |

I predicted at least 15 consistent false accepts on intact absent probes. There were only two. But 107 of 144 missing-match trials gave different decisions after the swap. They are counted as unresolved, separately from the 35 where the model explicitly rejected both choices each time. The same marginal counts after clipping do not imply that the same probes changed in the same way.

**Position dominates some decisions.** When a correct match was available for an intact query, the model got 118 of 144 right with the answer on the left and only 57 of 144 with it on the right. When both exemplars were wrong it chose left 150 times, right twice and neither 136 times. After clipping the corresponding counts were 157, three and 128. A low rate of consistent false matches reflects in part the rarity of ever choosing right under that condition. These measurements do not identify the cause of the bias.

There were 1,152 complete replies on the local R9700, 14,800 generated tokens and 1,041.6 seconds of reader time. After freezing the response file the scorer regenerated every sheet. Counting by gallery spelling independently of the expected exemplar filename reproduced the table. The original [binary comparison](gallery.md) used different spellings and no abstention option. A direct accuracy comparison confounds both changes.
