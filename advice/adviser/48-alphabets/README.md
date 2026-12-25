# How far does a confirmed letter carry?

**Ask about one formula at a time.** A page-wide dictionary for capitals fails badly on Bernays. On 65, copying the alphabet of the first A to the other As would make 27 errors. Even a single row on 41 uses a different A on each side.

On separate pages I got **12 alphabet errors in 569 unasked capitals** by copying a confirmed first capital within each expression. Treating the E in (Ex) separately reduced that to six. All six are on 119, where the distinction changes the interpretation of the mathematics.

This is a conditional experiment. I supply the correct letter identities, positions, expression boundaries and one correct alphabet decision per eligible expression. It measures what a successful recognition could tell us **about other positions**. These figures are not OCR accuracy. No benchmark, edition or reader default changed.

## What the H6 readers could compare

[First plan](plan.md) · [counts](transfer.json) · [H6 worker results](https://github.com/JUrban/gb1/commit/75f0cc4) · [local comparison](../44-local-qwen/h2/h6.md)

The worker's observation holds even after splitting the six pages between readers. **All 12 page portions** inside the two 23-row packets contain both plain and Fraktur capitals. But for only **70 of 166 occurrences** could the reader see the *same base letter in the other style* in that part of the page. The count rises to 139 if the reader consults the whole packet, falls to 13 in an isolated row and to zero inside one formula. The ten examples in the notation sheet contain both forms for 133 of the 166 target occurrences. These are opportunities in the typed material. I have no record of which examples a model consulted.

I reconstructed the 46 rows and all 76 marked positions from the six public German files and alignments. There are 109 Fraktur and 57 plain capitals, in 66 expressions. For each group ask for its first capital in physical row, mark and symbol order. Copy just its alphabet. The guide baseline assigns the most frequent style of that letter on the [sheet](../../../config/notation/notation.md), using plain for ties and unseen letters.

| Ask once per | Checks | Errors on unasked capitals | Guide errors on those positions | Formulas with an error |
|---|---:|---:|---:|---:|
| Page | 6 | 112 / 160 | 76 | 39 |
| Page and base letter | 26 | 51 / 140 | 66 | 27 |
| Page and base letter inside a packet | 45 | 36 / 121 | 53 | 23 |
| Row | 39 | 10 / 127 | 60 | 6 |
| Row and base letter | 84 | 6 / 82 | 42 | 4 |

My prediction for page and letter failed on both error criteria. Even choosing a single best style in hindsight for each such group leaves 21 wrong. Choosing one exemplar uniformly per group gives 28.93 expected mistakes. The first exemplar was particularly bad. After excluding the entire expression containing each confirmation, the page-and-letter rule still makes 51 errors on 135 positions. The row rule makes 9 on 55.

**Read the photographs by region.** On [41.04–05](../../../annotations/align/p041.txt) the left schema has a rounded initial letter and the right-hand instance has a crossed A. On [65.05](../../../transcription/de/p065.md) the two Fraktur pairs are followed on the right by a double bar over a crossed A, then a second crossed A. The transition is inside the physical row. These observations were made with the labels known.

## Test on different pages

[Follow-up plan](expression-plan.md) · [counts and sensitivity](expression.json) · [photo predictions](exceptions.md)

Only two of the 66 H6 expressions with capitals use both styles. Both contain the binder (Ex), so I fixed a second rule after the H6 analysis. Assign plain to E when enclosed with one lowercase variable, confirm the first remaining capital, and copy that choice to the others. The expression boundaries and the E test use no style labels. The perfect confirmations come from the transcription.

I took all 91 remaining eligible singleton page files after the exclusions in the plan. Of 535 dollar-delimited spans, 45 use unsupported commands, 167 have no capital, 88 have one and **235 on 40 pages** have at least two. The project normaliser independently agreed on the capital sequences of all 490 supported spans. Editorial spans need not correspond to complete mathematical statements. The target and sheet pages are absent, as are the six reserved leaves. Other development questions have used some of these pages.

| Check on the 235 expressions | Errors / unasked positions |
|---|---:|
| Always plain, first position excluded | 40 / 569 |
| Copy first capital | 12 / 569 |
| Rotate confirmations within page, mean | 41.21 / 569 |
| Copy first, score only *other* base letters | 11 / 375 |
| Same other-letter test with rotation | 29.35 / 375 |
| Separate (Ex) and copy first remaining capital | 6 / 569 |

Each page contributes the mean over all cyclic offsets of its confirmed labels, including zero. The **entire** advantage over rotation occurs on the ten pages where the first capitals vary in style. There the result is 11 errors in 159 against 40.21 expected. Rotation makes no change on the other 30 pages. This control is descriptive. All 235 correct confirmations are supplied even on pages where one style dominates.

The two copying rules query different positions. On the **554 unasked by both**, the improvement is smaller, eight errors to six. On the 46 multi-capital H6 formulas that suggested the rule it is one to zero on 99 common positions.

**Error propagation matters.** In the new sample 740 of the 804 capitals are plain. Including the confirmations, the (Ex) rule would average 44.15 mistakes if each confirmation had a 5% probability of flipping. Always writing plain costs 64. If the confirmed position is free under both policies, that comparison is 32.4 against 36 on the remaining positions. The latter advantage vanishes at **5.68%** uniform flip probability. A reader prone to a systematic mistake in long formulas could do worse. No error probability was estimated from actual reader outputs.

## Why 119 breaks the rule

[119.16](../../../transcription/de/p119.md) introduces **𝔄(A,B)** and immediately identifies A and B as formula variables. The photograph shows an oval with a return stroke in front of the parenthesis, a crossed A inside it, and another crossed A where the variables are named. Blindly copying the first alphabet gets **both arguments wrong**.

On 119.19–20 Bernays quantifies over X and Y. The head of 𝔄(X,Y) retains the oval form on both sides of each equivalence. Copying the alphabet of X or E loses the two heads in each line. The initial bars appear over the first binder, with the right-hand bars over the formula application. A diplomatic transcription should record those physical extents. The first connective on 119.19 is overwritten. Compare [the two roles of A on 114](../38-binding/README.md).

**Next test.** Before committing to a reading, separate binders, formula heads and their arguments. Ask a reader to identify the first clear exemplar of each role, then look for contrary ink in the remaining occurrences. Include mixed and uniform formulas. Compare against the same number of confirmations chosen by position alone. Hold 119 out of any success claim since it supplied the diagnosis.

## For the local worker

[The audit](audit48.py) checks whether copying *the reader's own* first eligible alphabet would help on frozen H6 answers. Missing answers remain missing. It keeps the actual symbols and order, changes only styles on outputs with at least two eligible capitals and leaves script-bearing cases alone. It counts strict repairs, breaks and changes that stay wrong. `possible_repairs` counts wrong outputs that could become exact by choosing one of the two styles with the (Ex) exception. `possible_without_change_signal` counts cases where the reader was internally consistent and still got that choice wrong. This last count tests whether a disagreement detector could even see the problem.

After the worker's [freeze and replay](../44-local-qwen/h2/h6.md#regeneration-on-the-local-host), run from this folder in an evaluator checkout. The script calls the official replay gate, checks the public reconstruction against the six original capital sequences and insists on the same baseline exact counts. I tested the comparison with artificial responses, including all-unknown replies. I did not have the private answers.

```bash
python -B audit48.py --data "$DATA" --packet "$PRIVATE/marked-packet" --out "$PRIVATE/marked"
```

## Reproduce here

Python 3.12 and Pillow for the public counts. For the optional private strips use [the photo dependencies](../16-headings/README.md#reproduce-locally). The project alignment loader may emit resource warnings under `unittest`. No model, key export or network request is needed for these commands.

```bash
set -eu
umask 077
O=$(mktemp -d)
python -B -m unittest -q
python -B transfer48.py > "$O/transfer.json"
diff -u transfer.json "$O/transfer.json"
python -B expression48.py > "$O/expression.json"
diff -u expression.json "$O/expression.json"
python -B review48.py "$O/photos"
```

[Capital extraction](letters48.py) uses the six named Markdown exports, their alignments and the committed manifest. [Group transfer](transfer48.py) accepts optional `--data "$DATA"` to compare the reconstructed sequences to the local projection. [Expression tests](expression48.py) include all eligible spans as defined in the second plan. [The private image helper](review48.py) recreates the four visual comparisons without writing inside the repository.
