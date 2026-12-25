# A new final s is usually visible. How often could it change a reading?

**What I would tell a reader.** When two interpretations differ in a final s, check the right edge against examples on other stems. This is real evidence in the 1929/30 hand. The most useful place to apply it is a scholarly doubt like [Zahlseins](../39-zahlsein/README.md). On the older 532-row development archive a perfect s checker could fix only **one of 313** errors after the last reader. For improving that score, investigate final n first.

[Registered test](plan.md) · [summary](results.json) · [every pair](pairs.tsv) · [sensitivity](sensitivity.json) · [opportunity counts](ceiling.json)

## Recognising a difference in two pieces of handwriting

Given both word locations and the two spellings, which example on different pages has the extra letter? No example of either spelling enters that comparison’s training data. The model cannot use either page fold. It can see the same ending on other words. Each of the four models learns a single direction of change. These are previously studied development pages.

The main number is the mean fraction correct with equal weight for each spelling pair. In the pooled column each comparison gets equal weight. The last column compares the right edge’s score per spelling pair with chance, giving counts above, at and below .5. Individual comparison ties count half.

| Extra letter | Scored pairs | Comparisons | Right edge | Left edge | Fixed thickness ratio | Size | Right pooled | Above / at / below |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| s | 37/37 | 1,737 | **.829** | .622 | .762 | .611 | .678 | 33 / 0 / 4 |
| s excluding *eine/eines* throughout | 36/36 | 1,323 | **.826** | .634 | .755 | .629 | .648 | 30 / 2 / 4 |
| n | 71/75 | 3,771 | .698 | .609 | .457 | .592 | .871 | 49 / 4 / 18 |
| e | 56/61 | 1,632 | .571 | .461 | .505 | .489 | .352 | 33 / 5 / 18 |
| r | 20/20 | 823 | .577 | .511 | **.766** | .480 | .586 | 9 / 4 / 7 |

The s result clears both planned thresholds (.65 and a .08 advantage over the left). It beats the left on 20 spelling pairs, ties on ten and loses on seven. With base length at least five the corresponding right-edge means for s, n, e, r are .836, .697, .544 and .533. Removing *eine/eines* from training as well gives .832 for the 32 long s pairs. The other three models train separately. The untrained ratio is particularly strong on r even though the fitted direction is poor. This matters when distinguishing **which** letter was added. A heavy ending alone cannot tell s from r.

**Small samples.** The 193 pairs draw on 1,336 word positions on 103 pages. The selector succeeds at 1,300 positions on 102 pages, using 1,299 different components. Two positions on 37.15 select the same component (*durch* and *den*, used for different endings). In 21 of the 37 s pairs the rarer form has only one usable instance. One n pair loses a side to segmentation. Three n and five e pairs occur together only on the same page. No contest lacked training pairs. The training range for s was 17–36 pairs. Counts for both sides, unmatched cases, training support and per-pair scores are in the TSV. These are repeated comparisons, with related vocabulary, reused signs and overlapping training data. Do not read 1,737 as independent trials.

**Why the averages disagree.** *Formel/Formeln* supplies 2,547 of the 3,771 n comparisons and scores .978. *Variable/Variablen* scores .483. *ein/eine* supplies 914 of 1,632 e comparisons and scores just .159. *das/dass* supplies 871 s comparisons, scoring .566. These are spelling relationships. A grammatical relation is not assumed. In a follow-up chosen **after** seeing the counts I removed base forms ending in *formel* from both training and testing. The n mean fell to .632 vs .565 on the left, pooled .611. Removing bases ending in *eine* or *das* left the s mean at .832. See [sensitivity41.py](sensitivity41.py).

## How many errors are even within reach?

Allow the reader to keep each emitted word, remove one of these letters or add one, with a minimum base length of three. Exclude *ein/eins* because the one labelled example is doubtful. Find the minimum word edit cost against the reference over all combinations, including the option of making no changes. The indexed condition allows only the 193 gallery pairs. The other condition even permits spellings we have never seen. This assumes perfect choice, including knowing when to leave a word alone. No extra word, movement, change to a stem or substitution of one ending for another is permitted.

| Archived stage | Errors on 2,796 words | Removable with any of the four | Within indexed pairs | s | n | e | r |
|---|---:|---:|---:|---:|---:|---:|---:|
| First reading | 709 | 109 | 84 | 9 | 58 | 35 | 7 |
| Text pass, strict | 419 | 64 | 35 | 0 | 36 | 16 | 12 |
| Image pass, strict | 313 | 61 | 33 | 1 | 32 | 16 | 12 |

Each of the four rightmost columns allows just that letter without a vocabulary restriction. The 33 remaining indexed opportunities split into 0, 13, 14 and 6. This is a ceiling on one kind of edit for [the 532 development rows](../33-echoes/README.md), with whole-row alignment. It says nothing about actual achieved error reduction. It does suggest a stronger test. Hide the proposed ending on a row with a real mistake, give the reader the current clause and one later sentence, and ask which *other* word would determine case or number. Test on correct readings too. A model that knows *Formeln* from an outline might still undo a correct dative expansion elsewhere.

## Reproduction

Use [the handoff commands](../HANDOFF.md#restart-from-a-full-checkout) for Python 3.12 and the private gallery and inventory. Run in this folder, with `O` set to the same private directory. The first command that writes an array requires a fresh filename. The advisory papers, comparison labels, keys and outputs must stay outside the input to any independent reader.

```bash
set -eo pipefail
umask 077
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B -m unittest -v
python -B marks41.py "$O/search.npz" "$O/census.npz" "$O/final41.npz" --jobs 3
python -B endings41.py "$O/final41.npz" --details "$O/detail41.tsv" | diff -u results.json -
diff -u pairs.tsv "$O/detail41.tsv"
python -B ceiling41.py "$O/final41.npz" | diff -u ceiling.json -
python -B sensitivity41.py "$O/final41.npz" | diff -u sensitivity.json -
```

[marks41.py](marks41.py) uses the kit 28 gallery exclusion at 22.20 word 10 and all six reserved-page exclusions. It selects the widest qualifying component with centre inside the horizontal word interval as in kit 39, then verifies its row, bounds and area on the newly segmented page. The three known segmenter warnings recur. Eight equal-width bins integrate the last 40% of columns by fractional pixel overlap, or the first 40% in the control. Features are mean top, bottom, thickness and enclosed pixels as fractions of component height, plus mean vertical run count. Size uses pixel width and height. Ratio is the unchanged kit 39 measurement.

[endings41.py](endings41.py) excludes overlapping spellings and both query folds before fitting. Compute the mean extended-minus-base feature difference with equal weight per remaining training pair. A dot product on standardised features amounts to dividing this difference by the training variance of each feature, then applying it to the raw query difference. Discard constant coordinates. The ratio control simply orders by the fixed statistic. [ceiling41.py](ceiling41.py) uses the earlier edit oracle with both boundaries charged.
