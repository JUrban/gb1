# Which optical alternatives belong in a Qwen request?

## Plan before AMD training or any recognition on these folds

I want to retain neighbouring rows as context without inviting
Qwen to complete the proof from spurious alternatives elsewhere
on the page. A [page versus group test](../44-local-qwen/results.md)
removed both the neighbouring text and its alternatives. This
comparison keeps the page, its order, every optical first reading
and every target's evidence the same. Change only how much evidence
the reader sees about the **other** rows. The [continuation test](../44-local-qwen/next-plan.md)
asked a separate question.

### Eligible inputs

Conditional on [the timing check and two completed fits](README.md),
use every proposed row on all 38 fold 3 and 4 development pages,
including rows with no expert transcription. The only reader input
is a blind optical projection for a page omitted from that fit.
Keep folds and models separate. No reference, confidence estimate,
other reader output, page category, correction or second notebook
in the inputs. The folds use some of each other's pages for training.
Use the predeclared **35 pages excluding pilot pages 30, 53 and
118** for the main contrast, and show all 38 and the pilot overlap
separately. This remains development work. None of the six reserved
pages qualify.

### Conditions

Use Qwen4 Q5 on the R9700 with the existing German 1929/30 text
instructions, strict edits, spacing guard, five eligible rows or
the remainder per group, seed 4441, temperature zero, 2,048
reasoning tokens and the same two slots. Keep every page in both
conditions.

* **Full** uses the blind page, including greedy text, first and
  up to eight distinct alternatives for every readable row.
* **First neighbours** keeps those blocks verbatim on the requested
  rows. Show just the numbered row and first reading everywhere
  else, including formula rows. Preserve unread row notices.
  Do not simplify the system instruction or any target.

Verify the same requested rows, values, schema and non-text settings
on each pair. Prepare both sets before generation. Count tokens
with the actual template, including room for the length retry.
Do not truncate a packet to make it fit. Schedule each page's two
conditions consecutively in physical order within fold, flipping
which condition goes first by page index. Use separate caches even
for any identical bodies. One retry at 4,096 answer tokens on length
only. A failed group retains the optical reading. Stop on transport
or integrity errors. Seal and replay before scoring. No adaptive
choice of context, budget or checkpoint.

### Decision

I expect first neighbours to cut prompt usage and stay within
two word errors of full, while improving on the optical reading.
Require all of the following before a further efficiency trial.

* At least 30% fewer prompt tokens than full, including retries.
* No increase over 5% in generated tokens and zero fallback groups.
* At most two extra strict word errors over full on the 35 pages,
  at most three extra within either fold's share of that panel
  and at least ten fewer than the optical baseline on the 35.

Use integer totals before rounding. Resource criteria cover all 38
pages. Report per-request timings and whole-run wall time. This
interleaved design cannot give an isolated wall time for either arm.

Use the original nonempty, non-approximate hand references at
the same physical rows, as stored in the 1929/30 source projection.
Use only those reference fields, without running a recogniser again
or using stored predictions. Score word edits within rows by the
[existing rule](../44-local-qwen/score.py), including untargeted
scored rows at their unchanged first reading. Report gross gains
and harms, formula edits, affected pages, failures and scored
coverage. Give the paired page bootstrap interval for the main
contrast using 10,000 draws and seed 4441. Treat it as descriptive.
This analysis cannot establish a change in missing-region coverage.
Do not use the outcome for the two private notebook comparisons.

## Building the paired requests

[Preparer](neighbours.py) · [Synthetic checks](test_neighbours.py)

Start from a completed blind fold with its separate seal digest.
Check settings and preserve the trained weight and training receipt
digests. The preparer reads the projection only. It rejects even a
single extra row field, any score on a beam entry or a non-printing
character. Both prompts have to pass the same parser. Check
the targets and the non-prompt parameters before hashing each
initial request and possible retry. Alternate the first condition
by page, beginning with full on the lowest page in each fold.

The tests cover all 882 addresses using artificial optical rows and
check unread rows, formula context, intact target alternatives,
wrong folds, modified pages and accidental reference fields. The
artificial page lengths do not stand for manuscript line counts.

```bash
(cd "$V" && python -B -m unittest -q test_neighbours test_fold_read)
python -B "$V/neighbours.py" "$k" --source "$BLIND" --pin "$SEAL_SHA256" --plan "$PLAN"
python -B "$V/neighbours.py" "$k" --source "$BLIND" --pin "$SEAL_SHA256" --plan "$PLAN" --verify
```

## Paired reading and replay

[Local reader](neighbour_read.py) · [Synthetic checks](test_neighbour_read.py)

Measure the retry bodies with the live server's text tokenizer,
leaving 6,144 tokens per slot. The two workers take their next
page and condition from the same ordered list, so completion
order is free. Group requests within a page run in sequence.
Use a new private destination for an uninterrupted timing.
Verify every page, response, failure marker, input digest and
roster, then hash the completed seal separately. Replay must
succeed with the server unavailable. A failed or altered record
does not permit another live call in the same folder.

The synthetic run forces four first-attempt cutoffs across two
arms, then checks valid, invalid-schema and repeated length
outcomes. It also checks a pre-existing directory, a changed
failure record, a changed plan and the slot boundary.

```bash
(cd "$V" && python -B -m unittest -q test_neighbour_read test_neighbours test_fold_read)
args=("$k" --source "$BLIND" --pin "$SEAL_SHA256" --saved "$PLAN" --sizes "$SIZES")
python -B "$V/neighbour_read.py" size "${args[@]}"
python -B "$V/neighbour_read.py" read "${args[@]}" --out "$OUT"
sha256sum "$OUT/sealed.json" > "$OUT/answers.sha256"
python -B "$V/neighbour_read.py" replay "${args[@]}" --out "$OUT"
sha256sum --quiet -c "$OUT/answers.sha256"
```

## Score only after both folds

[Scorer](neighbour_eval.py) · [Checks](test_neighbour_eval.py)

Check each optical and Qwen seal against the first entry in its
own `answers.sha256`. Reconstruct the paired requests and replay
both folds before opening a scoring page. Each reference page
must have the same detector IDs in order. Select nonempty hand
text without the approximate flag. Keep the two 35-page subsets
of 23 and 12 pages and the three overlap pages distinct.
Errors named `first` refer to strict Qwen with first neighbours.
The unchanged recogniser is named `optical`. Time summaries use
only attempts with recorded durations. The token totals also
charge failed attempts. Blank or untargeted rows still contribute
their optical reading wherever scored.

The boundary checks include equality at all three budget and error
limits and rejection one unit over each. A local integration test
used 38 synthetic pages and 882 artificial rows, two conditions
and a forced length retry on every group. The resulting 760 fake
attempts gave exactly the expected word costs on all rows, including
the 76 untargeted rows. Changing one reply in the second fold then
blocked scoring before any reference opened. No server or real
reference was used for this test.

```bash
(cd "$V" && python -B -m unittest -q test_neighbour_eval test_neighbour_read test_neighbours)
python -B "$V/neighbour_eval.py" --data "$DATA" \
    --fold3 "$BLIND3" "$PLAN3" "$SIZES3" "$OUT3" \
    --fold4 "$BLIND4" "$PLAN4" "$SIZES4" "$OUT4"
```
