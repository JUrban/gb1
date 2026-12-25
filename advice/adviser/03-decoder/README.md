# Experiments for JUrban/gb1 at caf4b95

The report is in Bernays-third-review.md. All patches are optional. The public reproduction and the first diagnostic below need no project edits. The six test pages are excluded. The code targets Python 3.10+ and the settings at this commit.

## Reproduce the public counts

Run from the unmodified repository root. Set KIT to the absolute path of this extracted directory.

```bash
KIT=/path/to/gb1-third
python "$KIT/profile_folds.py" . > /tmp/gb1-public-profile.json
diff -u "$KIT/profile.json" /tmp/gb1-public-profile.json
python "$KIT/test_kit.py" .
```

The profile uses public TeX, alignment and configuration files. Tests need Git and NumPy. They apply patches to temporary copies and exercise the real decoder. The model, pool and LLM parts are fixtures. See tests.txt for my output. On another revision first reconcile alignment, fold and code changes.

## First check on the worker's machine

Use original, blind, unreranked page files, generated using the fold models. No GPU or new decoding is needed. From /project run

```bash
P=rocm-venv/bin/python
"$P" "$KIT/profile_folds.py" . --readings data/cv/a1_lmb --folds 0 > /tmp/a1-repeat-f0.json
```

Omit --folds 0 when all five sets of page files are ready. See blind_donor_diagnostic in the output. The other tables always refer to the public splits. The diagnostic requires the page file's blind flag, held-out page list and unmodified 1-best vs n-best agreement.

* unseen_first_hit, unseen_other_top20_hit and unseen_missed_by_20 partition the zero bucket. Alignment uses the same SequenceMatcher rule as buckets.py separately on each hypothesis. This is an optimistic per-token union.
* outside_own_20_found_in_chunk_first counts missed tokens for which another line's first prediction contains the spelling. The best20 variant searches all 20 on those other lines. The on_page variants narrow the search to this page. The in_own_20 fields cover reranking opportunities. Missing count keys mean zero. These counters overlap.
* No other line's label, type or alignment quality enters the donor index. Spelling membership can occur by accident. A source may be unrelated to the target or in the wrong position. Also, the original blind reads use the preceding decoded context, so one line's guess can echo in another. Rerun candidate sources with independent sentence starts to check this. Never use these retrospective counts as inference features.
* original_tokens reproduces the cv.py targets. The frequency analysis uses corrected text, as in buckets.py. letters counts alphabetic tokens, not characters. novel_near_earlier uses page and line ID order. A donor may have attached punctuation. novel_near_clean restricts to non-approximate donor lines. dev_mix_miss_pct applies the rounded dev miss rates within four frequency buckets. It illustrates a change in token recall.

## Replay the official scoring path and run controlled decoder experiments

Use an isolated experiment copy with the project's usual /project paths and its existing data and models. The deployed scripts hardcode /project. Do not mix arm readings created with different decoder code in cv.py compare. The two script patches work independently. The third patch changes the decoder source hash even though defaults are preserved.

```bash
git apply --check "$KIT/cv-parity.patch" "$KIT/ctc-powers.patch" "$KIT/rescore-coverage.patch"
git apply "$KIT/cv-parity.patch" "$KIT/ctc-powers.patch" "$KIT/rescore-coverage.patch"

"$P" scripts/cv_tune.py a1 --lm adapted --folds 0 --out /tmp/gb1-replay0.json
"$P" "$KIT/check_replay.py" . data/cv/a1_lmb /tmp/gb1-replay0.json --folds 0
```

Expect 186 lines and 1,076 tokens on fold 0, with 327 errors if reproducing the notebook. The parity patch carries every segmented row through the blind decoder, uses raw normalized references and passes the model's target scheme to workers even on cache hits. A separate .full-v1.pkl cache fingerprints checkpoint, code, images and row annotations. Delete only the experiment cache if the inference environment changes. Use trusted local caches. If baseline predictions disagree, inspect the reported lines, inference device, runtime, checkpoint and LM before interpreting differences. The checker also accepts old tune output for diagnosis. Older files lack the explicit ref field, so it can only compare hypotheses, lengths and errors on them.

When five folds are ready, compare these fixed conditions. Keep the beam, language scores, length reward and lexicon the same throughout.

```bash
"$P" scripts/cv_tune.py a1 --lm adapted \
  --set sequence='{"temp":1,"outer_power":0.5,"gate_temp":0.5}' \
  --set unscaled='{"temp":1,"outer_power":1,"gate_temp":0.5}' \
  --set gate_only_change='{"temp":0.5,"gate_temp":1}' \
  --set frame06='{"temp":0.6}' \
  --out /tmp/gb1-powers.json
"$P" "$KIT/check_replay.py" . data/cv/a1_lmb /tmp/gb1-powers.json
```

The current config runs automatically. Every condition's token and character distances are checked against the stored references. The checker reports paired differences against config by fold, plus a descriptive percentile interval resampling whole predefined page groups 10,000 times. At five folds there are 25 groups. One fold gives only five. These intervals condition on fixed readings and models. They do not account for training randomness, search over variants or hyperparameter selection. Choose any tuned settings on the other folds and retain a final independent test. Changing decoder scores requires a fresh calibration and reranking fit.

## Check LLM coverage independently

```bash
"$P" scripts/cv_rescore.py a1_lmb_rs --folds 0
# After all five folds have complete LLM scores
"$P" scripts/cv_rescore.py a1_lmb_rs
```

The coverage patch requires blind page files, all requested folds, expected line/token counts, unique line IDs, the LLM scores of every multi-candidate scored row and at least two groups. Use pre-reranking files. For a single choice no LLM score is needed. It retains the upstream line bootstrap and grid. The nested choice includes no reranking. The printed best nonzero pair is exploratory.
