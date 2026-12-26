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
