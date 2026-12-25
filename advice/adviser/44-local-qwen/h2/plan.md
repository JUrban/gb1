# Independent H2 control on already annotated 1929/30 images

[For Alice](../h-review.md) · [Plan H](https://github.com/JUrban/gb1/commit/a31d1a6)

A larger local diagnostic while Alice develops the H2 scorer and pilots. Take **every physical row** on the seven pages named by the existing [formula annotation folder](../../../../annotations/formulas/README.md), 40, 49, 73, 78, 86, 110 and 111. These are familiar development images. The word and symbol annotations were made by image readers and may be wrong. No 1927 references, reserved 1929/30 pages or 1934 images enter. This does not replace Alice's controls on 27, 40 and 41.

* Use the original private colour row strips, one image at a time, shuffled by filename digest, no page or row number visible to the model. Ask the same local Q5 with projector for an ordered list of ordinary written mathematical or longhand stretches. Supply only the general conventions, no key, neighbouring reading, recogniser output, examples from the page, or explanations. Preserve visible mistakes, scope and doubtful signs. Empty output for shorthand alone. Greedy with thinking off, 1,024 completion tokens, two slots. Retry a truncated reply once at 2,048. Record failures. Freeze all replies before opening the TSV files.
* Test the scorer on synthetic material before the run. Compare only within the given physical row. Strip TeX presentation spacing and sizing directives, use a small explicit table of symbol aliases, keep command boundaries, scope braces, printed delimiters, negation, super/subscripts, cancellation and order. Never evaluate TeX or repair malformed grouping. Report exact matching expressions in order, missing and extra expressions and nonidentical replacements. Also report edit distance on concatenated symbol tokens per row, retaining grouping but dropping the boundaries between expressions. A missing expression contributes all its symbols. On unannotated strips retain the reader result without scoring.
* Primary is exact expressions recovered out of all reference expressions. Report expression precision too. Break out high-confidence formula-only rows, mixed rows, and extra detections on rows without reference expressions. Show full totals and flag uncertain labels. Predict less than 50% exact overall, with higher recall on high-confidence formula rows than on mixed rows. These are tests of reading at known row addresses and of compatibility with an annotation convention. No use to update the edition or overwrite the draft transcription.

## Replication

Start with the [pinned server](../runtime.md), a fresh private directory named by `H2` and the 1929/30 data directory named by `DATA`. Keep the private results out of the checkout.

```bash
set -eu
umask 077
D=advice/adviser/44-local-qwen/h2
(cd "$D" && python -B -m unittest -q test_symbols && python -B exhaustive.py)
python -B "$D/read.py" --data "$DATA" --out "$H2"
sha256sum "$H2/frozen.json" > "$H2/answers.sha256"
python -B "$D/evaluate.py" --data "$DATA" --out "$H2"
sha256sum -c "$H2/answers.sha256"
```

[The comparator](symbols.py) credits the longest common subsequence of exact expressions per row, then minimises edit operations among paths with that credit. For instance, reversing two different formulas earns one exact match, one missing and one extra. Merging two expressions into one loses exact credit even when the concatenated symbol distance is zero. Unknown commands remain literal tokens. Braces that affect only TeX grouping are deliberately retained too, so different TeX renderings of the same visible expression may disagree.

[Independent enumeration](exhaustive.py) checked all 14,641 pairs of sequences up to four expressions over a three-item vocabulary, with explicit subsequence sets, conservation of expression counts and an independent string edit distance. Five additional tests cover symbol aliases, negation scope, unmatched brackets, empty rows and preventing credit across row boundaries.

## Parsing note after reader freeze, before counting matches

The first evaluation stopped on the very first annotated row. The [format description](../../../../annotations/formulas/README.md) says every ordinary stretch is enclosed by dollar signs. In the actual data some punctuation, digits, longhand letters and cancellation wrappers occur outside those delimiters. Some F and M rows have no delimited expression at all. Page 40 has annotations for only five of its 26 strips.

Use the explicit dollar pairs as the only reference expression boundaries. Do not silently convert the other stretches into reference formulas. This can count a valid reading of ordinary longhand as an extra detection. Report the full 154 annotated rows and a sensitivity excluding rows with anything besides whitespace, shorthand placeholders or separator punctuation outside math, and excluding F or M rows without any marked expression. Make no changes to the images, reader, predictions, labels or comparator.
