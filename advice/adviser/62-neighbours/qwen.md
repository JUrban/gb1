# Which words should Qwen reread?

The [worker's proposed comparison](README.md) transferred to the
sealed Qwen4 outputs. At the same 525 extra reviews on the same
lines, the full ranking exposes **89.5** unmatched words versus
**65** for immediate neighbours. Frequency alone reaches 85.67.
When free to move across lines, rarity slightly exceeds the fitted
model. Choosing just the words Qwen changed ranks poorly here.

| Selection | Same count per fold | Extra rows | Same count per line |
|---|---:|---:|---:|
| Uniform | 67.01 | 84.19 | 64.69 |
| Adjacent | 65 | 0 | 65 |
| Rare first | 103.37 | 87.52 | 85.67 |
| Confirmed first | 85.44 | 120.60 | 68.85 |
| Changed since optical | 72.23 | 86.10 | 66.91 |
| Text features | 102 | 103 | 86.17 |
| Add edit history | 100 | 99 | 85.50 |
| Add checks and certainty | 103 | 98 | 89.50 |

The full model beats adjacency with fixed line budgets in all
three folds, 32 vs 19, 25 vs 24 and 32.5 vs 22. Its edge over
text features alone is 3.33 in total. The large improvement over
adjacency can mostly be obtained without any reader confidence.
Ties are averaged. A hit is an output word absent from every
minimum lexical alignment with the reference. These are potential
reviews. An actual correction still needs an independent reason.
The [context trial](../70-context/README.md) shows why.

The first flags find 222 such words among 589. Adjacent words
contribute 65/525 against 64.69 expected on those rows. Separately,
181 of 667 uniquely located lexical confirmations are contradicted
on every optimum and 484 supported. Two are ambiguous. This is
the 540-row, 70-page three-fold development comparison, with
3,247 reference words. The historical Opus budget was different.

[Audit](qwen-audit.json) · [Ranking](qwen-ranking.json). Both
[local commands](README.md#replay) were run twice from the
same verified receipts. Each produced identical bytes. Compare
against these two files using the commands under the sealed Qwen
inputs paragraph of the README.
