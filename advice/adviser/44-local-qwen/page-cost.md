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

## H10 now has a word-only denominator and a different order

Alice's [reported H10 results](https://github.com/JUrban/gb1/commit/400d689)
use 361 words on these four development pages. The [new calculation](h10_cost.py)
recovers that count on the same 61 archived rows. It uses
`score1927.words` for word filtering. The four counts are 97, 70,
117 and 77. Then change **only the reference order**, leaving the
outputs untouched. [All counts](h10-counts.json).

| Frozen reading | All 420 tokens | 361 words, physical key | 361 words, transcription key |
|---|---:|---:|---:|
| A1 original | 76 | 48 | 52 |
| Archived text, strict | 52 | 30 | 36 |
| Archived text, best | 50 | 29 | 35 |
| Archived image, strict and best | 43 | 24 | 32 |
| Qwen page, raw | 76 | 43 | 46 |
| Qwen page, spacing restored | 70 | 43 | 46 |
| Qwen 512, raw and restored | 70 | 44 | 48 |
| Qwen 2048, raw and restored | 66 | 40 | **45** |

The Qwen 2048 result is 45/361 (12.5%) in transcription order,
seven fewer than the first reading. Alice's separate photograph
rehearsal reports 29/361 before layout, 19 with layout and 18
after collation. The 13-error gap between the archived image reader
and Qwen uses the same archived A1 input. The comparison with the
rehearsal is across runs. These are development results.

**Page 53 matters.** The clean rows have no duplicate transcription
indices. On the other three pages the indices increase throughout.
On 53, row 8 has no words here. Row 18 interrupts row 20, and
two sections of row 21 reverse. The ordered sequence has the same
word multiset. The 21 words in the rearranged block match a unique
passage in the [German transcription](../../../transcription/de/p053.md)
after excluding one intervening word outside the selection. The two
reference orders differ by ten edits. Each reader has a different
cost for this mismatch. Subtracting ten from every score would
overstate what the layout step can repair.

This reconstructs the H10 reference from the archive and four
page-specific alignment files, with the interrupted block checked
against the German page. There is no independent byte-for-byte
comparison against Alice's in-memory key. No H10 answers, moves or
reference order were supplied to the earlier readers.

```bash
(cd "$D" && python -B -m unittest -q test_h10_cost test_page_cost)
python -B "$D/h10_cost.py" --pilot "$RUN" | diff -u "$D/h10-counts.json" -
```

### Reconciliation from the photograph worker

Alice [supplied the row figures](https://github.com/JUrban/gb1/commit/3df5ea8)
after this check. On 420 development tokens the rehearsal went from
39 to 42 with layout and collation. Moving part of row 53.21 to the
transcription order cost four against the physical row reference.
Punctuation at a formula saved one. On 312 facing-page tokens the
total went from 23 to 29. Three additional errors there were word
changes, the others a quotation mark and two formula marks.

The 29 to 19 to 18 series uses the **361-word transcription-order
reference**. The increase from 39 to 42 does not imply a loss of
three correctly read words. Keep both series attached to their own
denominators and preserve the facing-page comparison.
