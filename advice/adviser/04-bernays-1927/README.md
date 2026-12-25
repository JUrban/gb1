# Worker handoff for 8281809

Read Review.md for the findings. These scripts require Python 3.10+ and a checkout of [JUrban/gb1](https://github.com/JUrban/gb1/tree/828180901d8656856e3fd117f4ec7bd6d44a5594). They import modules from that checkout. No GPU, network, external Python packages or changes to the checkout are required. Run from the repository root with KIT set to the absolute path of this extracted directory.

## Public source audit

```bash
KIT=/path/to/gb1-fourth
OUT=$(mktemp -d)
python "$KIT/source27.py" . "$OUT"
diff -u "$KIT/inventory27.csv" "$OUT/inventory27.csv"
diff -u "$KIT/overlap.json" "$OUT/overlap.json"
python "$KIT/test_review.py" .
```

The generated blocks27.jsonl contains normalized text, per-paragraph parser tokens and flags, and TeX line ranges. The kit ships aggregate results only. The text is for finding candidate segments. Inspect the tokens and photos before training. Do not join spans across TBC, omissions or page jumps. Use the original TeX for footnotes. Photo hints are provisional. “Unflagged” means no token flags for addition, cancellation, uncertainty or editorial supplementation. This cannot detect all editorial issues.

The overlap matrix rows are old frequency bins 0, 1–2, 3–9 and 10+. Columns are the bins after adding 1927 occurrences. The illustrative figures assign observed two-fold average recall to each new bin. The test pages have no role in the counts. The local comparison uses another aligned line from the same predefined chunk, including approximate rows. Orthographic relatives share a prefix of at least four letters after removal of zero or one ending from each word, chosen among e, en, n, s, es, er and em. This is intentionally a weak spelling heuristic.

## First check on the worker's saved blind readings

```bash
python "$KIT/audit_readings.py" . data/cv/a1_lmb --folds 0,1 > "$OUT/a1-first-two.json"
```

The official word totals should read 351 lines, 2,154 reference tokens and 630 word errors for the notebook's first two folds. Use original cv.py read outputs, before any reranking. To compare a second complete arm, supply --second with its own reading directory, and replace the example path below.

```bash
python "$KIT/audit_readings.py" . data/cv/a1_lmb --folds 0,1,2,3,4 --second /path/to/second/arm > "$OUT/paired.json"
```

* Totals use raw whitespace tokens with punctuation. For the other metrics, strip nonletters per token and align those sequences by minimum word edits, then most matches, with a deterministic tie break. This may differ from the unpublished fold_errors.py. A top-20 match means at least one aligned hit at that reference position. It is an optimistic per-token union.
* top1_hit, miss_but_in_20 and miss_all_20 partition reference occurrences. miss_all_20_greedy_hit is a subset of the last. form_absent_anywhere_in_20 is stricter, checking spelling absence on the entire line, with form_absent_but_greedy_hit the corresponding subset read correctly at the aligned position by greedy CTC. Greedy must be in the same character scheme as the reference. Do not use reduced-sign output for this comparison.
* The four zero_partition groups are mutually exclusive. zero_with_pilot and neither_has_spelling_relative are diagnostic subsets. Use reference-based groups only for retrospective analysis. The second arm adds fixes and spoiled words, top-20 gains and losses and raw changes. Insertions affect official WER, so position-level counts will not necessarily sum to the WER change. Verify matched LM, decoder, folds and training conditions independently.
* Tests use real public references with artificial blank and perfect predictions, and exhaustive small alignments. No model result is simulated in the report.
