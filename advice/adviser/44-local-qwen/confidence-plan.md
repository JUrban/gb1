# Can sign scores reject false matches?

[The single-pair trial](single-plan.md#results) got 101 correct when a match was offered but also accepted 42 without a match. Does the strength of the model's preference distinguish these groups? Compare a measured preference to a simple score fitted to the writer's images. This is a retrospective development experiment. Both sets of spellings have been studied already.

## Frozen design

* **Calibration.** Take the 128 groups in the [original matching task](gallery.md). For each of the two probes use both exemplars, making 256 matching and 256 nonmatching comparisons.
* **Evaluation.** Take the 48 triples in the [missing-match study](abstain.md). They have different spellings from the calibration groups. Use each intact probe with all three exemplars, making 144 matches and 288 nonmatches. Source pages can overlap across sets. Use the same present and absent alternatives as before.
* **Local Qwen4.** Use the [same vertical display](single.py) in both orientations. One image per prompt. Ask for a single constrained digit, 1 for the same word and 0 for different words. Greedy, no thinking, same Q5 and projector. Read the two first-token log probabilities and subtract log P(0) from log P(1). Average the two orientations. A synthetic arithmetic check showed both digits are returned by this local server. Request the top 20 alternatives. If exactly one digit is missing, use the lowest reported log probability as an upper bound for the missing digit and count censoring. Reject unusable responses. Store only digit scores, aggregate timings, hashes and the private key separately. Freeze all **1,888** decisions before scoring. The output limit is deliberately one token.
* **Writer features.** Fixed features are absolute log width ratio, cosine similarity of centred intensities resized to 32 by 32, and cosine similarity of OpenCV HOG descriptors (64 by 32, 16-pixel block, 8-pixel stride and cell, nine bins). Fit a standardised logistic regression with C=1 to the calibration labels. Fit another with those features and the Qwen score together. Estimate calibration scores for both models out of group, leaving out every eighth pair together by zero-based group index modulo eight. Refit on all calibration groups for evaluation.
* **Single decision rule.** For each of the three methods independently, set the support threshold on calibration data to the seventh highest nonmatch score and require strictly greater support. Thus at most six of 256 calibration nonmatches can pass, fewer on ties. In each evaluation comparison accept a candidate only if it alone passes. Report supports for genuine and false pairs, correct and wrong accepts when a match is present, and false accepts when absent. Primary method is **combined**. Predict fewer than 15 false accepts without a match but fewer than 100 correct accepts with one. Require at least 100 correct and at most seven wrong accepts when present and at most seven false accepts when absent before proposing another trial. No selection or claims about page reading on the basis of these familiar examples.

## Replication

Start with the same private gallery and [pinned server](runtime.md). This run uses Python 3.12, NumPy 2.5.5, Pillow 13.0.0 and scikit-learn 1.10.0. The regularisation default is alpha=1, equivalent to C=1. The host's OpenCV 5.1 build lacks `HOGDescriptor`. Use a separate OpenCV 4.12 folder for these tests and the scoring command only. Leave the environment used for preparing inputs and running the local reader unchanged.

```bash
set -eu
umask 077
D=advice/adviser/44-local-qwen
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
CV=$(mktemp -d)
uv pip install --target "$CV" --no-deps opencv-python-headless==4.12.0.88
(cd "$D" && PYTHONPATH="$CV" python -B -m unittest -q test_preference)
python -B "$D/sign_preference.py" prepare --out "$RUN"
python -B "$D/sign_preference.py" read --out "$RUN"
sha256sum "$RUN/preference/frozen.json" > "$RUN/preference.sha256"
PYTHONPATH="$CV" python -B "$D/sign_score.py" --out "$RUN"
sha256sum -c "$RUN/preference.sha256"
```

The scorer recreates the input sheets and request bodies and checks their digests, the identity labels and the spelling split. The support decision uses the unrounded threshold. Published thresholds are rounded to six decimal places.

## Results

[Aggregate counts](preference-counts.json) · [Reader](sign_preference.py) · [Scoring code](sign_score.py)

The combined method correctly accepted 84 of 144 with a true match offered and falsely accepted 10 of 144 without one. Both predictions held and **both application criteria failed** (required 100 or more correct and at most seven false accepts when absent). It made one wrong choice on the match-present trials. The other 59 there were 53 cases without support and six with competing support.

| Method | Calibration matches supported / 256 | Evaluation matches supported / 144 | Nonmatches supported / 288 | Correct accepts | Wrong accepts, present | Wrong accepts, absent |
|---|---:|---:|---:|---:|---:|---:|
| Qwen digit preference | 83 | 40 | 9 | 38 | 3 | 7 |
| Writer features | 69 | 48 | 9 | 45 | 2 | 7 |
| Combined | 153 | 90 | 12 | 84 | 1 | 10 |

All three methods supported six of 256 calibration nonmatches. The unit in the three support columns is a pair of signs. The three acceptance columns concern a choice between two exemplars with exactly one supported. The combination recovered many more correct matches than either input alone at the preassigned calibration rule. Its extra false accepts still argue against changing any reading automatically.

All 1,888 one-token calls finished in 967.8 seconds on the local R9700. The top 20 alternatives included both digits on every call, so there was no censoring. The scorer verified every rendered image and request digest and the split by spelling. The 144 evaluation spellings had already appeared in earlier tests. The result is a development comparison.
