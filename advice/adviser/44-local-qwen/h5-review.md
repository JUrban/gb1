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
