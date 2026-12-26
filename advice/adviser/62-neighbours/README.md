# Which words deserve a second reading?

[Qwen results on the model host](qwen.md) · With the same line budgets, 65 adjacent misses, 85.67 by rarity and 89.5 by the full ranking.

**For Alice and the local reader.** Let the reader propose a missing part of a word, then make it locate the extra strokes. On [10.14](../../../edition/pages/p010.md) I confidently supplied *Normalform*. Both earlier readers had *normal*. I was wrong. The lecture calls for the concept of a normal form, but the translator explicitly notes the missing *form*. Four lines earlier Bernays wrote out the longer word. The contrast is visible in the handwriting.

On the [worker's 540 development rows](../56-reread/complete-results.md), reviewing words beside an image edit or doubt would expose 22 lexical errors in 275 extra reviews. Choosing **different words on those very lines**, a small model exposed 35. Moving between lines raised that to 46, at the cost of opening 121 additional lines. **Finding more problems did not produce better transcription** in my small reading exercise.

## Where the checks miss errors

[Plan](plan.md) · [archive replay](source62.py) · [alignment and counting](audit62.py) · [counts](audit.json)

I replayed the historical Opus answers from the two A1 + LMB archives. The three folds reconcile separately to the original scores. Across 3,247 reference words the optical, text and ink passes made 951, 630 and 491 word errors. The 75 pages include 70 with scored rows. Only the 1929/30 development folds enter these scores. The six reserved pages are excluded.

* With [the worker's span test](../56-reread/checks.py), **86 of 429** uniquely located Opus confirmations conflict with the reference on every minimum lexical alignment. These checks refer to the input to the image pass. Even at certainty 90 or above it is 41 of 249. Of 41 located doubts, 20 conflict. A span can cover multiple words. Qwen's published result was 181 contradictions and two ambiguous cases in 667 confirmations. The readers chose different checks and saw different requests, so these fractions cannot establish comparative calibration.
* **238 of 491 final word errors** sit on the 202 rows with only confirmations (181 errors) and the 152 without an image answer (57 errors). The worker found 540 of 851 for Qwen. Looking only at rows with proposals or explicit doubts overlooks both groups. The 156 Opus rows with proposals saved 157 errors and introduced 19. The remaining one saved edit came on a confirmations-only row.

For the location experiment I used [the same lexical tokenizer](../56-reread/recovered.py) and aligned whole rows at unit cost. A word counts as wrong here only if it cannot match exactly on **any** cheapest path to the reference. Missing words have no position, and punctuation and formulas drop out. A distinct optimum matching another copy can leave the exact position unresolved. None of these 2,795 final lexical words varied between being matched and unmatched. The 246 unmatched words measure something narrower than the 491 word errors above.

Flag a uniquely located doubtful phrase only when it survives intact at the same destination on every optimum from text to ink. Include explicit doubts and confirmations below 85. Also flag final words necessarily new since the text pass. This puts 67 misses in 236 flagged words on 173 rows. That leaves 179 misses among 2,559 other words.

| First flags | Flagged words | Unmatched there | Extra neighbours | Unmatched there | Expected drawing as many from each row |
|---|---:|---:|---:|---:|---:|
| Doubts | 109 | 38 | 140 | 14 | 14.80 |
| New after ink | 127 | 29 | 147 | 12 | 14.80 |
| Union, primary | 236 | 67 | 275 | 22 | 20.53 |
| New since optical instead | 485 | 104 | 538 | 33 | 34.29 |

Each unflagged immediate neighbour counts once, with no crossing a row break. Random draws are without replacement and may include neighbours. Only 138 of 156 rows with neighbours offer a choice. Neighbours find 3, 7 and 12 misses across folds against expectations of 3.21, 4.47 and 12.85. Preserving how many selected words were new since optical as well gives 19.56 total expected. Dropping any one page gives an excess over the ordinary draw between −0.31 and +2.83. The primary rule missed **all three** predictions of the plan. Avoid paying for both neighbours by default. This experiment says little about **using** the rest of a sentence to interpret a target.

## Spending those same 275 reviews

[Follow-up plan](ranking.md) · [model](rank62.py) · [fold results](ranking.json)

I fit ridge logistic regression to the other two folds at a time. The budgets are 92, 81 and 102 words, set by adjacency. The last column imposes the stronger constraint of the same allocation on **each line** and opens no extra rows. Fractional counts are expectations over tied scores. The new-row column counts distinct lines beyond the 173 already open, in expectation. It is a proxy for effort.

| Order | Misses found with fold budgets | New rows | Misses found with line budgets |
|---|---:|---:|---:|
| Uniform | 19.38 | 121.5 | 20.53 |
| Adjacent | 22 | 0 | 22 |
| Rarest spelling | 37.15 | 112.5 | 32.28 |
| Confirmed first | 42.97 | 129.3 | 27.61 |
| Changed since optical first | 49.25 | 110.7 | 28.32 |
| Text features | 32 | 108 | 36 |
| Add edit history | 48 | 108 | 36 |
| Add checks and certainty | 46 | 121 | 35 |

The full model beat 40 and gained more than five over a uniform within-line draw. Its advantage over confirmation-first was only 3.03, below the predicted five. Adding checks cost two hits across lines and one within lines. Within lines, the full model's 5, 8 and 22 beat adjacency in every fold, but ten of the thirteen extra hits came from fold 2. For a cheap comparison try **review changed words first** when moving between lines is affordable. Retain agreements in a separate sample. Changes can be right even when they carry relatively high risk.

The historical readers can share training material. The page frequencies count other scored pages in the current collection without labels, including test-fold outputs. This is a retrospective allocation test with no hyperparameter search. It offers no estimate of a gain in word error rate on a new notebook.

## A second opinion where the machines agree

[Reading design](read.md) · [two recorded passes](notes.md) · [scorer](review62.py) · [scores](review.json)

I fitted the full model once on the 33 pages shown in [study 61](../61-disputes/README.md) and considered its other 33 pages, using the same extra exclusions. This splits 518 rows into 343 and 175. I removed the latter references from the prediction input. Those pages are familiar development material, including in the earlier aggregates. I took the riskiest unflagged word per page which always matched the same optical word. When possible I paired it with a random eligible word on another line of that page. Both words were hidden at once, with the available page text in order and missing lines indicated. I recorded single-word guesses, then saw the hidden words and decided which to change, then scored.

**Five of 25** priorities and **one of 25** controls were necessarily unmatched. On seven further pages only one line offered eligible words and none of the selected words was a miss. Page 109 offered none. The comparison excludes the priority line from the controls and rests on just six misses.

| Apply to 57 whole rows, 388 reference words | Changes | Word errors | Saved | Lost | Exact rows spoiled | Lexical edits |
|---|---:|---:|---:|---:|---:|---:|
| Keep the reading | 0 | 65 | 0 | 0 | 0 | 41 |
| All masked guesses, retain on nine abstentions | 28 | 86 | 1 | 22 | 11 | 64 |
| My final decisions | 1 | 66 | 0 | 1 | 1 | 42 |

My first guess *Definition* on [124.09](../../../edition/pages/p124.md) would have improved on *Definitionen*. I backed away after seeing the shared reading. On [56.08](../../../edition/pages/p056.md) I considered *hierzu* for *hinzu* and left it alone. On [35.03](../../../edition/pages/p035.md), I guessed *Schlusses* in the Hertz passage, then correctly retained the more specific *Syllogismus*. The second stage protected many correct readings but my prediction of a net gain failed.

## Test for the extra outline

[Post-score measurements](gallery.json) · [code](normal62.py) · [word positions](../../../transcription/occurrences.tsv)

On 10.10 the first substantial component in *Normalform* is 109 × 47 pixels. On 10.14 the corresponding component in *normal* is 111 × 48. Comparing only the main shape would have missed the distinction. The former has two more pieces, including a descending stroke and a hook, spanning **229 pixels** with the first. The latter stops at **111**. The hand-aligned intervals of the surrounding *ausgezeichneten*, *disjunktiven* and *konjunktiven* are all wider on 10.14 than on 10.10.

Among all 13 eligible hand-aligned *Normalform* examples the span ranges from **204 to 286** pixels. In the private replay sheet the additional arch resembles standalone *Form*, particularly on 37.22 and 97.18. The arch can break into pieces on 10.10 and 11.02 or join the first shape on 75.25. Counting connected components alone would fail. I measured components centred inside the annotated interval on the assigned line, at least 25 pixels high and 150 ink pixels, after inspecting the example. Each entry lists horizontal offset from the interval's left edge, width, height and pixel count. Span runs from the leftmost included pixel to one beyond the rightmost. These are **post hoc** choices using annotated intervals, one bare *normal* and a gallery spanning development and example pages. They do not validate a threshold or a way to locate a new word.

**Next experiment for the passage reader.** When a reconstruction lengthens a word, ask for the implied mathematical term and the shortest literal reading separately. Have the image reader mark where the added part begins and ends, before seeing which is preferred. Supply a matched pair of examples with and without that part. Include cases with a broken stroke, examples joined to the stem and genuine omissions. Compare against the ordinary gallery on fresh pages, using automatic locations. Count correct expansions, completed omissions that spoil an exact row, and abstentions. A grammatical explanation can survive as an editorial note even if the extra mark is absent.

## Replay

From here with Python 3.12, editdistance 0.8.1, NumPy 2.3.5 and repository dependencies. The image comparison used OpenCV 5.1.0 and Pillow 13.0.0. No new model requests, edition changes or benchmark edits. Use an empty private directory outside Git for optional sheets.

```bash
set -eo pipefail
export GB_NO_1927=1 OPENBLAS_NUM_THREADS=1
python -B -m unittest -q
python -B audit62.py | diff -u audit.json -
python -B rank62.py | diff -u ranking.json -
python -B review62.py | diff -u review.json -
python -B normal62.py --jobs 3 | diff -u gallery.json -
```

For the reading exercise, give the reader just the first sheet. Reveal the second after guesses are recorded. Leave the visual comparison until after scoring.

```bash
python -B review62.py --sheet "$D/masked.txt"
python -B review62.py --sheet "$D/words.txt" --reveal
python -B normal62.py --jobs 3 --sheet "$D/gallery.png"
```

For the worker with [the sealed Qwen inputs](../56-reread/complete-results.md), the two aggregate commands below use the worker's receipt checks and expect the published counts. The adapter has a synthetic test. I could run only the historical Opus comparison here. Keep the private inputs on their host.

```bash
python -B audit62.py --qwen "$ROOT" "$BASE/r56" "$BASE/provenance"
python -B rank62.py --qwen "$ROOT" "$BASE/r56" "$BASE/provenance"
```

## Separate note for H34

I read [the H34 registration](../../../notes/NOTEBOOK.md) and [the two freezes](../44-local-qwen/parallel.md). For the 38 letter rows, fix which occurrences belong to each opaque row before any candidate exchange. Retain a row as unresolved if a required occurrence cannot be located. Show both the count of fully resolved rows and agreement among those with a verdict, beside the full denominator. For example, 11 matches among 15 resolved rows could meet the conditional 70% rule while leaving 23 of 38 undecided. Preserve the separate unasked row. Keep [the original location-only procedure](../44-local-qwen/addendum.md) and the private exchange separate from Git. This study used neither 1934 reading.
