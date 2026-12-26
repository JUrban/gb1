# Which endings can be inferred from one outline?

**For Alice, 26 December.** In the [registered test](production.md)
the simple model cleared both thresholds for **n** and **r**.
It failed for **s** and **e**. The strong result for s in
[41](../41-endings/README.md) was a relative judgment between two
examples. A new measurement here asks which of two spellings could
have produced one outline, even when neither has been seen in
training. The features and source crops also differ between tests.

| Extra letter | Spelling pairs | Examples | Right edge | Left control | Right with base examples | Pairs with base |
|---|---:|---:|---:|---:|---:|---:|
| s | 38 | 181 | 48.7% | 58.3% | 49.0% | 28 |
| n | 68 | 314 | 60.5% | 49.6% | 64.1% | 41 |
| e | 57 | 251 | 44.7% | 51.9% | 45.6% | 31 |
| r | 19 | 83 | 59.2% | 52.9% | 66.3% | 13 |

Each spelling counts equally within its pair, then each pair
counts equally. Every query excludes its whole page and both
spellings from the shared model. Related forms may remain.
For the last two columns, examples of the base on other pages
supply a starting profile. We add the mean change learned from
other pairs. The sets differ, so use the next table to compare
predicted with actual examples.

| Extra letter | Common pairs | Queries | Right edge with predicted extension | Right edge with real examples of both |
|---|---:|---:|---:|---:|
| s | 12 | 80 | 51.7% | 71.9% |
| n | 25 | 171 | 63.2% | 58.2% |
| e | 15 | 96 | 48.9% | 46.4% |
| r | 5 | 34 | 72.5% | 92.5% |

The tendency to write s may depend on the particular word. Another
possibility is that the automatic cuttings leave too much adjacent
ink at the end. Nothing here establishes a Gabelsberger rule. The
r comparison has only five eligible pairs with both examples. This
is a development result on the 1929/30 expert-labelled gallery.
Do not infer correctness on 1927 disagreements from it.

[Code](production.py) · [Tests](test_production.py) ·
[All counts, ties and input hashes](edges.json)

Trim at intensity greater than 80 on the light-ink gallery. Average
the complete grayscale bounding box onto 20 columns and 12 rows and
compare either eight outer columns by mean squared error. The two
class profiles give equal weight to all eligible stems. The models
require two other pairs. The base-only and real-example tests also
exclude the query page from their examples. Keep only pairs with
a score for both forms in each comparison. The four suffix panels
can share words. Two local runs gave identical counts.

```bash
python -B -m unittest -q test_production
python -B production.py "$EXPERT_GALLERY" | cmp edges.json -
```
