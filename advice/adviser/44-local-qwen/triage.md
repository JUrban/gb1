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
