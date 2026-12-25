# Do the candidates identify which Qwen corrections need review?

Use only the four familiar development pages of the [CPU likelihood
pilot](gguf-plan.md). The aggregate errors and the 42-error best-in-beam
limit are already known. This is a new analysis of frozen readings. Fit
no weights, choose no thresholds from the data and make no new calls.
Keep all target notebooks and other experiments out of it.

## First objective

For each of the 87 lines consider the [2,048-token strict text](budget.md)
with the existing spacing guard. Score its distance in word edits from
every candidate on that line. Estimate expected edits by softmax
weighting with the unmodified recogniser scores. Also try the fixed
combined scores from the previous trial, retaining its rounding rules.
The sums are measures of disagreement. They need no teacher, calibrated
probabilities or direct access to imagery.

Select the **18 largest** expected distances in each condition. Compare
with picking the 18 longest strict lines by token count and the 18 lines
with the largest unweighted distance between first and strict. Break
ties by ascending page then physical row number. Include all 87 before
looking at the keys. Never replace an unscored selection. For each
condition count the number with keys, tokens and errors in those rows,
rows with any error, rows helped and harmed relative to first, and
gross new errors. Give error share alongside reference-token share.
The cost unit is a row. A long row can take longer to inspect.

I predict that the original beam will catch at least twice as many new
errors as choosing by length. To pursue it in a separate review trial
require at least three more gross new errors located than **each** of
the two simple baselines, with at least twelve scored rows in all
three lists. Report the combined-score arm regardless. Do not select
the winner after inspection.

## Secondary checks

* Compare the first line and the highest combined score with the
  minimum expected word edit distance **among the existing candidates**
  under each weighting. Resolve exact ties by original beam order.
  Report changes, error counts and row outcomes. I expect at most a
  two-error benefit over first. Do not turn this into a new reader.
* How many strict outputs are absent from the beam? Among those, how
  often does strict beat even its best member on the reference, and
  by how much? Measure the error floor for the union. Retain all
  unmarked lines and formula placeholders. The reference minimum is
  a diagnostic unavailable to the reader.

Freeze the selections and indices privately before opening the same
61 clean keys. Check the original 420-token, 76/79/66/42 totals. Show
no passages, word positions or per-row results in Git. These results
cannot establish performance on either later notebook.

## Results on the frozen 87 rows

[Selector and evaluator](risk.py) · [Counts](risk-counts.json) · [Synthetic checks](test_risk.py)

The beam identified two of the four new errors. Picking the largest
changes from first caught all four. That rule also captured ten of
the fourteen gross improvements. Reverting its selection blindly
would cost six errors. The test did not qualify for expansion. The
directional prediction held (two versus one for length), but the
beam failed both the margin and coverage conditions. We do not know
the outcome for the selected rows without keys.

| Priority for 18 reviews | Scored | Tokens / 420 | Strict errors / 66 | Rows with error | Helped / harmed | Gross saved / added |
|---|---:|---:|---:|---:|---:|---:|
| A1 expected edits | 10 | 90 (21%) | 25 (38%) | 9 | 6 / 2 | 8 / 2 |
| Combined expected edits | 10 | 96 (23%) | 29 (44%) | 9 | 2 / 3 | 2 / 3 |
| Length | 11 | 132 (31%) | 27 (41%) | 8 | 4 / 1 | 4 / 1 |
| Change from first | 14 | 117 (28%) | 29 (44%) | 11 | 8 / 4 | 10 / 4 |

Minimum expected edit distance with the optical beam saved one error
(75 versus 76), helping two scored rows and harming one. It changed
8/87 selections, five scored. With the transferred weights it cost
two errors (81 versus 79), helping three and harming four. It changed
16/87 selections, eight scored. Both alternatives trail strict at 66.

Only **7/87** strict lines were outside the beam. Six had a key. On
one, strict beat even the best candidate, lowering the attainable
minimum from 42 to 41 errors. A perfect chooser restricted to the
beam still has considerable room to improve on strict. This
comparison says nothing about whether the model saw the matching
candidate among the eight distinct alternatives actually displayed.

```bash
umask 077
D=advice/adviser/44-local-qwen
(cd "$D" && python -B -m unittest -q test_risk)
sha256sum --quiet -c "$RUN/budget.sha256"
python -B "$D/risk.py" freeze --pilot "$RUN" --rank "$RANK" --data "$DATA" --out "$RISK"
sha256sum "$RISK/selected.json" > "$RISK/answers.sha256"
python -B "$D/risk.py" score --pilot "$RUN" --rank "$RANK" --data "$DATA" --out "$RISK"
```
