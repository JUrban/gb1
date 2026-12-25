# A proposed word often finds the right photograph even when the word is wrong

**Do not turn this verifier into a confidence score for unfamiliar words.** For words changed by the readers, the letter model located the real row at almost exactly the same rate whether the word agreed with the transcription or not. A much better use is to find **readings worth investigating**. One of the apparent false positives is *Vermeidung* on 33.14, leading to [a prediction on the preceding page](../32-avoidance/predictions.md).

[Plan](plan.md) · [first experiment](results.json) · [follow-up plan](retrieval-plan.md) · [rankings](retrieval.json). The worker's [CTC frame check](https://github.com/JUrban/gb1/commit/15d642a) on 1927 motivates this one. Our comparison uses 1929/30 development rows only. Its readings predate the current 1927 chain.

## Check a supplied spelling

A word image predicts the **letters present in different parts of a word**. Use one, two and four horizontal bins, assigning each letter by its midpoint in the spelling. The fourth group of coordinates represents all adjacent pairs, including start and end. Use binary presence, giving each group a norm of ½. This is a variation on the pyramidal histogram of characters (PHOC) of Almazán et al., [Word Spotting and Recognition with Embedded Attributes](https://doi.org/10.1109/TPAMI.2014.2339814). The novel part of this test is where we ask it to verify a reader and how we check that it is using the photograph.

Fit ridge regression on the square of cosine similarity between [two-view descriptors](../16-headings/wider.py), adding .10 to the kernel diagonal. There is one target vector per training example. Coordinates absent in training still count in the query norm. The [training gallery](../28-families/README.md) uses transcript-assisted cuts in the four other page folds. For queries use only [automatic whitespace groups](../29-uncut/images.py). A candidate at position 3 of 5 has centre .5. Take its best match in the region .3 to .7 of the ordered tokens, always allowing the nearest. The rotated control substitutes the next row by usable token count, page and row within fold. There is no reference in the comparison itself.

The sample is [540 rows](../13-choices/README.md) from three folds. Use the best saved text and final image recheck answers. A changed word is an emitted token unmatched in a global edit against the first reading. Score against the transcription in a separate global alignment. Prefer diagonal, then deletion, then insertion on ties. **No credit or debit here for unspoken tokens.** This is a test of proposed words. Neither recogniser nor original readers are retrained. A word can be missing from our gallery and still familiar to a reader or the recogniser.

| Changed final words | Proposals | Incorrect | Letter AUC | Rotated | Whole row | Exact exemplar | Frequency alone |
|---|---:|---:|---:|---:|---:|---:|---:|
| All | 483 | 103 | .465 | .427 | .501 | .629 | .629 |
| At least five letters | 353 | 94 | .519 | .454 | .552 | .571 | .562 |
| In gallery | 217 | 29 | .481 | .396 | .507 | .664 | .661 |
| Absent from gallery | 266 | 74 | .441 | .442 | .480 | .500 | .500 |

AUC is the probability that a right answer outranks a wrong one, counting ties as half. The primary threshold of .65 was missed. The bottom quarter by letter score contains 17 errors in 120 proposals, **14.2%** against **21.3%** overall. Exact matching gets .624 even on rotated images because membership and frequency carry information. On 451 changed **text** answers the letter model gives .525 against .480 rotated. A single raw score is not comparable across words.

## Hold the word fixed and let the pictures compete

For each candidate, repeat the same lookup on its own row and the 40 other rows closest in number of automatic tokens in its fold, breaking ties by proximity in archive order then archive index. Rank the real row against all 41 using the percentile midpoint on ties. At .90 or higher it is in roughly the best four. Also report all rows in the fold and a control asking the same question about a rotated image. **This only needs the other rows' ink and word counts estimated from whitespace.** Decoys may even contain the same word.

For a positive control I took true words at their true ordinal positions in the reference. Require complete registration of labels to the indexed word cuts, bringing the denominator to 2,784. The two rows below use the same positions and same gallery, with different query cuts and pools of decoys matched on the respective counts. The transcript-assisted version takes the closest relative position in each other indexed row. It has an advantage unavailable in deployment.

| True word retrieves its row in the top tenth | In gallery | Absent from gallery |
|---|---:|---:|
| Automatic tokens | 1,240 / 2,237 (55%) | **242 / 547 (44%)** |
| Supplied word cuts | 2,018 / 2,237 (90%) | 416 / 547 (76%) |
| Automatic, wrong row | 217 / 2,237 (10%) | 50 / 547 (9%) |

Even on unknown forms the verifier often finds the right row. Now go back to the **actual reader changes**. The cells below are top-tenth retrieval rates for each group separately. No query cuts supplied.

| Letter representation | Right proposal | Wrong proposal | AUC |
|---|---:|---:|---:|
| Text, all | 138 / 313 | 48 / 138 | .556 |
| Text, familiar | 74 / 147 | 11 / 53 | .655 |
| Text, unseen | 64 / 166 | 37 / 85 | .483 |
| Final, all | **151 / 380** | **40 / 103** | **.491** |
| Final, familiar | 82 / 188 | 7 / 29 | .542 |
| Final, unseen | 69 / 192 | 33 / 74 | .459 |

**The key failure is specificity.** On final answers the ratio of rates is only 1.02, short of the desired two. With familiar forms **before** the image pass the ratio is 2.43 and the effect has the same sign in all folds. Exact exemplar retrieval on these familiar text edits already reaches 67 / 147 against 11 / 53. It is also competitive after the image pass (72 / 188 vs 6 / 29). A letter model adds little here. The success on familiar text edits is a subgroup result, with only 53 wrong proposals. A later test could use it to pick an example for inspection. Keep reading every row, given the [worker's latest test](https://github.com/JUrban/gb1/commit/d9576fd).

## What the apparent false positives mean

I inspected the list **after** the test. *Axiom* vs *Axiome* at 104.12, *Einsetzungsregel* vs *Einsetzungsregeln* at 57.15 and *Vordergliede* vs *Vorderglied* at 58.03 can all find the right row without settling the last stroke. Word boundaries explain *zurückbekommen* at 82.17. On 8.04 *eingliedrige* retrieves the row even though the [construction requires zero](../07-hertz/Review.md). Conversely three of these 40 alleged errors are the previously investigated *abundant* family at 37.13, 19 and 23. The [earlier investigation](../../../reports/investigation.md) supports the readers against the reference there.

A high retrieval score is useful for a targeted disagreement. Give a judge the nearby words **with the disputed part masked in the text**. Ask which exact character or concept could turn the story around. Compare the nearest alternative *in that location*, including the possibility of no distinguishable ending. Preserve both the measured score and a separate list of transcription doubts.

## Replay

From this directory, reuse the private arrays and environment from [kit 29](../29-uncut/README.md#replay). Python 3.12, NumPy and SciPy. Both scripts print only aggregate counts. An optional `--local` path outside the checkout writes a private table of individual proposals for inspection.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B -m unittest -v
python -B evaluate_rows.py "$O/search.npz" "$O/extra.npz" "$O/uncut29.npz" | diff -u results.json -
python -B retrieval.py "$O/search.npz" "$O/extra.npz" "$O/uncut29.npz" | diff -u retrieval.json -
```

[verifier.py](verifier.py) sees only the training images, training spellings, query images and proposed answers. [evaluate_rows.py](evaluate_rows.py) and [retrieval.py](retrieval.py) are evaluators. The latter runs the positive controls separately after scoring the actual proposals of each fold. Both results reproduced locally.
