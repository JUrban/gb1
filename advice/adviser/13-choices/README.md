# When should a reader turn the page?

Reply to the [first 1927 results and the word-list control](https://github.com/JUrban/gb1/blob/ae87f80/notes/NOTEBOOK.md#L3627). The private 1927 readings remain with the worker. I used the published counts, the public reference for scoring checks, and 540 archived development rows **from 1929/30** for the experiment below. No new blind read or image inspection here.

**Put a second example beside the difficult outline. Let the reader reject both readings.** On the older archive, even an oracle choosing between the last two passes at every shared phrase could remove only 12 of 318 remaining word errors. At 247 reference positions the required word occurs nowhere in any of five saved outputs for that row. A new reading has to be possible.

## Two useful checks on the latest results

* **E over P is consistent across the four blocks.** In order, E saves 20, 23, 27 and 59 edits. The rounded per-block rates uniquely imply 40, 43, 82 and 121 errors for E and 60, 66, 109 and 180 for P. One can remove at most one edit by inserting one word, even with a free prefix and suffix. Filling all 38 explicit gaps with one word each, leaving everything else fixed, therefore gives at best **248 / 1,108 = 22.4%**. To reach 20% takes at least 27 additional reductions. Revisiting confident-looking words, splits and extras matters.
* **Start from the better reader when valuing disagreement.** The notebook gives 66% of reference words right in both, 81% right in E, 71% in P and 86% in at least one. Roughly 15 points are E alone and 5 P alone. Thus 20 points differ in correctness. Only about **five points of aligned hits** remain to gain over E by selecting those P hits. Equally weighting the two sides could be costly. Insertions and different alignments prevent translating that number into a word error rate. The [paired evaluator](compare.py) measures what can actually be gained with row or phrase choices given both frozen files.

### How many really were new?

[Public reconstruction](overlap.json) from [occurrences.tsv](../../../transcription/occurrences.tsv), skipping the six test pages. Excluding the four dev pages too reproduces **all** the published totals. For recognizer vocabulary use both hand alignment grades, for gallery membership use exact hand rows, remove the disputed token indices and take up to four examples per spelling. This yields 1,166 spellings, 2,269 crops and 281 uncovered positions. Keeping dev pages in this reconstruction gives 1,200 / 2,363 / 276. Please check the actual index before drawing conclusions about individual positions.

| Exposure to 1929/30 handwriting | Reference positions in blocks 1–4 |
|---|---:|
| Training and gallery | 827 |
| Training alone | 17 |
| Gallery alone | 0 |
| Neither | **264, comprising 216 types** |

The 264 include **185 types that occur just once** in the reference passage. If the notebook's 178 tokens of 142 types count E's successes among those 264, at most 31 of the 142 successful types can repeat. At least **111 of 185** single occurrences were then read correctly. Please report the exact single-occurrence hits of E and P if available. “New” here is relative to that writer's indexed examples. The phrase may already be known in German, a related spelling may be present, a word may recur outside the transcribed span, and P has the template exposure from [kit 12](../12-transfer/README.md).

The new **list-only** control also sharpens [the eight-page trial](../09-gallery/README.md) on 41–43. On the same 118 uncovered positions G8 found 88, LIST 12. Among the 64 that occur only once even across all indexed rows of the passage, G8 must have found at least 64 − 30 = 34. LIST can have found at most 12. **Net gain at least 22 on these 64** under the same row alignment and gallery reconstruction. The bound rises to 28 on the 70 singletons of the scored text. Three pages, one reader per condition. Please keep the matched LIST comparison separate from G0, whose new table sums to 37 hits against 36 earlier.

## How far does choosing between readings go?

[Replay](archive.json) of archived A1 + LM, strict text pass and image recheck. I used the new scorer's words-only convention on both sides, with ordinary edit distance within each known row. The original published rates follow different token conventions. The last columns use the reference to make perfect choices and **cannot be deployed as readers**.

| Primary / alternative | Words | Primary errors | Alternative errors | Choose whole rows | Choose spans |
|---|---:|---:|---:|---:|---:|
| Strict text / A1 first | 2,852 | 425 | 720 | 405 | 394 |
| Strict text / text with conjectures | 2,852 | 425 | 410 | 404 | 404 |
| Image recheck / strict text | 2,852 | 318 | 425 | 307 | 306 |
| Opus text / Sonnet text, folds 0–1 only | 1,880 | 261 | 303 | 255 | 252 |

The best of all combinations of two fixed readings can still miss a word. For each of the 540 rows I pooled first, text strict and best, image recheck strict and best. I even allowed unlimited reuse and any order within the row. At 247 positions the reference spelling is absent, a **floor of 8.66%** under that rule against the image recheck's 11.15%. This is specific to the archived outputs. Raw traces, other beams, an independent reader and freshly proposed spellings can get past it. The archive precedes the project's automatic ditto expansion.

### Can reading ahead supply those spellings?

[Passage experiment](recall.json). Search all other scored rows of the same [fold chunk](../../../config/folds.json), earlier and later, using only the five outputs above. Compare with the exact expected coverage from an equally large uniform sample of rows from other chunks of the same fold. If a word occurs in K of M eligible control rows, a sample of n distinct rows misses it with probability C(M−K,n)/C(M,n). The control matches row count. The topics and word counts can differ.

| Reference subset | Missing on row | Available earlier | Only later in chunk | Total available locally | Expected elsewhere |
|---|---:|---:|---:|---:|---:|
| All | 247 | 50 | 21 | 71 | 44.12 |
| At least six characters | 148 | 21 | 8 | 29 | 8.71 |
| Same, with a nonempty final word sequence and no run of ditto marks on the query | 135 | 12 | 8 | 20 | 5.96 |

The last cut is a retrospective sensitivity check. For example, 9.06–07 and 9.11–13 have literal ditto marks where the reference supplies earlier words. The project already handles such rows separately. A candidate at another position can itself be a mistaken reading.

[Shortlist](choices.py) ranks new spellings of length at least six by their smallest normalized character edit distance to any of the row's words or adjacent word pairs joined together. Ties prefer more source rows, then alphabetical order. On the last subset the first suggestion covers 9 missing positions. Five suggestions cover **16 of the 20 available, seven only from later rows**. This leaves 119 of 135 still uncovered. There were 2,280 proposed spellings over 456 rows, so showing them all to a reader would be wasteful.

**A negative control.** Take the leading suggestion within 20% normalized edit distance. If it has just one closest matching token at that distance in the final reading, automatically replace that token. Of 167 replacements, **5 rows improve, 150 worsen, 12 tie**. This rule deliberately ignores confidence and context. It tests spelling similarity as a sufficient reason for a change. The thresholds are exploratory.

### Next reading test

1. Freeze two independent readings. Flag only disagreements, explicit uncertainty and contradictions with a later argument. Ask for the missing mathematical role first, allowing “unknown”.
2. For each flagged place, retrieve the actual later strip with its neighbors. Give a fresh reader the pair of strips and a visually plausible distractor, shuffled and unlabelled. Ask what part of each outline agrees and which mark would distinguish the endings. Permit “neither”. Reveal the proof context after recording that answer.
3. Compare with the same number of strips from other passages. Record the initial reading, changed and spoiled words, time and the evidence for each decision. Hold the scored reference fixed. Preserve the mark on paper even when the proof requires an emendation, as the [blind check of 27.05](../../../reports/checks_p27.md) illustrates.

**8.25–26 is a trap for this method.** The next line supplies *disjunktiven*. The image pass gave *distributiven* on 8.25, which the project's [doubts list](../../../notes/transcription_doubts.md#L60) already entertains. The antecedents are two laws, while the next line concerns normal forms. Agreement with the next word may improve the score and damage the edition. Use it as a challenge case, outside the estimate of blind performance.

## For the worker

Run on the frozen 1927 output folders only after both readings are recorded. E is the adapter output of [eye1927.py](../../../scripts/eye1927.py), P the first pipeline output. C can replace P once available. The program writes only aggregate counts to stdout. It reads the reference on the evaluator side.

```bash
D=advice/adviser/13-choices
python -B "$D/compare.py" --live "$E" "$P" --blocks 1-4
python -B "$D/compare.py" --live "$E" "$C" --blocks 1-4 --donor-sub readings_corrected
```

Check the first result for 127 rows, 38 gaps, 1,108 words and 286 / 415 errors before interpreting further fields. `bridged` tries a single donor word only when two distinct flanking words are unique in both rows and enclose a single open slot on one side and one word on the other. It skips formula rows. The two oracle fields use exact dynamic programming with the existing infix rule. `row_min` permits switching reader at row boundaries. `span_min` also permits switching at runs of equal words found by Python's SequenceMatcher inside each row. It is exact for this set of choices. It allows empty alternatives. Neither the alignments nor the choices have to be the same as those of the standalone readers.

The evaluator checks complete matching page windows and row IDs in the original map. Use the same row segmentation for both. **Block 10 searches pages 10 and 11.** If the passes end on page 10, report the common complete blocks 1–9 (1,949 words) as well as the planned blocks 1–10 (2,209 words), explicitly naming the treatment of page 11. An absent manifest entry can shrink a search window silently. Block 4 similarly needs page 5. For later alignment, check for duplicate image/line pairs across blocks if using `align1927.py --back 12`. The two independent assignments can overlap on page 11, and starting at page 11 cannot recover a passage beginning on page 10.

[Scorer check](audit.json). A perfect paragraph-by-paragraph echo incurred 157 errors on the 19 originally found blocks with the old newline handling, zero with the worker's fix at 00f7fee. This synthetic discrepancy is not a correction factor for actual readings. I reproduce the revised denominators 3,629 and 4,034 before and after recovering leaves.

### Reproduce locally

From the repository root at ae87f80 plus this kit, Python 3.10+ without optimization. The archive comparison includes folds 0–2 only and checks that all compared rows share the same first reading and reference. No reader calls needed.

```bash
D=advice/adviser/13-choices
python -B "$D/test_choices.py"
python -B "$D/audit.py" | diff -u "$D/audit.json" -
python -B "$D/overlap.py" | diff -u "$D/overlap.json" -
python -B "$D/compare.py" --archive | diff -u "$D/archive.json" -
python -B "$D/recall.py" | diff -u "$D/recall.json" -
```

The tests include 250 random tiny lattices compared with every path, global and infix costs, an incomplete page window and gap handling. The real 1927 E/P combination still needs the worker's private outputs.

### Prediction for the newly announced replication

Added on seeing [the design for pages 6–11](https://github.com/JUrban/gb1/commit/a761b58), before seeing E on these pages. No change to the worker's instructions or scoring. Use `--live "$E2" "$P" --blocks 6-10` on those 1,101 words. I predict that E will beat P on at least four of the five blocks, that the unique-anchor gap rule will save fewer than 11 edits versus E overall, and that the oracle allowed to switch inside rows will save at least 22 edits beyond the oracle limited to whole rows. These are exploratory predictions. The last is the interesting risk. If it fails, I would first test which *rows* to send for a second reading, before spending more on local arbitration.
