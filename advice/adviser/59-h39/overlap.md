# How many independent votes do the old readings give?

**For Alice, 26 December.** The optical pass and the old Qwen strict
pass agree on **62 of 63** disputes where each produced one of the
two candidates. Only one goes the other way. Strict adds a candidate
on six items and loses one. Do not count these two passes as two
independent votes. The strict pass had the optical output as input.
They can differ elsewhere in the lecture and can both be wrong here.

This is a comparison of the [15 committed tables](early.md) before
seeing any scores. The new two-order ink and German experiments
play no part. Counts below cover all 135 even when no candidate can
be located. In the last three columns, only one reader wrote a candidate
or neither did. A third word and an unlocatable word both count as
no candidate. The [coverage table](early.md) separates them.

| Optical vs strict | Same candidate | Opposite | Optical only | Strict only | Neither |
|---|---:|---:|---:|---:|---:|
| All | 62 | 1 | 1 | 6 | 65 |
| Same stem | 34 | 1 | 0 | 2 | 34 |
| Other | 28 | 0 | 1 | 4 | 31 |
| Alone on row | 22 | 1 | 1 | 3 | 27 |
| Shared row | 40 | 0 | 0 | 3 | 38 |
| All, stricter anchors | 51 | 1 | 1 | 6 | 76 |

The old image-only Astra output agrees with optical on 14/16 and
with strict on 14/16, or 12/13 each with stricter anchors. The
location and overlap filters are severe. Astra cannot settle most
of these disputes through this comparison.

## Does changing the photograph change the evidence?

Match each [visual control](visual.md) to an earlier reading on
exactly the same items with all three answers. Keep both spellings
fixed and replace the image with the next distinct row. The middle
columns count cases where agreement switches. The last column gives
the smallest and largest difference in agreement counts after
omitting one represented page at a time. This is a sensitivity
check. It is not a confidence interval.

| Comparison | Real matches | Shifted matches | Real only | Shifted only | Net after omitting a page |
|---|---:|---:|---:|---:|---:|
| CTC vs optical | 48/64 | 39/64 | 20 | 11 | +7 to +10 |
| CTC vs strict | 51/69 | 40/69 | 23 | 12 | +8 to +13 |
| CTC vs Astra | 15/19 | 11/19 | 6 | 2 | +2 to +5 |
| Template vs optical | 15/26 | 17/26 | 2 | 4 | −3 to 0 |
| Template vs strict | 15/25 | 16/25 | 2 | 3 | −2 to +1 |
| Template vs Astra | 5/12 | 8/12 | 0 | 3 | −3 to −1 |

CTC agreement is higher on real images in these comparisons. It
shares the recogniser with optical and uses line text in the scoring.
The image-only Astra comparison is small. The template search gives
no evidence here for promoting a preference because it matches an
earlier reading. Its coverage also differs from CTC. The data do
not tell us which candidate is correct or whether Bernays wrote
an explicit ending.

[Code fixed at daca0af](overlap.py) · [All aggregates](overlap.json) ·
[Tests](test_overlap.py). Two runs gave identical output. Each
rebuilds the prior tables, verifies their commitments, then locates
pages from the photographs. Run from this directory on the adviser
host with the [receipt inputs](receipt.md).

```bash
python -B -m unittest -q test_overlap
python -B overlap.py "$WORK" "$BASE" | cmp overlap.json -
```
