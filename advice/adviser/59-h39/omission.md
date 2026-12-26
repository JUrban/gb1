# Is an optional visible ending a better predictive model?

26 December. Follow-up to [the single-outline result](edges.md),
before fitting a mixture. The most useful test of an optional
ending is whether it improves a prediction about new handwriting.
A visually unmarked component could be a genuine omitted ending,
a different way of writing it, noise, or a poor cutting. Do not
interpret a fitted mixing proportion as a rate of omission.

## Single-example experiment

Use the identical gallery, spellings, query-page exclusions and
pair balance as the first shared model. Predict a base or its
extension from a **single** new example without seeing any examples
of either form. The training observations are the other pairs.
Group weights give each pair equal influence and each side equal
weight within a pair.

Compare two models separately for s, n, e and r. Both start with
the same normal distribution of base shapes. Its center and diagonal
variance come only from the training bases. Every extension in
model one shifts that center by a fixed vector. In model two
some extensions instead use the base distribution unchanged.
Learn the shift and the second model's mixture weight separately
for each ending from other stems. Use the same variance for all
components. Give both spellings prior probability one half.

Use four measurements near the end of the outline: share of total
ink in the outer quarter, vertical span there relative to full
height, mean ink thickness there relative to whole-word mean, and
the mean number of vertical runs per column. Crop at intensity 80
as before. Compare with the corresponding left edge as a control.
Floor each variance at 0.0001. Initialize the shifted proportion at
0.75, take 50 expectation and maximization iterations, and keep it
between 0.05 and 0.95. Do not adjust thresholds after looking.

Primary outcome is balanced negative log probability of the true
spelling in natural units, averaged over spellings then pairs then
the four endings. Report the two models against the equal prior,
accuracy with half credit for ties and number of pairs where loss
falls. A useful optional model must reduce mean loss on the right
against both simpler predictions and beat the left control. Also
report calibration on controls differing only in direction. An
improvement in this corpus would justify testing the mechanism on
another corpus, without modifying any locked H39 arm.

## Result

**Reject this model for choosing a spelling.** Balanced right-edge
loss rose from 0.7437 for the fixed change to **0.7975** for the
optional change. Even assigning 0.5 to both forms scores 0.6931.
The optional model scored 0.7963 on the left. It misses all three
requirements. Loss increased on the right for every ending, even
though accuracy rose from 53.9% to 55.6% over the four endings.

| Ending | Pairs | Fixed loss | Optional loss | Optional accuracy | Pairs with lower loss |
|---|---:|---:|---:|---:|---:|
| s | 38 | .7380 | .7906 | 55.8% | 20 |
| n | 68 | .7214 | .7651 | 52.6% | 38 |
| e | 57 | .7107 | .7663 | 55.3% | 29 |
| r | 19 | .8047 | .8681 | 58.6% | 8 |

With the optional model, mean confidence exceeded accuracy by
6.1 points on the right and 7.6 on the left. The respective Brier
scores were .2608 and .2705 (equal priors .25). For r the right
edge actually beats .25 on this measure, but misses badly on the
registered log score, which penalizes confident errors heavily.

There is a specific limitation. For a bounding box of width W and
outer band of width K the ink share equals the relative mean
thickness times K/W. The diagonal variance model treats them as
independent. It can count the same evidence twice. Also the base and
extension share a variance estimated on the bases alone. These
restrictions make it unsafe to infer how often Bernays omits a
letter from these probabilities. The primary counts stay as run.

[Code](omission.py) · [Tests](test_omission.py) · [Full aggregates](omission.json)

The script checks the gallery images and pair counts against the first
study. Two runs matched.

```bash
python -B -m unittest -q test_omission
python -B omission.py "$EXPERT_GALLERY" | cmp omission.json -
```
