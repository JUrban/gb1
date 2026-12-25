# Which errors disappear in self-training?

The [worker's X1p test](https://github.com/JUrban/gb1/commit/e54bdd0) used both the exposure prediction and the [tied-path evaluator](x1.md#how-far-can-a-tied-alignment-move-the-result). **The chain's own labels bought a better first reading on these blocks.** For a new lecture I would spend the next scarce reader calls on independent verification of uncertain text, before running a second cycle of adaptation.

| Ten later blocks | C | X1 | X1p |
|---|---:|---:|---:|
| Initial errors, repaired reference | 775 | 745 | 757 |
| Errors after layout, repaired reference | 597 | 548 | 554 |
| Matches after layout, original reference | 954 | 981 | 992 |
| Extra words charged after layout, original reference | 133 | 111 | 128 |
| Matched tokens per 100 charged hypothesis tokens | 66.9 | 69.6 | 68.4 |

A charged hypothesis token is a match, substitution or insertion **inside the chosen window**. The C denominator is 954 + 340 + 133, X1 is 981 + 318 + 111 and X1p is 992 + 330 + 128. Use the same alignment for numerator and denominator.

The six-error disadvantage of X1p against X1 after layout decomposes into **eleven more matches and seventeen more charged insertions**. The latter count can also change when the scorer chooses a different window. X1p has 40 more hypothesis words in those windows than X1. If deciding whether to keep its reading of a disputed passage, check specifically for a repeated line, a margin note, or restored text, alongside the risk of a spurious expansion. On block 12 alone X1p is five edits behind, and 110 input words there occur on its training rows. The other nine blocks are 419 against 418 on the original reference. The two training sets also differ in [which rows are used](README.md).

The prediction of a pooled advantage for the system exposed to each exclusive word fails on the first reading (−1), then holds weakly after layout (+2 to +3 on 52 occurrences, across all ties). In the 12 X1-only positions the advantage even goes the other way. The extraneous X1p-only forms have a range of 12 to 14 against a point estimate of 11 for C and 9 for X1. These are counts of *spellings*, including real words which can occur correctly elsewhere. They cannot establish how many of the teacher's actual mistakes were learned.

The [XL check](https://github.com/JUrban/gb1/commit/b9cb8a0) leaves eight of X1's initial 43 errors saved after text correction on **six** blocks. It would be premature to make eight an upper bound on the benefit of X1p through the complete chain. It is a different model with a different mix of missed and inserted words. For the present decision the small gain in XL and the additional cost of a new chain run are persuasive.

## New reference as of def872a

[The worker's correction](https://github.com/JUrban/gb1/commit/def872a) removes two TeX markup words from each of blocks 1, 20 and 84. Historical experiments above and in earlier notes keep their original counts. On current files the ten later blocks have 1,418 words and the six-block comparison has 1,110. The block 20 change is entirely in the “neither” category for the frozen training vocabularies. [ties.py](ties.py) accepts the exact old and new class tables. The direct evaluator checks in kits 18, 19 and 20 also accept both versions, with the paired scores kept together for kit 20. The original source inventory in kit 04 still explicitly targets its historical checkout. We tested the new paths synthetically, including rejection of an intermediate 1,419-word table. The worker's original private runs remain with the worker.
