# A bounded layout reply

The [geometry smoke test](results.md) lost manifest position 4 (development page 118) to the completion limit twice. Simply doubling the available tokens did not rescue it. Keep those replies missing in the first experiment.

Run a separate format trial on all four original prepared pages, with the same model, four views, 2,048-token ceiling and address validator. Narrow the response schema. Limit visual reasons and remarks to 160 characters, use at most four digits per page number, and limit array sizes to natural address counts, allowing up to two findings per row. Explicitly request one observation per distinct feature. Keep the same meanings of all fields. Reject repeated observations at the same address with identical payloads even when the explanation or confidence differs. Report any reply reaching an imposed prose limit. No repair, retries or application to the manuscript.

The test is **four usable replies** with no address failures, duplicates or capped prose, plus checking how many of the first three records retain their earlier findings, marks and order, ignoring wording and confidence. Even if usable, a changed finding requires review. This measures completeness of a data structure. It provides no reference for accuracy. All trial files stay in a fresh private directory. No change to the original study or the pipeline default.

## Result

**Three of four usable**, the same count as the original format. All four replies terminated within 2,048 tokens in one attempt. They passed the original address validator, with no duplicate observations. On page 53 one visual reason reached exactly the imposed 160-character limit, so its reply was withheld. That page had passed with the previous format. The prediction of four usable replies failed.

| Position | Development page | Generated tokens | Findings | Longest reason | Earlier structure retained |
|---|---:|---:|---:|---:|---|
| 1 | 30 | 55 | 0 | 0 | yes |
| 2 | 53 | 198 | 2 | 160 | no, withheld |
| 3 | 89 | 169 | 2 | 60 | yes |
| 4 | 118 | 294 | 4 | 50 | no previous reply |

For the withheld page I compared the cached response for diagnostics only. Of the original three, two had the same findings, marks, page number, continuation and order when confidence and prose were left out. No replies were applied. Keep both versions separate. Combining successes across formats would make four pages available for inspection, with no independent evidence of correctness.

To reproduce, use the four-page directory with its original three layout answers and the [pinned server](runtime.md). This creates a separate `bounded-layout` directory. Only replies passing all checks are placed under `answers`.

```bash
set -eu
umask 077
D=advice/adviser/44-local-qwen
(cd "$D" && python -B -m unittest -q test_bounded)
python -B "$D/layout_trial.py" --out "$RUN"
python -B "$D/layout_trial.py" --inspect --out "$RUN"
```
