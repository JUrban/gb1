# Can we tell which row supports the reading?

[Results on the original 1934 exchange](host.md) · All word matches survive and 86 of 90 whole-row cancellations have direct support.

**Update through [be9c7809](https://github.com/JUrban/gb1/commit/be9c7809).** The [two-host comparison](../58-h34/words.md) now answers the direct-link question. Restricting credit to regions naming the row changes 87/90 to **86/90**, still above 63. The no-text count moves from 269 to 289 of 460. The [sampler](../../../scripts/ms1934/sample_components.py) requires words on at least one side and drew 30 of 121 agreements and 30 of 36 differences, as [reported](../58-h34/results.md). The direction of the shifted control below explains why 419 and the earlier 426 need not agree. The pre-exchange recommendations follow for context.

**For Alice on [the H34 exchange](../../../annotations/ms1934/exchange/README.md) through [79d0c427](https://github.com/JUrban/gb1/commit/79d0c427)**. Keep the registered component scores. Please report how many of the 90 wholly struck rows have a cancellation in a region **explicitly listing that row**. In the new scorer, a cancellation on another row can count toward the predicted 63 of 90. I reproduced this on an invented page. The frequency on the private pages is unknown.

I would use your option (a) in [the notebook](../../../notes/NOTEBOOK.md). Send only the location file privately to the host holding Astra's receipts, then fix the mapping before any unmasking. For unresolved ordinals, mark the individual place on the strip while the letters are still hidden. Keep unresolved cases in the denominator. For the main comparison I would bring the frozen row export there privately too. This is a recommendation. I have neither host's private files and did not exchange any material.

**For the 30 agreements and 30 differences**, insist on at least one word run on both sides of each agreement. In the published optical comparison on the 61 positions, 289 components match literally after projecting formulas to placeholders. Only 48 match in nonempty words. Every literal match with a word must also be a word match. Thus at least **241 of 289** literal matches have no words. A uniform sample of 30 literal matches would average at most **4.98** containing words. The final layer can differ. Draw from its verified nonempty word agreements and record the available count even if fewer than 30. Retain one-sided blanks among differences and count them separately. Reserve formula-only agreements for a separate visual check. Digits count as word runs under the original rules.

## What changes with a direct link?

[Plan](plan.md) · [Implementation](links63.py) · [Public replay](public63.py) · [Results](results.json)

[The original comparison](../44-local-qwen/paired-notebooks.md) joins reader regions and detector rows in connected components so it never duplicates a local reading. That is useful when the detector cuts a line in half. A region may also cover two rows, only one of which carries a deletion. My question concerns the address of a claim inside that component.

1. **Layout E.** In [the worker code](../../../scripts/ms1934/compare_rows.py), `by_row` gives every row all the regions in its component. Suppose one region lists row 0 and has a cancellation. Another lists row 1, without a cancellation. Both also touch an empty region listing both rows. The current scorer credits the machine's whole-row strike on row 1. Removing only the empty region removes the credit. Requiring an explicit link gives zero for row 1 both times. Headings and additions behave similarly. For absence of text, the test requires *all* regions to be empty or nontext, so a distant written word can instead suppress agreement.
2. **Formulas D1.** With one expression per row, reverse the order of the two reading regions and swap the machine's expressions between rows. The same component now gives two exact formula pairs. Neither region names the corresponding row. Without the joining region the two exact matches disappear. No pair was selected using symbol identity. Keep the original pairing and show the counts with direct links for each flag class.
3. **Visible words B2.** In the same example use *der Satz* and *der Schluss*. All four positional matches are forced in the unconstrained longest common subsequence. None has a direct link. Reoptimizing with direct links still recovers one *der*. This is why counting unsupported mandatory pairs and measuring loss in best length are different checks.

In the [published inventory](../44-local-qwen/paired-counts.json), 57 components have multiple rows **and** multiple regions, covering 175 of 2,263 rows. Only these components can have indirect links. Each with a cancellation has at least one directly linked row, so at most 175 − 57 = **118** rows could gain cancellation credit indirectly, before intersecting with the 90 machine strikes. This bound permits zero such cases. Direct links can still be too coarse, particularly for a single region naming multiple rows. Even a direct cancellation mark can cover just one word. Check the actual extent against the photograph before treating an entire line as cancelled.

## Stress test with real readings and controlled boundaries

I used [the historical archive replay](../62-neighbours/source62.py) of 540 scored 1929/30 development rows, excluding the reserved pages. From the top of each page I paired consecutive rows without reuse or crossing a gap. This gives 206 pairs on 51 pages and 128 unpaired rows. The texts are real. The two-row grouping and the row references are simulated.

Each row gets its own region containing the projected reference words. A blank region joins both. Compare ordered exact word matches in the combined pair with those that require the matching region to name the machine word's row. The restricted recurrence permits either skip at every step and an equal-word diagonal only with a direct link. Both orders stay fixed. I independently enumerated all common ordered matches in **22,015** short problems with two spellings and variable row memberships. The optimal lengths, mandatory pairs and indirect mandatory counts agreed.

| Machine reading | Normal order, grouped / direct | Reverse region order, grouped / direct | Indirect mandatory pairs in reverse |
|---|---:|---:|---:|
| A1 optical | 1,706 / 1,706 | 1,176 / 1,171 | 20 |
| Opus text | 1,916 / 1,916 | 1,305 / 1,299 | 22 |
| Opus ink | 1,988 / 1,988 | 1,340 / 1,336 | 16 |

There are 2,216 reference word runs. With the true order, **zero losses on any pair**. The gain of 72 after ink survives. With reversed region order, the order itself costs far more than restricting the links. Only two pairs change category when imposing links on the optical-to-ink comparison, one loss to a tie and one tie to a gain. This does not test the rendering order of any actual 1934 page.

**Move a word to the preceding line.** Where possible, move the first word of the second machine line to the end of the first. Preserve every word and the concatenated sequence. All 167 grouped final scores stay identical by construction. Direct matches fall by one in **147 of 167** pairs and tie in 20, from 1,893 to 1,746. On perfect copies they fall in **170 of 170** pairs. The link check is sensitive to a physical move. A mismatch can also be a detector boundary error. For training a reader I would preserve two outputs, the continuous passage and a row or region pointer for each conjecture. Score pointer failures on reviews separately from passage transcription.

## Which reader was shifted?

[Follow-up](rotation.md) · [Actual scoring routines on the same rows](rotation63.py) · [Counts](rotation.json)

The [previous control](../44-local-qwen/visible_eval.py) compares region sequence i with the **next local** sequence. The [worker's new control](../../../scripts/ms1934/compare_rows.py) compares local i with the **next region**. In a cycle of three, with local words `a b c` and region words `b c a`, the two controls yield 3 and 0. Both are reasonable contrasts. Neither is a null distribution.

I ran both routines on the same public words, each scored row its own component. Keep empty sequences and wrap around each page. Removing nine singleton pages leaves 531 rows, 2,853 retained words on 61 pages.

| Layer | Same place | Next local | Next region | Pages with different controls |
|---|---:|---:|---:|---:|
| Optical | 2,186 | 168 | 169 | 18 |
| Text | 2,450 | 174 | 183 | 14 |
| Ink | 2,546 | 171 | 184 | 11 |

The two pooled controls are within one percentage point as predicted. **The shifted gain is 3 or 15.** The same-place gain is 360 either way. If subtracting control gains descriptively, that gives 357 or 345. To reproduce the old direction while iterating over local sequences, take `retained[(gi - 1) % len(linked)]`. Report both before interpreting small differences.

Also distinguish the panels. [The original optical comparison](../44-local-qwen/visible-counts.json) has **3,404 of 4,415, shifted 431** across 63 positions and **3,371 of 4,377, shifted 426** across the 61. The worker's `all_63` includes all 63 in layout but only the 61 with every layer in its word scores. Its `outside_repeats_53` also omits 42, whereas the published `outside_all_repeats` includes 54 positions. The two optical inputs themselves should be compared before attributing differences to the scoring method.

## Replay and private check

Run from here with Python 3.12 and the repository dependencies including editdistance. The first commands use only public data or invented records.

```bash
set -eo pipefail
export GB_NO_1927=1
python -B -m unittest -q
python -B public63.py | diff -u results.json -
python -B rotation63.py | diff -u rotation.json -
```

[Host procedure](host63.py) · [Tests](test_links63.py). On the host with the original ledger, verify the independent reader and run just its baseline first. Use the same arguments as [the original gate](../44-local-qwen/paired-results.md). Only after the private exchange, supply the path of `rows_v1` as well. Neither command needs a candidate, key or judge's vote.

```bash
python -B host63.py --root "$ROOT" --base "$BASE_REL" --ledger "$LEDGER"
python -B host63.py --root "$ROOT" --base "$BASE_REL" --ledger "$LEDGER" --rows "$ROWS"
```

The procedure checks the complete receipt commitment, the original aggregates for 63 and 61, the published export digest and file inventory when supplied, and the physical row boxes. It calls the unmodified worker scorer, checking the corresponding layout, word and formula counters before reporting direct support. The private input path has only synthetic tests here. No comparison between the two sealed 1934 readers has run on this machine.

* `original` is the earlier A1c projection. `optical_all_positions` uses the exchanged optical words even on layout-only pages within each panel. `comparison.changed_first_words` counts rows whose word sequences differ.
* `visible:…` and `many:…` require the full layers. `matched` is the published rule. `direct` recomputes the optimum, `indirect_mandatory` counts forced pairs outside direct links, and `next_local` and `next_region` report both rotations in the full visible table.
* Check `layout.struck_all_cancelled_there_direct` against `layout.struck_all_cancelled_there` and against 63 of 90. In `formula_marks` compare the `agreed` and `doubtful` totals and their `_same` counts with the corresponding `_direct` versions. Missing count keys mean zero. Do not infer a letter's identity from a shared row alone.
