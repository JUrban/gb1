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
