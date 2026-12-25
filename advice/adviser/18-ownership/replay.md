# A no-reader test for the worker

The new table at c37c0e6 reports 2.7% in another place. I would test that explanation separately from extra words. The following replay does **not** change an answer or rely on another reader. The scripts use frozen results offline. I cannot measure the 1927 gains here because I do not have the individual frozen answers. I have tested the evaluator end to end on artificial inputs and the repetition check on archived 1929/30 readings.

If possible please run this against C after both passes, E, TWN11, and a four-page second look. In the directory below, pass the run containing `readings/IMG_*.json` as the first argument. `--sub` changes the subdirectory. Use the same frozen reference JSON as the report, including its known markup, for comparison. Give none of this to a reader.

```bash
D=advice/adviser/18-ownership
P=data/ms1927
python -B "$D/replay.py" "$P/C" "$P/reference.json" --sub readings_corrected --group early
python -B "$D/replay.py" "$P/E" "$P/reference.json" --group early
python -B "$D/replay.py" "$P/TWN11" "$P/reference.json" --group early
python -B "$D/replay.py" "$FOUR_PAGE_RUN" "$P/reference.json" --group four
python -B "$D/echoes.py" "$P/E" --group early
```

Check the totals before interpreting differences. On 2,209 words the first three original error / not-found pairs should sum to 507/305, 567/357 and 490/297. For the four pages the 575-word run with G0 and C should give 119/69. The files are matched by photo name using the [page map](../../../annotations/ms1927/mapping.json), including IMG_1137_L for manuscript page 90. Verify the geometry first using the [reconstruction](README.md#local-replay) if your row cuts differ.

## What to report

For each block, `scores` gives [words read, infix edits, reference words not found in order]. The three interventions are **separate** comparisons to the original.

* `text` simulates dropping a row if its entire sequence of scored words of length ≥2, at least nine normalized characters in total, appears contiguously in another nearby row (row numbers differ by ≤3, or a flagged pair). Drop the later of two identical sequences. Drop decisions use the original rows. This can lose a genuine repetition, and scored words can omit signs.
* `overlap` applies the same test but requires a [geometric flag](results.json) as well. If it helps, inspect the pairs individually, including formula signs and open outlines. `echoes.py` prints only positions and counts and includes partial matches. An `owned` array rather than null means the pair has a geometric flag. Both tests are diagnostics. Leave the readings intact.
* `order20` keeps every word on page 20 but moves 04 and 02 immediately after 05, in that order. This tests the [proposed revision sequence](lead.md), without dropping the cancelled drafts if a reader retained them.

For `bounds` each pair is [minimum possible edits, minimum possible not found]. The two minima may require different choices. We keep every output word, including repeats.

1. `in_order` must reproduce the scorer. `overlap_moves` allows moving the first row of a flagged interval to the end, moving the last to the front, or exchanging the endpoints. Select any number of disjoint moves on a page. `near_or_overlap` also allows intervals with row numbers differing by up to three. Every path uses every row once on its original page. These are **oracle** improvements requiring the answers. Moves cannot interleave parts of a row.
2. `irrecoverable_by_permutation` is the minimum missing count if even individual words could move anywhere inside the scoring window. For each spelling take the positive part of reference count minus reading count and sum. The exact missing count minus this floor is **all** that any permutation of the frozen words could recover on that measure. This accounts for multiplicity, even if a common word correctly matched elsewhere masquerades as a lost word. It still overstates real layout errors since the same spelling may occur by accident. This bound applies to the LCS deficit only.
3. [order_cost.py](order_cost.py) compares paths in a directed acyclic graph. Each edge reads one row or one allowed permutation of a contiguous interval. Keep the best value per reference prefix at joins. For infix edits allow free hypothesis starts and track the best end including within an edge. For missing words maximize subsequence matches. [Tests](test_layout.py) compare both optima against full enumeration in 100 small random examples.

### Predictions before the frozen replay

On C after both passes I predict the exact unconstrained permutation budget is **at least 25** words out of 2,209, but that `overlap_moves` recovers **fewer than 15** of the 305 misses. A word can land in a neighbouring row without either row moving as a whole. On the image-only reader E I expect at least one full containment with overlap on page 7, and at least five net edits saved over the whole passage by `overlap`. On the four-page image-plus-recogniser second look I predict the fixed order on page 20 saves at least four missing words. If none of these helps, prefer a layout-first reader on the *original* page to postprocessing.

The different number in [missed_words.py](../../../scripts/ms1927/missed_words.py) is still useful as a taxonomy. Its alignment uses SequenceMatcher. It tests spelling and ending variants before looking at residual words elsewhere, and uses a length floor. That number is neither an exact bound on reordering nor a measurement of the gain a layout pass will achieve.
