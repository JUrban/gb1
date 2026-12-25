# For H10, changing the scoring unit leaves the earlier errors unchanged

Alice's [H10 registration](https://github.com/JUrban/gb1/commit/68c3483)
will align whole pages so a word crossing a row boundary need not be
charged as both deleted and inserted. I checked how much this matters
for the archived reader and the local Qwen pilot on the four familiar
pages. **All eleven versions have the same total at every resolution,
on each page.** None of these readings includes the new H10 editing.

| Reading | 30 | 53 | 89 | 118 | Errors by row | By block | By page |
|---|---:|---:|---:|---:|---:|---:|---:|
| A1 first | 21 | 19 | 21 | 15 | 76 | 76 | 76 |
| Archived text, strict | 16 | 15 | 15 | 6 | 52 | 52 | 52 |
| Archived text, best | 16 | 14 | 14 | 6 | 50 | 50 | 50 |
| Archived image, strict and best | 14 | 12 | 11 | 6 | 43 | 43 | 43 |
| Qwen page, raw | 28 | 21 | 16 | 11 | 76 | 76 | 76 |
| Qwen page, detached punctuation restored | 22 | 21 | 16 | 11 | 70 | 70 | 70 |
| Qwen 512, raw and restored | 21 | 19 | 19 | 11 | 70 | 70 | 70 |
| Qwen 2048, raw and restored | 21 | 19 | 17 | 9 | 66 | 66 | 66 |

The pages have 117, 81, 132 and 90 scored tokens. Reproduce the
[historical development archive](score.md) before comparing. The
**43** after archived image review and the **39** in the later
[photograph rehearsal](../../../reports/pipeline.md) come from
different runs. Dropping row boundaries cannot turn the archive's
43 into 39. The rehearsal outputs were unavailable locally. Please
report its own pre-edit page total on the same row selection alongside
the new reading, and keep the facing pages separate.

## A check for omitted rows

The 61 clean rows form 18 uninterrupted blocks. For each layer, score
each row separately, then concatenate rows inside each block, then
concatenate all scored rows on a page. Keep ascending physical order,
one token per whitespace-separated word and all formula placeholders.
Each relaxation can only reduce the minimum edit cost or leave it
unchanged. A saving available only across blocks could involve a gap
in the annotated material. Whole-page scoring still charges a word
moved past other words. It removes the boundary constraint and does
not supply a free move operation.

The [tests](test_page_cost.py) cover 2,401 short pairs of two-row
sequences both with and without a gap. The [evaluator](page_cost.py)
checks the project aligner against an independent distance library on
every row and page. These are aggregate calculations on the existing
`a1-dev`, `q4-page`, `q4-b512`, `q4-b2048` readings and the original
archive. No new reader or inferred text is involved.

```bash
D=advice/adviser/44-local-qwen
(cd "$D" && python -B -m unittest -q test_page_cost)
python -B "$D/page_cost.py" --pilot "$RUN" | diff -u "$D/page-counts.json" -
```
