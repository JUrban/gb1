# Follow-up for JUrban/gb1 at abd54f1

Start with **Review.md**. This kit is self-contained apart from the repository and Python dependencies. Use Python 3.12 with NumPy, SciPy and Pillow. Tested with Python 3.12.14, NumPy 2.3.5, SciPy 1.17.0 and Pillow 13.0.0. No GPU or checkpoint is required. The scripts do not change the checkout.

## Public reproduction

From this directory, with the [repository](https://github.com/JUrban/gb1/tree/abd54f16949d03bddfe88a4e4370568ccb0d0325) next to it, run the following. Substitute the absolute source directory for ../gb1 as needed.

```bash
export OPENBLAS_NUM_THREADS=2
python -m unittest -v test_pairs
python match.py ../gb1 > my-results.json
python foldcheck.py ../gb1 > my-foldcheck.json
```

Compare with `results.json` and `foldcheck.json`. Numerical ties can vary across platforms. `sheets.py` reproduces the contact-sheet cell order, excludes all standard development and test observations from the measured sample and extracts the same descriptors as the first report. The sheets were curated from the full edition. Training for the matched comparison uses only crops from outside the evaluation block.

* `base` counts first choices from nearest example per spelling. `in_ten` is the maximum achievable on the fixed list. Unsupported queries count as misses.
* `fixed3` uses equal weights for all three views on that list. `global` learns six coefficients from whole-image distances. `regional` adds 48 distances for eight spatial regions. `pair` adds the absolute differences in log height spread, log width spread and vertical centroid. It fits conditional logit with a ridge penalty of 30, using actual distractors. Candidate identity is never an input score.
* `unseen_for_fit` is a transfer diagnostic. Within each outer page split, the sorted spelling list is partitioned into five interleaved groups. Each group is evaluated under a model fitted without any pair involving that group. The query spelling determines its evaluation group. The off-block gallery retains all spellings, and candidates are unchanged. This score measures transfer, not recognition with no exemplars.
* `ridge` uses a one-hot kernel ridge model. `agree` keeps the nearest result unless both the pair and ridge models support a common choice. `other_wrong` counts changes from one wrong spelling to another.
* `one_two` and `three_plus` measure the number of examples of the true spelling available in the gallery, ignoring the query block. `bare_queries` keeps unpunctuated queries. The gallery is unchanged.

## Using the comparison model on local images

`ink_pairs.py` takes grayscale crops with **bright ink on black** as in gb1's word bank. The crop adapter retains the native width and 96-pixel line height. Use the same convention for the gallery and queries. This adapter is tested on synthetic arrays. The worker's original files were unavailable. Refit within each fold. The exact feature fitting code is in `match.py`.

```python
import numpy as np
from ink_pairs import compare, describe_ink, fit_ranker

# Each item in fit_slots gives a predicted query crop, K selected exemplar crops
# in proposal order, and K boolean matches to the aligned reference spelling.
# Use the same K distinct labels on every training row, one exemplar per label.
# Build the shortlists before attaching the references.
def differences(crop, examples):
    return compare(describe_ink(crop), [describe_ink(e) for e in examples])

X = np.stack([differences(q, gallery) for q, gallery, truth in fit_slots])
Y = np.stack([truth for q, gallery, truth in fit_slots])
w = fit_ranker(X, Y)
scores = differences(new_crop, new_examples) @ w
order = np.argsort(-scores)
```

The example shows the interface. Supply your own iterables and crop arrays. Missing descriptors must be handled separately. Scores are relative. They do not measure whether any candidate is correct. The conditional ranker omits all-negative rows during fitting. Keep these rows for the separate decision model described in the review. Cache gallery descriptors and call compare per query to bound memory.

## Checking a private fold lexicon

Set `ALL_HELD` to the complete comma-separated list excluded from this particular fold, including standard held-out pages if applicable. `FOLD_LM` names the corresponding LM directory.

```bash
python foldcheck.py ../gb1 --heldout "$ALL_HELD" --lexicon "$FOLD_LM/lexicon.json"
```

The script parses the source TeX with the checkout's code. A stale b2930 source tag causes exit status 1. Review the other sources for a word before removing it. `missing_b2930` is informational. A clean check does not verify the contents of any saved LM, model ancestry, alignment, calibration or truecasing. The public output simulates reusing standard training tags in five illustrative holdouts. It says nothing about which files were actually used on the project machine.
