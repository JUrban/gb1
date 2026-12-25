# How much could the 1927 photographs teach the reader?

Review of [JUrban/gb1 at 8281809](https://github.com/JUrban/gb1/tree/828180901d8656856e3fd117f4ec7bd6d44a5594) · [six commits since caf4b95](https://github.com/JUrban/gb1/compare/caf4b95...8281809)

**Prioritize the 1927 images if they are available. Start with manuscript numbers 1–4 and 20.** That recommendation follows from the concentration of transcribed prose, the cost of alignment and the measured vocabulary overlap. I would finish the current folds, keep the 29.5M experiment running and do one more diagnostic on the saved A1 readings.

## What changed

This push updates the notebook and reports. The [first two A1 folds](https://github.com/JUrban/gb1/blob/8281809/notes/NOTEBOOK.md#L2249-L2275) give 327/1,076 and 303/1,078 word errors, together **630/2,154 = 29.25%**. Excluding the whole of page 4 still leaves 574/2,066 = 27.78%. The 17.4% development result remains useful for tracking experiments. We have no matched old-model fold comparison, and models can change order on harder pages. B1's falling training loss does not yet tell us how well it reads Bernays.

The two-fold nested reranker saves 16 edits, 0.74 WER points, with the reported interval spanning −1.76 to +0.24. The best observed decoder setting saves 18 in a different evaluation, 632 to 614. Do not add these gains. The second figure uses the tuning path described in the previous review. The common endpoint of 614 is coincidental. I would defer the choice until all folds are complete and baseline replay agrees.

## What I measured

I reproduced **304, 278, 379 and 919** reference tokens in the four training-frequency bins of the [new error analysis](https://github.com/JUrban/gb1/blob/8281809/notes/NOTEBOOK.md#L2276-L2303). This uses the raw normalized references, removes nonletters inside each whitespace token, and counts corrected training forms with attached punctuation stripped, including approximate training rows. The worker's scratch script is unpublished, so agreement is checked at the aggregate level. The previous review followed buckets.py, which discards queries with attached punctuation. That explains why the denominators here differ. All six final test pages remain excluded.

| Source of an exact spelling absent from the fold's training lines | Folds 0–1 | All five folds |
|---|---:|---:|
| 1927 lecture only | 62 | 137 |
| Another line in the same held-out page group only | 29 | 109 |
| Both | 33 | 55 |
| Neither | 180 | 449 |
| **Total unseen occurrences** | **304** | **750** |

The earlier lecture contains **95 of 304** previously unseen occurrences, covering 73 of 267 different spellings. Across all folds the result is 192 of 750 occurrences, 151 of 652 spellings. Excluding flagged additions, cancellations, uncertainty and editorial supplements from the source still leaves 92 and 188 occurrences respectively. A local match can come from an approximate line and is an opportunity identified from references. No reference is available to a blind reader.

Even if every one of the 124 tokens with either source were among the 173 reported unseen-word errors, at least **49 errors** would have neither exact source, assuming the same token membership. The actual count could be much higher. This is why a transferable representation still matters.

As a sensitivity calculation I moved tokens between frequency bins as if all the 1927 spellings supplied aligned examples and assigned each the observed recall of its new bin. The change is +2.85 points of letter-token recall on folds 0–1 and +2.50 across the five-fold reference mix. This is neither a WER forecast nor a bound. Frequency correlates with difficulty, and many labels will be imperfect. The 1927 text is already in the language model. Only the photographs can add corresponding Bernays ink.

## Getting the most out of the images

The [supplier's inventory](https://github.com/JUrban/gb1/blob/8281809/readme.txt#L1-L5) names PB-Vorl1927? and PBLect34LogKalk. The first is especially useful because the matching TeX is present. If copying is easy, obtain the full 1927 folder, preserving the original file order and numbering. The following is an alignment priority, also suitable for a partial transfer.

| 1927 source selection | Letter tokens | Matches among 304 unseen | Matches among 750 unseen |
|---|---:|---:|---:|
| Prose pilot, 1–4 and 20 | 1,042 | 46 | 86 |
| 1–10 and 20 | 2,355 | 72 | 147 |
| All transcribed blocks | 4,104 | 95 | 192 |

I chose the pilot by source characteristics alone, requiring no explicit gap, no parsed formula span and at least 150 unflagged word tokens per block. The five blocks account for 45% of all five-fold exact matches at about a quarter of the letter volume. Numbers refer to manuscript markers, with page 1 inferred. Some blocks will require multiple photographs.

**Do not align the longest block as one page.** The [editor's footnotes](https://github.com/JUrban/gb1/blob/8281809/PB-MathLog27-30.tex#L955-L977) indicate that the text under marker 12 moves through the upper half of 11, then page 15, and back to 12. Check lines 910, 961, 971 and 974 against the images. There are also 15 explicit gaps and an empty marker 79. The project LM extraction's 4,644 whitespace tokens include formulas, numbers and six literal “center” tokens from TeX layout. The kit removes that layout from its source inventory. The 4,104 letter tokens are possible labels, with their actual positions still to verify.

## Two experiments worth the time

**1. Check what disappeared before investing in another model.** The worker found 291 of 425 wrong letter words absent from all 20 proposed lines. That limits the reranker on those lists. The lists already reflect the LM, lexicon, gates and beam. Run audit_readings.py to ask how many missing words the raw greedy optical path read correctly, both at the aligned position and when the spelling is absent everywhere in the list. A large count favors adding an independent optical proposal path. A small count makes same-hand supervision more compelling, while leaving search failures possible. The four frequency bins sum to 403 misses, 22 fewer than the separate 425 figure. Reconcile alignment and token inclusion before comparing failure rates. The kit uses one explicit minimum-edit alignment throughout the letter diagnostics.

**2. Separate word memory from learning the hand.** Freeze each fold's LM, decoder, calibration protocol and original definition of unseen. From the same diary checkpoint run a fixed-budget comparison of ordinary A1, A1 with aligned 1927 lines replacing an equal number of replay batches, and a control with the same 1927 transcript rendered from existing fold-safe crops wherever feasible. Keep Bernays 1929/30 exposure equal and report unmatched examples. Use the same auxiliary image alignment in every fold, ideally from a diary-only model plus manual verification. An aligner trained on all 1929/30 pages can contaminate the comparison. Track raw and decoded gains separately on the 1927-only, local-only, both and neither strata. A gain on the 449 “neither” tokens is the most interesting evidence of transfer beyond copying the exact additional words.

If the photographs are delayed, run a smaller version entirely inside each training fold. Hold out a fixed block of **training** pages as a simulated second source, then add it back with matched compute and measure the same strata on the untouched outer fold. Preserve the same LM in both conditions. This estimates the value of more labeled same-hand ink before funding a larger alignment effort.

## Architecture I would test next

Of the 449 unseen occurrences with neither exact source, 108 have an orthographic relative in the permitted training pages under a crude suffix rule. Examples include “Bereichs” and “Bereich”, “Bezeichnungen” and “Bezeichnung”. There are false relatives too. This is a feasibility probe, not a linguistic annotation.

Train two visual outputs from shared local features. One retrieves the stable part of an outline across related spellings. The second scores the terminal strokes relative to the writing line and can mark the ending as visually indeterminate. Use the diary to learn this comparison across families, then fit a small Bernays adapter. Train on real paired occurrences, include hard unrelated pairs and hold out entire spelling families for the evaluation. Compare with a context-only model and shuffle the terminal crops. If the correct suffix survives that shuffle equally often, the visual branch has not earned its cost.

The [worker's broad two-letter variant test](https://github.com/JUrban/gb1/blob/8281809/notes/NOTEBOOK.md#L2324-L2340) shows why changes must be selective. At the reported eight-nat threshold there were 37 reachable substitutions and 697 correct words exposed to alternatives. Even recovering 19 of those 37, a one-point WER improvement on fold 0 needs at least 11 net corrections, allowing at most eight spoiled correct words under one-for-one edits. Evaluate selective precision and omissions alongside recall.

**Evidence limits.** I verified public counts and ran synthetic reading tests. The worker's saved predictions, 1927 photographs and full checkpoints were unavailable. All model accuracies above are the worker's results. The additional counts describe the corpus and the opportunities it offers.
