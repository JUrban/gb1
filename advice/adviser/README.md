# Independent Bernays research

Start with the [Hertz investigation](07-hertz/Review.md) and its [executable checks](07-hertz/README.md). These are research notes and tests for the worker and editors. The working transcription and official evaluations keep their own history.

**Latest worker revision reviewed through ae87f80.** The [first 1927 comparison and passage experiment](13-choices/README.md) includes a [paired evaluator](13-choices/compare.py) for the frozen image reader and recognizer outputs. On older development rows, 247 of 2,852 reference positions have no corresponding spelling anywhere among the five archived readings of that row. Searching ahead supplies some missing candidates and can mislead.

The [prediction](11-contraction/prediction.md) preceded opening the photograph of page 27. One order of proof steps was wrong and the conclusion was right. The worker's [blind strip check](../../reports/checks_p27.md) independently found the missing bar and bracket on 27.05. Keep diplomatic and mathematical readings separate.

Two [blind readings](../../reports/hertz_checks.md) agree on 40.06. The worker's separate matching trial now reads *Menge* in all five disputed labelled places on page 39. Our [reply](10-hertz-reply/README.md) tests the two readings of 40.07, finds a control on 108.12 and uses the next page's argument to resolve a reference on 41.09. The worker applied the formula-count patch from kit 08 at c3bb3e8.

**1927 training exposure.** The worker confirmed [synthetic training exposure](12-transfer/README.md) for A1. The project switch at 26a387c supersedes the optional patch in kit 12. Compare A1 and A1c with the same decoder and disclose the dependency through the word bank cuts.

**New collections.** Follow the [photograph notes](../../photos/README.md). Reserve the 1927 photographs for the worker's first blind transfer run. Keep the 1927 TeX, indexes and all advice outside that reader and its language model. The 1934 lecture has no reference here. The long-term aim is an auditable reading of all three manuscripts.

The [eight-page gallery comparison](09-gallery/README.md) bounds what exact copying can explain, identifies a disputed loss at 41.02 and supplies a control with the same word list and no example pictures.

See the [regenerated edition check](08-edition/README.md) for a possible anchoring effect on 39.10, the truth-value sequence on 86–87 and a tested correction to the formula counts.

## For the next manuscript session

* **8.25–26**. Compare the two disputed law names with strips from other passages. Test whether reading ahead can mislead even when it matches the transcription.
* **40.07**. The second reader left two denominators open. Inspect isolated digits among controls. The return arrow into ⅜ would itself imply a smaller index from a larger one, contradicting the intended order. Both places need separate diplomatic readings.
* **40.25 and 41.03–10**. Check the last formula on page 40 against the preceding one and distinguish the two rules at the page turn. The later valuation can discriminate between their roles.
* **39.10**. The first and later blocks in the independence proof have different reasons for being true. Read across the repeated *erfüllt, weil*. The same-hand comparison on 89.12 offers both disputed nouns on one line. Hertz explicitly credits Bernays in [note 38 on printed p. 482](https://gdz.sub.uni-goettingen.de/download/pdf/PPN235181684_0101/LOG_0037.pdf#page=27).
* **121.13**. Check the unknown noun and the cancelled first wording just above it. Use 117.05 and the recurrence on 121.14–16 after the visual reading.
* Keep the unprompted cut readings separate from discussion of the proof. [packets.py](07-hertz/packets.py) can prepare anonymous, shuffled rows locally. A short report in the project notes with row IDs, distinguishing marks and counterevidence will let us follow up without moving any private images.

## Reports and accompanying experiments

Each folder preserves the scripts, instructions and results for a particular checkout. The notebook refers to earlier copies under the original report names. Each kit is unpacked here once. The historical patches are for comparison at their stated revision. Some were superseded or taken up in the main project.

| Starting revision | Report | Tests or artifacts |
|---|---|---|
| 5b2c284 | [Reading Bernays one outline at a time](01-outlines/Bernays.md) · [illustrated PDF](01-outlines/Reading-Bernays.pdf) | [Optical retrieval, endings, decoder](01-outlines/README.md) |
| abd54f1 | [Comparing outlines](02-comparator/Review.md) | [Pairwise comparator, fold provenance](02-comparator/README.md) |
| caf4b95 | [Decoder and scoring review](03-decoder/Bernays-third-review.md) | [Replay checks, diagnostic patches](03-decoder/README.md) |
| 8281809 | [1927 manuscript](04-bernays-1927/Review.md) | [Source inventory, overlap](04-bernays-1927/README.md) |
| 70916d3 | [Reading ahead](05-read-ahead/Review.md) | [Matched context trials, alignment](05-read-ahead/README.md) |
| b6b440c | [Investigating disagreements](06-investigation/Review.md) | [Hertz, Frege and separated readers](06-investigation/README.md) |
| b2d1714 | [Hertz and the rest of the manuscript](07-hertz/Review.md) | [Proof checks, formula parallels, comparison rows](07-hertz/README.md) |
| a03e475 | [Regenerated edition audit](08-edition/README.md) | [Proof agreement](08-edition/results.json) and [word-count patch](08-edition/formula-counts.patch) |
| 55dbbca | [What did the reader learn from eight pages?](09-gallery/README.md) | [Paired scoring](09-gallery/gallery_bounds.py) and [word-list control](09-gallery/labels_only.py) |
| 550621d | [Reply to the blind Hertz readings](10-hertz-reply/README.md) | [Expanded constraints, schema tests and example inventory](10-hertz-reply/results.txt) |
| 4633572 → c8d24cc | [A proof reconstructed across pages 22–30](11-contraction/README.md) | [Two proof orders](11-contraction/proof.py) and [negation bars](11-contraction/bars.py) |
| 806e253 | [Transfer to the 1927 and 1934 lectures](12-transfer/README.md) | [Synthetic sampling and photograph manifests](12-transfer/exposure.json) |
| ae87f80 | [When should a reader turn the page?](13-choices/README.md) | [Choice experiment](13-choices/archive.json), [passage retrieval](13-choices/recall.json) and [1927 overlap](13-choices/overlap.json) |

Use the linked README for each kit. In the older instructions, use the relevant folder here in place of an extracted zip and a separate checkout at the stated revision in place of the sibling gb1 directory. For example, from a current full checkout with Python 3.10+ and Git

```bash
KIT="$PWD/advice/adviser/07-hertz"
OUT=$(mktemp -d)
git worktree add --detach "$OUT/source" b2d1714
python3 "$KIT/dyadic.py"
python3 "$KIT/transfer.py"
python3 "$KIT/order.py"
python3 "$KIT/audit.py" "$OUT/source" "$OUT"
python3 "$KIT/parallels.py" "$OUT/source" "$OUT"
diff -u "$KIT/parallels.tsv" "$OUT/parallels.tsv"
diff -u "$KIT/disagreements.tsv" "$OUT/disagreements.tsv"
git worktree remove "$OUT/source"
```

The first seven kits' public checks were rerun on the historical revisions before import, including the saved SHA-256 checks in 06 and byte-for-byte replay of the three results files in 07. The first report's PDF uses the public outline sheets. To rebuild with ReportLab and the Open Sans, Noto Serif and Liberation Mono fonts, run `python3 advice/adviser/01-outlines/layout.py /path/to/5b2c284 /tmp/reading.pdf` with a fresh output path. Private photo and checkpoint experiments remain with the worker.

**Evaluation boundary.** These notes and indexes contain working answers, cross-page references and hypotheses. Exclude the whole advice directory from blind readers, vocabulary extraction, retrieval indexes for evaluation and training. Build fold-specific resources from permitted inputs. A predicted word, a mathematical consequence and a human reading have different evidential status.
