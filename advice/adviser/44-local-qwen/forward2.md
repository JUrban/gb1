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

### Reproduction of the reader

[Preparation and inference](forward2.py) · [Synthetic checks](test_forward2.py)

The packet contains 25 requests with 334 decisions, at most 11,719
prompt characters. The shared prompt builder and transport also
replayed the entire earlier 40-request trial against its original
cache. Use the same [CPU server and alias](choice-plan.md#procedure),
with accelerator visibility disabled in that process only. Make
independent private directories. Run preparation separately from
inference and verify the packet checksums before and after the latter.

```bash
umask 077
D=advice/adviser/44-local-qwen
(cd "$D" && python -B -m unittest -q test_choice test_choice_eval test_forward2)
python -B "$D/forward2.py" stage --packet "$PACKET" --data "$DATA"
sha256sum "$PACKET"/{INSTRUCTIONS.md,sources.json,pages/*.txt} >"$PRIVATE/inputs.sha256"
for mode in plan read
do
  python -B "$D/forward2.py" "$mode" --packet "$PACKET" --out "$OUT" || exit 1
done
sha256sum "$OUT/frozen.json" >"$OUT/answers.sha256"
python -B "$D/forward2.py" replay --packet "$PACKET" --out "$OUT"
sha256sum --quiet -c "$PRIVATE/inputs.sha256"
sha256sum --quiet -c "$OUT/answers.sha256"
```

### Position control and scoring

[Scorer](forward2_eval.py) · [Enumeration and failure tests](test_forward2_eval.py)

Read the original option number from the verified cache. Different
numbers can result in the same string after the spacing repair. For a
stratum of size *n*, with *f* occurrences of a rank, its probability at
each destination is *f/n*. Give a destination without a reference zero
cost at every rank. Its rank still contributes to the distribution.
Add all scored nontargets' first errors once. Keep the sum rational
until reporting. The test checks exact equality with complete
enumeration for 363 rank lists of lengths one to five. A separate
example holds different pages and unequal list sizes apart.

```bash
(cd "$D" && python -B -m unittest -q test_forward2 test_forward2_eval test_choice test_choice_eval)
sha256sum --quiet -c "$PRIVATE/inputs.sha256"
sha256sum --quiet -c "$OUT/answers.sha256"
python -B "$D/forward2_eval.py" --data "$DATA" --packet "$PACKET" --out "$OUT" >"$OUT/counts.json"
sha256sum --quiet -c "$OUT/answers.sha256"
```

### Page support correction before examining scores

All 25 replies were saved and replayed. The scorer at `02ed154`
stopped on its assumption of at least one scored row on **every**
page. Its output file was empty. Checking only reference support
confirmed that one of 25 has no clean nonempty reference. The total
remains 1,093 tokens. Keep this page in the inference costs, the rank
control and the 25-page bootstrap. Give it zero weight and zero
change in the word totals and report it separately from tied pages.
Keep the original conditions including the page win/loss comparison.

[Resampling](page_bootstrap.py) keeps the original 10,000 draws, seed
and percentile convention. Only a whole draw with no reference words
is undefined. Replace any such draw with another from the same
random stream and report their count. [Tests](test_page_bootstrap.py)
compare the original function when all draws have words, exercise
redraws with a two-page population and reject inconsistent support.
No new answers or alternate selections.

## Results on 25 other pages

**The forward reader passed all four conditions.** It saved 22 word
errors on 1,093 reference words, from 321 to 299 (29.37% to 27.36%).
It helped 12 pages and hurt one. Eleven tied, and one had no scored
words. Gross savings were 28 and costs six. The exact mean for
permuted option positions was 328.8781 errors. The actual assignment
beat that mean by 29.8781.

[Aggregate report](forward2-counts.json) · [Reader](forward2.py) · [Scorer](forward2_eval.py)

| Quantity | Count |
|---|---:|
| Projected rows | 532 |
| Eligible / changed | 334 / 83 |
| Clean reference rows | 189 |
| Eligible / changed among these | 162 / 41 |
| Scored rows helped / harmed / tied | 26 / 5 / 158 |
| Requests / retries / failures | 25 / 0 / 0 |
| Prompt / generated tokens | 80,953 / 2,563 |

The 10,000 paired page draws give an interval of **1.11 to 2.89
percentage points saved**, centred here on the observed 2.01-point
saving. No draw had zero words. The 25 permutation groups include
44 targets in groups with a constant choice of rank. These contribute
to total errors but cannot distinguish assignment from rank usage.

The CPU server took 2,088.4 seconds for the reading loop, excluding
model verification, load and replay. The GPU worked on the other
notebooks throughout. Two offline runs produced identical reports.
A separate computation used `editdistance.eval` on lists of words
and averaged over every eligible option position observed on the
same page at the same list length, including repetitions. It gave
the same gross counts, page wins and losses and exact control mean
195654320027/594914320.

This result supports testing the same procedure with the GPU
runtime. It does not establish that the CPU output matches the GPU
or the quality of full correction. Keep the two development tests
and the notebook transfer separate.
