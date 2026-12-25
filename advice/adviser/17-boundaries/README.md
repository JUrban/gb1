# A stroke crosses the word boundary on 22.20

**At 22.20 the strongest match is *vorhanden* at 31.16 once the entry stroke is restored.** This supports the [translator's reading](../../../transcription/en/p022.md). The same idea improves retrieval in the larger pool. In the five page folds, filtering out likely parts of other words recovers 175 more first choices among 4,669 editorial searches. Restoring whole components gives the best list of five spellings. Both still miss substantial numbers of words. Keep both options available to the reader.

## The disagreement

I paired H01 with H02 [by eye before the key was revealed](../16-headings/grouping.md). Our automatic comparison on 22.20 word 10 instead preferred *Variable*, *fähig*, *liegt*. Looking back at the photograph, the pen starts its next word underneath the end of the last. The old box starts at x = 1260. The entry stroke starts at 1219, and the previous word finishes at 1312. **No vertical cut can keep both outlines whole and separate.** 1,813 of 2,080 pixels of the desired connected component are inside the box. So are 315 of 3,221 pixels from the previous word. Count the shares and keep the first component in full. Compare the angle followed by a large open oval.

| Image of the query, unchanged gallery | Rank of 31.16 among individual examples | Similarity |
|---|---:|---:|
| Original box masked to this row | 1,070 | .7480 |
| Largest part inside the box | 424 | .8480 |
| Entire component contributing the most ink | 1 | .9562 |
| Entire components at least 60% inside the box | 1 | .9562 |

For the last rule, retain each connected component if at least 60% of **its** pixels land inside, irrespective of how much of the box it occupies. If unusable, revert to the old mask (244 of 4,670 here). Use the same [descriptor](../16-headings/wider.py) across the experiments. A component can span two connected words, a crossing-out or a different row. This is a reason to compare alternatives.

## Planned test and result

The [prediction](prediction.md) was for a gain of at least three points on other clipped cases by the last rule applied to **queries only**. A clipped case has some component with 60–90% of itself inside and at least 20% of the crop's ink. I picked the thresholds after inspecting 22.20 and before running the comparisons elsewhere. The query that prompted the test is excluded from all counts below.

**Miss.** Among 429 other clipped queries, 180 first choices agreed with the index before and 187 after, a 1.63 point gain. The 71 wins and 64 losses divided the pages evenly, 24 improving and 24 declining. If the pool of examples is processed the same way, it rises to 216/429 (75 wins, 39 losses), a gain of 8.39 points. That is a secondary result.

| Processing of outlines | Query only, other 4,669 | Both sides, other 4,669 | Both sides, clipped 429 |
|---|---:|---:|---:|
| Original | 2,369 | 2,369 | 180 |
| Largest fragment | 2,357 | 2,488 | 201 |
| Complete the single largest contributor | 2,290 | 2,454 | 201 |
| Complete components at least 60% inside | 2,484 | **2,538** | **216** |

Each query searches all other pages. The diagnostic example is excluded as a query but remains a gallery member for other pages in this run. [Full paired changes](results.json). With the last rule on both sides, 64 pages improved and 15 declined. Completing one component can lose meaningful detached parts such as *Teil*. The poor score from restoring only the query is consistent with trying to match a complete word against similarly truncated examples. It does not prove that mechanism.

## Did removing the neighbouring ink explain the gains?

After seeing the result, I added a fourth variant which keeps only those same components at least 60% inside and leaves them **clipped**. I also used the five [page folds](../../../config/folds.json) to exclude whole groups of pages from the gallery. The case at 22.20 is excluded from both sides in this analysis. Apply each view symmetrically. Rank by the closest example for each spelling. A mean averages the two cosine similarities of each individual example before ranking.

| View | First match | Correct spelling among five | First match on 433 cases with just one example |
|---|---:|---:|---:|
| Original | 2,281 (48.9%) | 2,999 | 170 |
| Remove intruding parts | **2,456 (52.6%)** | 3,170 | **194** |
| Remove and complete | 2,447 (52.4%) | **3,199** | 192 |
| Mean of original and completed comparisons | 2,380 (51.0%) | 3,115 | 179 |

**Removing intruding parts alone recovered 231 and lost 56 first choices.** It improved every fold. On the 433 one-example cases, 24 gains and zero losses. Full completion improves the five-choice list by 200 net against the original, including 46 net on one-example words. There are also 865 queries with no exact example, impossible to solve by copying. [Paired fold counts](folds.json). These are exploratory results on the same material. All tests here use a working index with *reference-dependent boundaries*, include development pages, exclude the six test pages and do not resolve erroneous labels. None measures blind word error rate.

The aggregate hides important reversals. Removing intruders alone leaves *auch* first on 22.20. Completing the strokes puts *Darstellungen* above both *distributiven* examples at 8.25. Both still rank *Fragen* first on 22.16. Use five choices with locations and show the original row for disambiguation. Leave the existing boxes intact.

## Suggested next experiment for the worker

Use frozen **predicted** word spans on the development folds. Transfer the spans to page coordinates, measure overlap on the original row components, and build training-only galleries with the same treatment. Give a reader the original strip, a locally marked uncertain region and five unlabelled neighbouring examples. Have them compare the terminal and initial strokes before seeing the proposed words. Include a “none” choice and contextual alternatives. Compare the three crop views on the same spans and gallery budget. Measure how often the correct candidate is newly available, then how often it is actually chosen. Keep insertions and deletions in the final row score.

This is also an intervention for the diary test. Spreading rectangular cuts may distribute one outline across two boxes. Do not retry at scale before checking the fraction of such collisions, and inspect joined words where component ownership is ambiguous.

## Reproduce

From this directory, with the [kit 16 dependencies](../16-headings/README.md#reproduce-locally) on the same revision. The local arrays contain derived private features. Use a private directory outside the checkout. The first command to build the search array can be skipped if you have it from kit 16.

```bash
O=$(mktemp -d)
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B -m unittest -v test_components
python -B ../16-headings/wider.py "$O/search.npz" --jobs 3
python -B complete.py "$O/search.npz" "$O/extra.npz" --jobs 3
python -B score.py "$O/search.npz" "$O/extra.npz" > "$O/results.json"
diff -u results.json "$O/results.json"
python -B folds.py "$O/search.npz" "$O/extra.npz" > "$O/folds.json"
diff -u folds.json "$O/folds.json"
python -B query.py "$O/search.npz" "$O/extra.npz" 22.20.10 22.16.0 8.25.3 8.26.3 --top 3
```

[query.py](query.py) takes page, zero-based row and zero-based word separated by dots. It prints nearest individual examples from other pages with the three symmetric views. [complete.py](complete.py) verifies the page segmentation against the pinned row boxes. I observed warnings about empty fragment ends on 36, 51 and 65, with all boxes agreeing. [score.py](score.py) reports the preregistered comparison first. The exploratory [folds.py](folds.py) gives first and top-five totals in that order.
