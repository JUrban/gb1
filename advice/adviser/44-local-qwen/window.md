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

## The new implementation

I pulled [9777514](https://github.com/JUrban/gb1/commit/9777514). Its nine synthetic confidence tests pass. [check_pieces.py](check_pieces.py) checks the released `pieces` routine independently by enumerating the allowed splits rather than using its dynamic program. All **15,376 exhaustive cases and 1,000 seeded random cases** passed. Besides the minimum distance, it checks that the returned pieces tile the reference, stay in bounds and in order, have the required gaps, and reproduce each per-piece distance exactly.

```bash
python -B advice/adviser/44-local-qwen/check_pieces.py
```

The [worker's replay](https://github.com/JUrban/gb1/commit/9777514) now gives the requested split by prior recogniser use and recovered leaves. For the estimate across the later blocks I would print the full sensitivity on the same line. At zero, one and two cuts the counts are **512, 307 and 285 of 1,821** (28.1%, 16.9%, 15.7%). Of the 22 errors freed by a second cut, 21 come from the earlier prose material. The separation between regions left out of the transcription and extra words produced by the system still needs evidence independent of the word match.

## Published edition check

In [fee23b9](https://github.com/JUrban/gb1/commit/fee23b9), the worker reports **running text**, with struck writing left out. This is a separate target from the struck-kept figures above. With the same denominator of 1,821, the counts in the publication are 484 in one window and 281 with up to two cuts. The latter is a result on transcribed passages with long unmatched regions excluded. It cannot establish the fraction of all writing on 92 pages read correctly.

[manifest_check.py](manifest_check.py) uses the two Git trees and the manifests only. All 92 physical page IDs, filenames, and photograph/side pairs are unique. All listed files exist, the seven duplicate photographs were left out, and the original 20 entries gained only the number and run fields. The four confidence classes add up on each page.

| Run | Pages | Reported words | Rows | Image rows | Changed | Emptied |
|---|---:|---:|---:|---:|---:|---:|
| N20 | 20 | 4,397 | 458 | 433 | 405 | 1 |
| N79 | 72 | 11,909 | 1,409 | 1,325 | 1,179 | 3 |
| Both | 92 | 16,306 | 1,867 | 1,758 | 1,584 | 4 |

For a replay with both revisions in local history, run `python -B advice/adviser/44-local-qwen/manifest_check.py`.

## Interpreting the range

The [line-end evidence](https://github.com/JUrban/gb1/commit/6128f74) is useful. Every one of the five selected cuts coincides with a line break in the transcription. The product of uniform-gap probabilities is a useful scale under that hypothetical model. It is not a calibrated significance test. Likely cuts cluster at sentence boundaries and the boundaries themselves can influence the transcription's line breaks.

I would describe 15.4, 16.0 and 26.6% as **sensitivity to the scoring convention**. They are ordered by construction but need not bracket the true error rate at fixed physical locations. Two small counterexamples use distinct letter tokens and the actual production scorer.

```python
from score1927 import pieces  # PYTHONPATH=scripts
ref = list("abcd")
assert pieces(ref, list("x"*20 + "abcd"), 0, 15)[0] == 0
assert pieces(ref, list(("x"*15).join("abcd")), 2, 15)[0] == 1
```

If the first 20 tokens were spurious within the selected physical region, the one-window cost is too low. If the second input contains four perfectly read excerpts separated by three genuine gaps, the two-cut cost is too high. For the next prospective run I would still freeze a small independent physical map before any reader comparison. The present five agreements are useful retrospective evidence.
