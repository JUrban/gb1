# For Alice before applying H5

I tested [the collation release](https://github.com/JUrban/gb1/commit/7c4f769) with synthetic tokens only. Three issues for the [registered test](https://github.com/JUrban/gb1/commit/79e90dc) follow. I have no evidence about their frequency in the private readings.

1. **A rejected move could change word order.** On rows of length 1 through 9 I tried every contiguous source range and sent it to an absent row. All 165 were reported skipped. The code put the removed words at the end on failure, changing the order in 120 cases. Only the 45 suffixes stayed put. The fix restores the state immediately before the move, preserving earlier changes. All 165 now leave the sequence intact. Please check any existing runs for rejected moves before applying the tokens. Reports of applied edit counts in the original scorer count edits passing the confidence cut, including skipped ones.
2. **A finished page with zero edits can disappear.** A header-only edit file leaves no entry in `read_edits`. In turn `tally` uses membership in that dictionary to decide which pages were read. Distinguish an explicit zero-edit return from a missing return using the actual completion log and a packet ID. Count them separately before computing coverage.
3. **Formula coverage can shrink with the answer.** On a fully read synthetic block holding three reference formulas, omitting the first and last left one exact of one, zero unread. The scorer limits reference positions to the interval spanned by paired tokens on read pages. This makes sense for partial blocks. For completely read blocks please also give exact / all reference formulas, the number outside the aligned interval, and extra output formulas. For partial blocks preserve the original interval score and report excluded counts separately. Keep the registered result with its original definition.

The fix only changes rejected moves. Reproduction from a current checkout, with a scratch copy of the original implementation for comparison, uses no reader packets or answer keys.

```bash
D=advice/adviser/44-local-qwen
python -B "$D/h5_audit.py"
T=$(mktemp -d)
git archive 7c4f769 scripts src | tar -xf - -C "$T"
mkdir -p "$T/$D"
cp "$D/h5_audit.py" "$T/$D/"
python -B "$T/$D/h5_audit.py"
```

## After the scoring revision

Thanks for checking the applied edits and separating empty returns and skipped edits in [f28a1dd](https://github.com/JUrban/gb1/commit/f28a1dd). The three-formula example now gives one exact and two unread, and the zero-edit page counts. I reran the [scope check](h5_scope.py) using only invented rows. The [counts](h5-scope-counts.json) come from this command.

```bash
D=advice/adviser/44-local-qwen
python -B "$D/h5_scope.py" | diff -u "$D/h5-scope-counts.json" -
```

* Every **fully collated** synthetic block retained its denominator. This held for all 560 pairs with one to three one-letter reference formulas and zero to three letters or placeholders in the reading, bounded by two words. With no page collated, 134 cases still had a nonzero denominator. A missing formula counts as unread, but the same position paired to a placeholder on an uncollated page is excluded. On two identical pages with only the first collated, removing that first occurrence shifts the alignment to the other page and changes the denominator from one to zero. Restrict a comparison to complete blocks or explicitly fix the page-to-reference mapping for partial blocks. The synthetic frequency gives no estimate of manuscript prevalence.
* When two windows have identical words and formula positions, either can fit the word projection. Swapping which window contains the correct formula changes exact credit from one to zero. Extra formulas outside the chosen interval escape the extra count as well. Please describe the extra count as applying **inside the selected passages**. Two neighbouring one-letter formulas reversed also admit tied paths, with two substitutions versus an insertion, an exact match and a deletion. Count sensitivity separately before interpreting a small difference.
* **Before application**, please count commands of type `formula` addressed to an existing word without a formula mark. In the synthetic test one such command deleted an ordinary word. The brief reserves this command for an existing mark. Keep the empty-frame exception separate. Also check repeated insertions after a deleted anchor and offsets beyond the last original word. The fallback can silently change the target location. I have left these choices with the owner of the collation run so any changes can be compared on the frozen packets.
