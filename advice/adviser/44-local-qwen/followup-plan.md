# Follow-up decision rule before local Qwen inference

Fix the whole-page text reader at [b5f16c4](https://github.com/JUrban/gb1/commit/b5f16c4), with settings and two slots in [090e5f3](https://github.com/JUrban/gb1/commit/090e5f3). A runtime fix, if necessary, must be reported. No prompt tuning on the four-page scores. Keep the primary analysis separate from secondary checks.

## Independent comparison if the text pilot succeeds

Run only if the page arm's strict text saves at least eight errors against the initial 76 and improves at least two of the four familiar pages, per [plan](plan.md). Use **all 22 pages of fold 1** of `a1_lmb`, which has no overlap with the four pages or the six reserved leaves. This historical development comparison starts at 303 word errors on 165 lines and 1,078 tokens. Never show the reference, other readers' answers, or training examples. Freeze all page answers before scoring. Do not select any of the page, group, extra optical, or image arms on their dev ranking. Use the original **page** arm. Predict at least 30 net errors saved and more pages improved than worsened. Report paired 95% percentile intervals by resampling 22 pages with replacement 10,000 times, seed 4441, as a diagnostic only. Pages in one passage may be dependent.

## Can short answers make a useful reader?

Independently on the same four familiar pages, send the same whole page and target groups, but constrain each decision to an identifier for the first reading or one of the displayed alternatives of that row. No writing out sentences. Add no examples or other readings. Measure the error floor of a perfect whole-row selector. Compute that floor only after freezing the choices. Report selection errors, compute time, formula edits, and output tokens. Expect **fewer than eight errors saved** relative to first and **at least 50% fewer generated tokens** than ordinary page correction. Count actual emitted text tokens across complete runs. Do not substitute cheaper choices for answers in the primary trial. This is a separate speed and quality test.

## Commands for replay

Run the [four-page pilot](README.md) first. Use the same private run folder and server. The secondary selector writes identifiers to `select/pages` and expands them under `select/answers` for scoring only. It never writes an edited edition or fabricates declarations about the evidence.

```bash
set -eu
umask 077
D=advice/adviser/44-local-qwen
(cd "$D" && python -B -m unittest -q test_score test_ink test_followup)
python "$D/select_row.py" --out "$RUN"
sha256sum "$RUN"/select/answers/p*.json > "$RUN/select.sha256"
python "$D/select_score.py" --out "$RUN"
sha256sum -c "$RUN/select.sha256"
```

If and only if the pilot qualifies, run

```bash
python "$D/fold1.py" prepare --data "$DATA" --out "$RUN"
python pipeline.py local text --out "$RUN/fold1" --jobs 2
sha256sum "$RUN"/fold1/passes/text/answers/p*.json > "$RUN/fold1.sha256"
python "$D/fold1.py" evaluate --data "$DATA" --out "$RUN"
sha256sum -c "$RUN/fold1.sha256"
```

Preparation checks the qualification rule and split. Source files contain references, so it projects to optical readings, first reading and alternatives only. The reader gets the resulting page files. Evaluation checks all 22 answer hashes and the historical coverage and error count.
