# Give the evidence before the final reading

26 December. The [confirmation audit](checks.md) found many
explicit confirmations of wrong words. In the pilot every reply
wrote the answer before the checks. Try delaying that commitment.
This measures the effect of output order on the same local Qwen4
reader. It does not imply anything about the order of hidden thought.

## Conditions fixed before generation

* Repeat the original image requests from the twelve-page pilot.
* In the **evidence** condition transpose just the two row fields
  in the response schema, in both properties and required names.
  Give checks before final. Change no text, model, image, gallery,
  reasoning budget, validation or fallback. Verify the actual field
  order in the cached responses. If the order has no effect on the
  emitted format, report that failure of the manipulation.
* Only if the [search threshold](ink_search.md) is met, share the
  fresh repeat with two further conditions using the original field
  order. Supply the precomputed matched and shifted example grids,
  each with its own synchronized labels. This changes neither the
  repeat nor the evidence input. Use no score or key to choose which
  individual requests to change.

For all 73 requests use one local client and rotate through every
permutation of the conditions, with frequencies differing by at most
one. Replay all conditions offline before scoring. Each failed
request retains the strict reading. Require counts to reconcile with
the pilot. Keep separate caches, seals and reader identities.

Primary comparison is evidence versus fresh repeat, by word errors
on the same 146 rows and 743 words. Count improved, worsened and
spoiled exact rows, lexical recoveries among the same 66 missing
occurrences, and confirmations contradicted under all minimum edit
alignments. Include uncertain and unlocatable checks. Compare fresh
repeat with the original pilot to show residual variation.

If the grid test runs, report matched versus both shifted and repeat
on the same full set. Measure recovery and harm even on rows with
no missing terms. No per-page selection or changes to primary scores.

The [replacement grid](ink_search.md) failed the overall coverage
requirement. Use exactly two arms, 146 requests in all, for the
order comparison. A simulated reader that respects the response
schema and returns unchanged text passed all 146 requests,
offline replay, 212 order checks per arm and score reconciliation.

## Result on 26 December

**Keep the original default.** Asking for evidence first saved two
substitutions against a fresh repeat. Rerunning the unmodified
reader itself cost three edits against the archived pilot. The
small difference is consistent with ordinary run variation.

| Qwen4 reading on 743 words | Word errors | Exact rows of 146 | Recovered of 66 absent |
|---|---:|---:|---:|
| Before image review | 190 | 53 | 2 |
| Archived image review | 186 | 56 | 4 |
| Fresh repeat | 189 | 55 | 5 |
| Evidence first | 187 | 55 | 5 |

Both gains were on different pages. There were 144 tied rows by
edit count, no losses and no changes to which rows were exact.
The paired 95% page bootstrap interval for the WER change against
the fresh repeat was −0.595 to 0.000 percentage points.

The schema did change the answer format. The fresh repeat put
checks first in 0 of 212 returned rows. The new reader did so
in all 203 returned rows across 70 valid requests. Three of its
73 requests failed validation. These counts include neighbouring
rows outside the 146 scored rows.

I checked [fallback effects](order-fallback.json) after seeing
the totals. Both versions supplied a reply on 117 scored rows.
On these, five normalized readings changed and two improved.
The four scored rows subject to fallback and the 25 without an
image request were identical across conditions. Both gains
therefore survive restricting the comparison to paired replies.

There is little sign that the new format made confirmations
more reliable. Among uniquely located confirmations, 53 of 179
conflicted with every minimum word alignment, against 49 of 171
in the fresh repeat. Among unsure checks the corresponding
counts were 15 of 21 and 23 of 29. The two sets of checks can
differ in content. See the [complete counts](order-counts.json)
for repeated and nonlexical spans and the [alignment test](checks.md)
for its limitations.

Reproduce on the model host from this directory using the sealed
request and response files. The [primary scorer](evidence_score.py)
and [fallback analysis](order_fallback.py) ran offline and each
reproduced its output byte for byte.

```bash
set -eo pipefail
python -B -m unittest -q test_evidence_read test_evidence_score
python -B evidence_score.py "$ROOT" "$BASE/r56" "$BASE/provenance" | cmp order-counts.json -
python -B order_fallback.py "$ROOT" "$BASE/r56" "$BASE/provenance" | cmp order-fallback.json -
```
