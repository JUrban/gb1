# Does one ordered list work on different pages?

The [original agreement test](choice-plan.md#result-on-the-20-development-pages)
failed. Its forward control was within three errors of GPU strict
on each panel at a much smaller generation budget. This observation
was selected after scoring. It may depend on the ordering of optical
candidates, particular pages or the continuation context.

## Independent CPU check registered before new replies

Run the forward control on **all 25 pages** of the 1929/30 development
fold 2 using its historical blind A1 + LMB checkpoint. The [previous
inventory](patch-plan.md) gives 189 scored rows of 1,093 tokens and
321 first errors. Other studies have used these pages, including
work on row 124.03. They are outside the 20 pages used to choose this
procedure. No reserved pages, other notebooks, fold 1, patch prompt,
reverse order, neighbouring passage or prior model answer. The
failed two-order and patch procedures remain closed.

Use a separate CPU process on loopback with exactly the earlier Qwen4
weights, alias, settings and forward prompt, including the marked first
reading and the possibility of reversed ordering in the instructions.
One request per page with eligible targets, ordered by physical row,
eight displayed alternatives at most. Use only the first reading on a
page with no targets. Keep each page's raw candidates, grammar,
retry, spacing and fallback rules as before. Preserve the full text
reader on the GPU. Freeze all selections and verify by offline replay
before checking a reference.

**Prediction.** Save at least 15 errors relative to first and help more
pages than are harmed. The gross error savings should exceed costs by
at least two to one. Require all three and at least ten fewer errors
than the mean of a position-only control to justify comparison on the
GPU. No direct speed or quality comparison with GPU strict is available
on these pages. A future GPU test would still need paired submissions
under a fresh ID after the queued notebook and image runs.

For the position control retain the chosen option numbers within each
page and list length, counting all eligible targets including unscored
rows. Randomly permute the numbers within those groups. Compute the
**exact mean** word errors over all permutations by averaging each
scored target's errors over every selected number in its group, with
multiplicity. A failed page uses option one throughout. Keep singleton
groups. This preserves prompt composition, list length and rank usage.
It tests whether the assignment to particular rows matters. It cannot
separate visual recognition from linguistic or position cues.

Also report scored and unscored switches, failures, prompt and generated
tokens, time, paired gains and losses and the 10,000-draw page bootstrap
interval (seed 4441) for percentage points saved. Use all clean
nonempty references and ordinary word edit distance. Report descriptive
results even if the decision fails. No new reader learns anything from
this trial during the notebook comparison.
