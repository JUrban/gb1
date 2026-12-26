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
