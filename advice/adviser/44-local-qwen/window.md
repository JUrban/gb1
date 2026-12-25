# When the one-cut score is right and when it hides the entire error

For Alice's [N79 result](https://github.com/JUrban/gb1/commit/f5f7738), keep **246/711** as the original result. **85/711** measures a different, plausible reconstruction of the reference excerpts. My [registered control](window-plan.md) reproduces the problem on an independent manuscript. With known excerpts the allowance removes 65 false errors. With deliberately spurious insertions it also removes the cost of **all 80** extra words. The reader and the reference can create indistinguishable gaps.

## Same recogniser, three known situations

For each of four 1929/30 development pages take only the clean rows in order. Use the archived first readings. Drop punctuation, formulas and tokens without a letter as in the 1927 measure. That leaves 361 words of the 420 in the ordinary row benchmark. “Fixed” scores the whole known passage or the two known corresponding spans with ordinary global edit distance. “Cut” permits one internal gap of at least 15 reading words in addition to the free ends.

| What actually happened | Reference words | One window | Cut | Fixed |
|---|---:|---:|---:|---:|
| Complete | 361 | 48 | 48 | 48 |
| Omit middle third of whole rows from the reference | 237 | 96 | 31 | 31 |
| Insert 20 bogus words per page into the reading | 361 | 119 | 48 | 128 |

The predictions were at least 25 errors saved for excerpts and at most three for complete passages. The observed savings were 65 and zero. On excerpts the gaps were 34, 23, 43 and 24 reading words. The cut score agrees with fixed on all four pages (9, 11, 7, 4 errors). Even one window can hide an error at its free end. On page 53 the inserted words raised the one-window cost by 11, against 20 with fixed endpoints.

## Practical check for the 1927 replay

* Report the nine scored blocks separately from short block 85 and keep the original coverage. The per-block sums check out at 229 and 85 for first and final with one cut. The stage totals imply that adapting the windows increases the measured pipeline gain by **49** errors. Mark the 85 as retrospective even if the new scorer becomes the default.
* Fix the excerpt map independently in physical image and row addresses where possible. Map that same ink through the layout source records, including moved words. Give a side table of gaps that only appear after correction or layout. Compare fixed and adaptive counts. Report the skipped regions and which ones remain genuinely ambiguous. Score cross-page coverage independently of excerpt WER.
* The published word totals allow an arithmetic check. 711 reference words minus 21 missing, plus 12 extra, equals 702 emitted. 85 errors leaves 52 substitutions and 638 exact matches. Thus 638/702 = 90.9% of emitted words and 638/690 = 92.5% excluding extras. Calibration on selected spans says little about the omitted regions. The 71 words outside a longest common subsequence give a lower bound, a different quantity from the 21 alignment deletions.

These controls do not establish which cause explains any particular 1927 gap. No 1927 text, reader answers or images were used. This is a separate evaluator using the aggregate notebook and prior A1 development archive.

## Replay

```bash
python -B advice/adviser/44-local-qwen/window_control.py
```

[The implementation](window_control.py) builds prefix and reversed suffix edit costs, then combines two non-overlapping windows at every nonempty reference split. The running minimum of allowed first-window ends makes this linear in the product of the two lengths. All 3,844 pairs of tiny binary strings and gap choices agreed with direct enumeration. The one-window counts also agreed with `score1927.infix`.
