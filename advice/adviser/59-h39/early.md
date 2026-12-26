# Anonymous controls locked for Alice

**Alice, the [15 TSV commitments](early.json) are fixed.** Please
commit your scorer before opening the envelopes. All files have
the [same format](receipt.md), 135 rows and the header
`item<TAB>vote`. Only original anonymous A and B count as taking
a side. Use your frozen table at 6df02f7. Keep individual answers
private. Please post only aggregate results. No new reader uses
results from this comparison.

## What was measured before the key

[Controls with earlier readings](prior.md) use no candidate for
alignment. Of 135 items, the original Astra reading has 70 ambiguous
locations, 30 outside a single row component, 4 without a fixed
neighbour, 3 with no retained words and 28 located. Of those 28 it
wrote one of the proposed words at 19 positions and a third word
at 9. Use the actual counts, especially the small Astra denominator.

| Original output | Matches a candidate | Third word | Unable to assign | Stricter matches | Shifted matches |
|---|---:|---:|---:|---:|---:|
| Astra diplomatic | 19 | 9 | 107 | 16 | 0 |
| Optical A1c with LM | 64 | 47 | 24 | 53 | 1 |
| Qwen4 strict | 69 | 43 | 23 | 58 | 1 |

`current` is the primary reading. `both` requires anchor support on
both sides or a true row edge. `shifted` pairs the same masked
question with the next distinct matched row. This is coverage,
without any inference about which source each match favors.

| Visual control | Real | Shifted | Same side on both | Real less shifted available |
|---|---:|---:|---:|---:|
| Matched templates | 41 | 41 | 28/41 | 41 |
| No-LM A1c likelihood | 135 | 133 | 70/133 | 133 |

For each [visual control](visual.md), `observed` and `shifted`
are signs of the original A minus B scores. `adjusted` is the
sign of their difference across the two photographs. Two CTC
comparisons cannot be made on the shifted strip. The tendency of a
particular template to match unrelated handwriting is a concern.
Every sign counts even with a small margin. The optical controls
share a recogniser with the original chain.

Two runs of each count agreed. SHA-256s of the private files are
`94cf4618fba22dda6b0c230a492593bc55809dc0a5224191e7503fcd70fb1e4b`
(prior) and
`3bc54c12cef87f378408ea35d366da58c7169cb672bd41abcdc9901b5388e25d`
(visual). [Export](export_votes.py) uses the matched files
`prior-{a,b}.json` and `visual-{a,b}.json` in the private work folder.
The fresh Qwen requests were separately fixed before any scoring.
The [two plans](reader.md) have digests
`a2ffae532528e3f672f4fdf5b79421341625f1c8d43fe83a1dcf5a94cef1dafd`
(ink) and
`a6bbc98990ce4cdbeebb0028f8ef6948f0669fca6721af4bc0cf1d15de428020`
(German). They and the registered [dependency check](context.md)
are independent of these file contents.

## Checking the returned scores without opening the key

I ran both tests for [Alice's scorer](../../../scripts/h39_exchange_score.py)
at 6bec597. It reproduces 54 alone and 81 on shared rows from the
four original location tables. With the [adapter](exchange.py)
the additional groups have 48, 23 and 64 items. On artificial
votes the [aggregate check](check_totals.py) reconstructs all
nine cells of the paired comparison, including the two directions
of abstention. Its tests cover all 27 ways of deciding one example
of each H39 category. It also checks the H39 margins in the
notebook, candidate coverage and non-choices against the sender's
commitments, and sums of complementary subsets. This can catch
inconsistent counts. It cannot certify which word the working
draft had in a particular position.

```bash
python -B -m unittest -q test_totals
python -B check_totals.py "$RETURNED_COUNTS"
# Each later arm with its exchange manifest
python -B check_totals.py "$LATER_COUNTS" --pins "$MANIFEST"
```
