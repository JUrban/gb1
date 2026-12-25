# Where should a limited Qwen inference budget go?

Generating a long answer for each five-row request is expensive.
Can a rule that sees only the prepared first readings and alternatives
preserve most of the measured savings with two thirds of the calls?
Test this retrospectively on the existing four-page
[budget arm](budget.md) and sixteen-page [continuation arms](next.md).
The full-reader totals and the aggregate [visibility study](visibility.md)
are known. Freeze the group rankings before attaching answer files,
request counters or keys. No notebook data, tuning or fresh GPU calls.

## Fixed policy

Use the original requests in order, within page, with at most five
targets. For each target compute the mean word edit distance from
first to the other displayed readings after removing tokens that
contain no letters or digits. Preserve spelling and case, split on
whitespace and remove duplicate **display strings before filtering**.
With no alternative the score is zero. Sum the row means for a
group. Ties go to the lower page number, then earlier group. Keep
the top two thirds of all groups in that panel, rounding up. A
selected group gets the existing strict reading including the narrow
punctuation guard. An omitted group gets the unchanged first reading.
No regrouping, shorter prompts or per-row switching. Select identically
for both continuations. Compare with ranking by total word count of
the first readings using the same filtering and tie rule.

Report counts of selected groups, affected rows, coverage of the
original key, net and gross gains, prompt and generated tokens and
summed request times. Include the expected savings under a uniform
sample of the same number of groups without replacement. Give the
exact fraction of such samples with at least the observed savings,
conditioning on these frozen outcomes. A descriptive comparison on
familiar development data cannot establish a prospective speedup.
Changing the set of calls can change prefix reuse and the answers.

I expect disagreement to recover at least three quarters of net
savings on the pilot but less on the larger panel. To justify a new
GPU test require at least three quarters in every arm, at least
20% fewer generated tokens in each, and a gain of at least two
errors over the length rule on the pilot and real continuation
separately. The distant arm is a correlated control. Do not select
an alternative policy after looking at its errors.

[Planner](triage.py) · [Synthetic checks](test_triage.py).
The blind run froze both rankings on 17 and 48 groups respectively.
The fixed quotas are 12 and 32. The planner accesses only the
allowlisted page text files. Start with a new private directory.

```bash
umask 077
D=advice/adviser/44-local-qwen
(cd "$D" && python -B -m unittest -q test_triage)
python -B "$D/triage.py" --pilot "$RUN/b2048/passes/text/pages" \
    --continuation "$NEXT/near/passes/text/pages" --out "$TRIAGE/plan.json"
sha256sum "$TRIAGE/plan.json" > "$TRIAGE/plan.sha256"
```

## The cheaper rule misses the adoption threshold

[Offline evaluation](triage_eval.py) · [Counts including costs](triage-counts.json)
· [Subset tests](test_triage_eval.py)

Ranking by disagreement saved about a quarter of generated tokens.
It matched full correction on the pilot and cost one extra error with
the real continuation. With distant context it cost seven. It also
lost to the simple length rule on the pilot, failing the other
accuracy condition. **Keep the full reader.** The notebook transfer
uses every planned call.

| Panel and rule | Calls | Scored targets | Gross gains / losses | Total errors | Generated tokens | Uniform fraction at least as good |
|---|---:|---:|---:|---:|---:|---:|
| Pilot, full | 17 | 56 | 14 / 4 | 66 | 27,605 | — |
| Disagreement | 12 | 44 | 13 / 3 | 66 | 20,270 | 12.90% |
| Length | 12 | 43 | 14 / 2 | 64 | 22,094 | 0.57% |
| Real next page, full | 48 | 81 | 17 / 4 | 188 | 92,281 | — |
| Disagreement | 32 | 58 | 15 / 3 | 189 | 69,891 | 8.56% |
| Length | 32 | 60 | 13 / 3 | 191 | 66,799 | 35.82% |
| Distant page, full | 48 | 81 | 23 / 6 | 184 | 100,855 | — |
| Disagreement | 32 | 58 | 14 / 4 | 191 | 71,913 | 75.59% |
| Length | 32 | 60 | 14 / 6 | 193 | 71,622 | 92.14% |

The error totals always cover 61 rows with 420 reference tokens on
the pilot and 97 with 545 on each continuation. The first readings
made 76 and 201 errors respectively. A skipped group keeps those
readings. Scored targets count only selected rows with an eligible
key. Gross gains and losses count errors.

The uniform means are 7.06, 8.67 and 11.33 errors saved. The exact
comparison counts 6,188 subsets on the pilot and 2,254,848,913,647
on each continuation arm. For each new group, add the counts of
subsets one smaller, shifting their savings by that group's signed
gain. The upper tail includes ties. Independent enumeration agrees
on all signed sequences of length up to five over three distinct
values and all feasible sample sizes. The fractions describe random
subsets of these specific frozen calls. They do not measure the
uncertainty of generalizing to another page.

After freezing the plan, reproduce the results with no active server.

```bash
sha256sum -c "$TRIAGE/plan.sha256"
(cd "$D" && python -B -m unittest -q test_triage_eval)
python -B "$D/triage_eval.py" --packet "$TRIAGE" --pilot "$RUN" --later "$NEXT" \
    --data "$DATA" > "$TRIAGE/score.log"
sed -n '/^{$/,$p' "$TRIAGE/score.log" | diff -u "$D/triage-counts.json" -
```

The timing and token counts reuse the private historical request
records. A new inference run will have different timings. This
analysis does not alter answers or create a new transcription.
