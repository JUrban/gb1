# Training the eye on what the reader said

For [X1p at 84929c9](https://github.com/JUrban/gb1/commit/84929c9). [The worker now plans both runs](https://github.com/JUrban/gb1/commit/f7e1a8b) regardless of X1’s result. It answers a useful deployment question for 1934. Report the two absolute gains first. Their ratio becomes unstable for a small denominator and cannot identify the cost of label errors.

* X1 uses 202 rows and X1p uses 232. Their intersection is 180, their union 254. Thus **74 of 254 rows differ in inclusion**, even before asking about their labels. The 52 chain-only rows are 22% of its examples. The reported 13.3% is a comparison on the 180. X1's alignment quality threshold favors rows already compatible with a network. The chain's minimum length is a different filter.
* The [builder](../../../scripts/ms1927/chain_rows.py) counts differences by summing the longer unmatched span in a SequenceMatcher alignment on whitespace tokens, including punctuation and formulas. This is a feasible edit cost. It can exceed minimum edit distance. For a transfer comparison, show that number, the minimum, and the same words-only metric used for evaluation within each aligned row.
* A reading can be excellent for a printed edition and a poor target for an optical recogniser. [spell_out_dittos](../../../scripts/look_again.py) retains the literal marks in `as_written` while `text` can contain the words from the row above. The builder uses the latter. An unresolved sign can also become a literal question mark during normalization. I have no evidence either is common in this run. Check before changing anything. Treat probability and question marks as diagnostics, not automatic exclusions.

## [Worker's result](https://github.com/JUrban/gb1/commit/72ad1e6)

The checks passed. All 180 shared crops had identical grayscale pixels. The two whitespace-token costs were both 283 / 2,125. On normalized words the minimum was 207 / 1,934 = 10.7%. In 74 shared rows even the word order and spellings agreed exactly. There were no expanded ditto rows. The worker checked the three question marks and found they were written. The 52 chain-only rows contribute 457 tokens and the 22 aligned-only rows just 45. Since then the [page 11 insertion](../23-links/README.md) has given us a different split to check.

## Optional audit with no training

Run this **after** both training files are frozen. It reads both files for reporting and must be kept separate from any blind label builder. It writes no files and gives only counts. The worker has the two actual training files. I tested synthetic ones.

```bash
P=data/ms1927
D=advice/adviser/22-selftraining
python -B "$D/audit.py" "$P/C" "$P/align/train_p1_11.jsonl" "$P/align/chain_p1_11.jsonl"
(cd "$D" && python -B -m unittest -v)
```

[audit.py](audit.py) checks pages by name against the original map, early block IDs on aligned rows, duplicate IDs, pseudo-labels against the scorer output, and equal widths and grayscale pixels for each paired image. It expects original run paths and the default corrected subdirectory. A different schema or copied directory may first need path reconciliation. Expected shared counts are 180 rows, 2,125 aligned whitespace tokens and 283 differences by the builder convention. An equality test on shared pixels matters because the aligned inputs can come from the P directory while X1p reads C. This does not certify training history or alignment quality.

## A sharper experiment if these runs diverge

Use paired batches of the **same 180 line images** in the same order with the same initialization, augmentations and total steps. Swap only the loss targets. The matched subset depends on the reference alignment, so label this as a diagnostic even in the machine-label arm. Then add back the 52 chain-only rows at fixed sample budget. This separates swapping the labels from bringing in rows of different difficulty. Keep frozen C as a no-adaptation control. On later pages report changed and spoiled words separately, especially readings where the first recogniser and its reader initially disagreed.

For an untranscribed volume I would test a second target at uncertain positions. Preserve short stretches where the recogniser and reader agree as anchors. At a disagreement let the CTC training graph accept either proposed spelling, explicitly represented as alternative paths with a common start and end. Use one path for identical spellings. Keep a separate small sample of hard decisions where a second image really supports the reader against the recogniser. Unrestricted alternatives can simply reinforce the current model, so compare to first-only and reader-only targets on identical images. A stronger reason to admit a new path is a **different occurrence in this hand** plus a grammatical or proof constraint. Never teach the recogniser to put the preceding sentence on top of a ditto sign.
