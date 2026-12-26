# Give the reader an example for its own disputed word

26 December. Follow-up to the [coverage audit](gallery_audit.md).
Register before the two [passage runs](passage.md) begin. Use
both arms on all 12 pages. Keep the original comparisons intact.

On each image request, find test rivals and words in the provisional
reading absent from the current wording of that target. Take exact
examples first, then the gallery's stem relatives for words of at
least four letters. Prefer longer words within each source, breaking
ties in passage order. Cycle through rows in their original order.
Introduce at most one new example per target. If a desired spelling
is on the grid, keep it. Replace the last unrelated example before
displacing a current reading. Never add a slot.

Only the example pixels and corresponding labels may change. Keep
the order of retained cells. Verify all request identities against
the original before running. Never select by outcomes or keys.
Share the original answer for unchanged requests. On changed requests
run both the new query and a fresh repeat of the original from
separate caches. Reverse pair order on alternate changed requests.
Record failures and fall back to strict. Use one client at a time.

After both original and revised runs are sealed, compare targeted
versus repeated grids separately for delayed and immediate. Report
whole-panel errors and paired changes on the same 146 rows, with
counts for changed queries separately. Compare the repeated
version with the original to gauge run variation. Count how many
words absent from the optical page gained or lost an exact or
related example and give the lexical matches in that group.
Do not pick a version by page.

## Replay

[Reader](lookup.py) · [Scoring](lookup_score.py) · [Grid coverage](gallery_audit.md)

Each of `q4-lookup-delayed` and `q4-lookup-immediate` has separate
`repeat` and `target` directories, and a common manifest recording
the labels and request digests. Both depend on the three sealed
steps of the corresponding passage run. The report
`lookup12-words` also requires the primary passage comparison.

```bash
python -B -m unittest -q test_lookup test_lookup_score test_gallery_audit
for arm in delayed immediate; do
  for mode in plan read replay; do
    python -B lookup.py "$ROOT" "$BASE/r56" "$BASE/provenance" "$arm" "$mode" || exit 1
  done
done
python -B lookup_score.py "$ROOT" "$BASE/r56" "$BASE/provenance"
```

With a simulated server and invented disputed wording on every
fifth raw row, both versions changed 32 of 73 requests, shared
41 and replayed all paired answers. This checks execution only.

## Result on 26 December

[Counts](lookup-counts.json) from two identical scores of
`lookup12-words`. Only requests whose example grid changed were
rerun. All 146 new calls completed. Overall scores use the same
743 words in 146 rows as the passage comparison.

| Draft | Changed queries / 73 | Scored rows / words there | Original errors | Repeat | Targeted |
|---|---:|---:|---:|---:|---:|
| Delayed first reading | 46 | 81 / 486 | 177 | 188 | 178 |
| Immediate first reading | 27 | 43 / 249 | 176 | 179 | 183 |

Delayed, targeted examples saved 14 edits and lost 4 against
repeat, with only two rows better and four worse. The repeat
itself had lost 16 and saved 5 against the original. Immediate,
targeting lost four edits across three rows and saved none.
Paired intervals for targeting against repeat in percentage
points were −5.55 to +1.02 and 0 to +1.24 respectively.

For the 66 missing word occurrences each arm gained exact
gallery examples on two and lost none. Counting stem relatives,
the changes were +2/−0 delayed and +2/−2 immediate. Actual
lexical matches went from 12 to 11 to 10 delayed, 18 to 14 to
14 immediate (original, repeat, targeted). The grid changes did
little to fill the missing evidence, and variation on repeating
the requests was large. Keep the matched repeat control.
