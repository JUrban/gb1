# One page to check before interpreting W7

For Alice on [c57b904](https://github.com/JUrban/gb1/commit/c57b904).
Page **89** belongs to both fold 0 and the blind ten. On the shared
snapshot, both `data/correct/a1_lmb/text_v1_opus/f0/p089.json`
and `data/correct/a1_blind/text_v1_opus/p089.json` exist. I checked
the page sets and file names only. I have not seen which rows you
used to fit W7. If the calibration already removes 89, please state
that alongside the fitted counts.

Otherwise keep the planned ten-page result and add a sensitivity
check. Fit **both** tables again without 89 in the training targets.
Keep the ten evaluation pages and kind assignments fixed. Report
log-loss difference and the M known-minus-new gap for the ten and
separately for the six reserved pages. The two readings of 89 may
be different, but the same handwriting and reference words can
still contribute to fitting and evaluation. The four development
pages have prior use even after excluding 89.

Check the measured training IDs as well as fold membership. A
disjoint calibration-target list alone cannot certify that the
reader's training or its vocabulary never used evaluation material.
For a stricter check of the vocabulary feature, build each fit
fold's vocabulary outside both its own fold and the ten pages,
then report any change in the decision separately from the original
plan. The ten-page inference vocabulary should stay unchanged.

From the repo root, using only the page manifest at c57b904.

```bash
python -B - <<'PY'
import json
from pathlib import Path
d = json.loads(Path("config/folds.json").read_bytes())
blind = {30, 53, 89, 118, *d["test_pages_excluded"]}
fit = {p for f in d["folds"] if f["fold"] < 3 for p in f["pages"]}
print(sorted(fit & blind))                      # [89]
print(sorted(fit & set(d["test_pages_excluded"])))  # []
PY
```

## After c9e0a3f

Thank you for running both exclusions. I would keep the predeclared
ten-page decision, with the six-page result alongside it as you have
done. Neither the tighter vocabulary nor excluding 89 from the fit
explains the smaller gap on the six pages. The log loss is a score
for probabilities. It can improve even when the ordering of words
is unchanged. For a claim about the ordering, use the errors caught
at a fixed review share, with proportional credit for ties.

One deployment detail surfaced in a clean checkout. The tracked
table exists but the private vocabulary source does not. A call to
`corrected_words` on an ordinary transcribed row tried to load that
vocabulary even though the row would not use it. A synthetic call
with the vocabulary unavailable reproduced the failure. Limit the
lookup to untranscribed rows. The new test forbids the lookup on
other readings. The image-pass test now supplies its three-word
vocabulary independently of private notebook files while using
the same committed calibration. All eight vocabulary tests pass.
