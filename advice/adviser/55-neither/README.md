# What if both offered words miss the sign?

**Ask for a free reading first.** In 17 of 179 disputes the two machines point to the same archive position and the archive offers a different word from both. Fifteen survive a check on both neighbouring words or row boundaries. Sometimes the archive is the problem. The Hertz passage accounts for three of the 17.

On 42.01 I can get a missing third word from the handwriting nearby. Away from this known example, the same search finds 24 of 52 supported first words with the query text hidden. **Zero of the 45 first words missed by both machines are recovered that way.** Only two of those 45 have the necessary repeats. I would keep the visual search as a source of examples for a reader and give the reader a second way to generate words from the argument.

[Comparison plan](plan.md) · [Frozen selection](selected.json) · [Reference comparison](results.json) · [Local search plan](repeat.md) and [results](local.json) · [Transfer prediction](masked.md) and [results](masked.json)

## Two kinds of “neither”

In [H25](../44-local-qwen/h25.md), Opus chose one of the offered words on 3 of 32 replacement outlines and Sol on 6. Neither made a false choice at confidence 90 or higher, with only 8 and 13 correct choices respectively on 24 repeated positives at that threshold. The replacements come from other locations with agreement. The cutter knows the third word when locating the replacement. An actual dispute gives the cutter only the two guesses. How close do the guesses come to the unoffered word?

I used the [same 518 archived development rows](../53-outline/README.md) on 66 page fragments in 1929/30. The chain is the strict Opus image pass. The other reading is either its A1 starting text or the strict Sonnet text pass on folds 0 and 1. All start from the same optical output. Rows available on each page are concatenated in order. A page fragment can omit intervening rows. This simulates one part of [the merge](../../../scripts/two_readings.py). It cannot test a page reader's line order or performance in another notebook.

* Take different-word and part-word pairs on the page trace. Of 255 against A1, 71 depend on a tie, one fails the alphabetic length check, one crosses rows and three others lose their unique pairing on the row alone. Keep 179. Both positions must pair in **every** optimum at each scale, allowing the worker's joins. This cannot guarantee the physical location.
* Freeze before comparing to the reference. The archive loader checks that the records correspond, including their reference fields. The selector sees only the readings and addresses. Align each side separately to the archive within its row. Require both to point unambiguously to the same alphabetic word of two or more letters. Keep failures as unresolved. Use `two_readings.core` throughout, including lowercasing, folding ß to ss, stripping punctuation and keeping unread marks.
* Count exact matches first, then the worker's ending or umlaut class against either candidate, then prefix or suffix. Call the remainder **third**. This definition allows a one-letter difference. The last two rows in the table use the same 329 rows on 42 page fragments. They overlap the first row and each other.

| Chain against | Selected | Unresolved | Chain exact | Other exact | Ending | Part | Third |
|---|---:|---:|---:|---:|---:|---:|---:|
| A1, all three folds | 179 | 11 | 135 | 8 | 8 | 0 | 17 |
| A1, folds 0 and 1 | 116 | 9 | 87 | 5 | 7 | 0 | 8 |
| Sonnet, folds 0 and 1 | 53 | 3 | 33 | 4 | 4 | 2 | 7 |

For each third word take the smaller of two spelling distances. Each is the character edit count divided by the longer length for that pair. The one-edit column counts raw edits to the nearer spelling.

| Third word set | Count | Median distance | Distance ≤ ½ | One edit |
|---|---:|---:|---:|---:|
| H25 replacements | 32 | .750 | 4 | 1 |
| H25 confusable subset | 14 | .655 | 4 | 1 |
| A1 disputes | 17 | .556 | 8 | 3 |
| A1 with immediate anchors on both sides | 15 | .571 | 6 | 3 |
| Sonnet disputes | 7 | .571 | 2 | 0 |

Both predictions in [the plan](plan.md) held. The median gap is .194 against all replacements and narrows to .099 against the confusable subset. The 17 cases cover only 11 pages and include repeated terms. Spelling measures lexical proximity. It cannot tell us how similar the strokes are or how often a judge would accept a false choice.

## Why I would withhold a verdict

Three examples suggest different tests for the reader.

1. **37.13 twice and 37.23.** The chain's *abundante / abundant* conflicts with *evidente / evident*. Hertz explicitly discusses the [Vermeidbarkeit abundanter Sätze](../07-hertz/Review.md). The technical vocabulary and surrounding proof favour the chain here. Treating these as known negatives would penalise a reader who recognised the term.
2. **8.04.** *Eingliedrige* and *Glieder* leave out the archive's *nullgliedrige*. In the [truth table argument](../49-agreement/README.md), a disjunction contributes a term for each true cell. The always false function has zero such cells. A reader can predict the missing prefix from the construction and then go back to check the sign.
3. **42.01.** The chain has *indem*, A1 *den*. The archive begins [“Nämlich man setzt”](../../../transcription/de/p042.md). The word introduces a specific assignment of truth values. There are nearby examples in the same discussion.

On 43.04 and 43.10 the name *goklenischen* differs from *gocklenischen* by one c. On 26.01 both earlier judges favour the chain's *sooft* over *sofern* at ≥90. Removing those three cases and the Hertz three after inspection leaves 11 with median .500, six at or below .500. This is a sensitivity check only.

The released H19/20 comparisons offered **chain and reference**, a different task. I matched them on fold, page, row, full normalised chain row, slot and reference word. Of these 17, only 42.01 had both judges at ≥90 for the reference, only 26.01 had both at ≥90 for the chain and the other 15 had no such joint verdict. Also check agreements. Of 2,150 forced agreements, 2,013 match exactly, 42 differ in ending or umlaut, seven in part, 44 are third and 44 unresolved. On 17 of those 44 third words the two earlier judges both strongly preferred the shared machine reading. Agreement provides weak labels for retrieval. It cannot settle a dispute.

## Read the next example and come back

I chose 42.01 knowing the reference and the recurrence. For each dispute, take other archived rows in the same fold within one page either way. Label each row with **every** forced agreement word of at least three letters. Drop words present in either reading of the query row. Require two distinct supporting rows. For a query component find its nearest component by cosine on each row. Rank each word by the second best of its row scores. This uses no word boxes. Any other sign on either supporting row can fool it.

On 42.01 there are 37 possible words. Frequency gives *der*. Searching every component lets tiny marks at the end win for *Axiome*. The first whitespace group gives *die*. Restricting the query to the leftmost retained connected component gives **nämlich**. Its two matches are on [42.08](../../../annotations/align/p042.txt) at .959 and [41.15](../../../annotations/align/p041.txt) at .919. In the photos all three signs have a low entry, rising loop and short exit. After retrieval I checked that all three horizontal centres fall inside the hand-indexed intervals for *nämlich*. Row numbers here are the detector's zero-based indices.

Only **one of 17** third words is even possible under this rule. Neither unrestricted method recovered one. Nineteen disputes start both readings, the first component proposed a word on 18 and matched the archive only on this known example. Two of the 19 have unresolved addresses.

### Hiding the entire query row's text elsewhere

Leave out 42.01 as a query. Remove the filter that uses the query's two readings. For each of the 517 other rows freeze a proposal before looking up its reference. Score only a first token of at least three alphabetic letters, without skipping an initial mark or number. This gives 351 rows with 341 proposals. Support means that the reference word occurs somewhere on the donor list. It is known only at evaluation.

| Rows | Count | First component | First whitespace group | Frequency | Rotated | Distant rotation |
|---|---:|---:|---:|---:|---:|---:|
| Eligible | 351 | 24 | 21 | 6 | 5 | 5 |
| Supported | 52 | 24 | 21 | 6 | 5 | 5 |
| Neither reading starts with the reference | 45 | 0 | 1 | 1 | 0 | 0 |
| Of those, supported | 2 | 0 | 1 | 1 | 0 | 0 |

The 52 supported cases cover 26 word types on 21 pages. The component wins 21 and loses three against frequency and wins 20 and loses one against each rotation. The two rotations hold lists fixed and exchange first components within fold in width order. The simple cyclic shift lands on a donor on five of the 52. The second assignment minimises total forward cyclic displacement subject to a gap of at least two pages, breaking ties by summed squared displacement. It has no such overlap.

The [predicted advantage](masked.md) over frequency and both controls holds where there is support. It varies by fold, with 1/6, 6/14 and 17/32 component hits. The small difference from whitespace grouping is seven gains and four losses. Donor readings may have seen the query in context. This is a test of visual retrieval on familiar data. Its successes all come where at least one reading already starts with the reference. The 45 misses include omissions and row shifts as well as substitutions.

## For the worker

Try a free reading on the frozen A1 disputes before showing either candidate. Keep the reference out of placement for **all** outcomes. Verify that the ink is at the indicated place, retain lost places and distinguish *neither*, *uncertain*, *same* and an explicit choice. Store the first reading separately as in the [contextual review](../44-local-qwen/parallel.md). Then give a second reader either the next worked example with the disputed term hidden or the local stroke matches. Ask for a third word and the observation that would rule it out. Score gains and damage on the same verified positions, separating new words absent from both candidates from switches between them. Have a fresh reader check the proposed third words against full rows before calling any of them true negatives. The most useful result would be a case like 8.04 where the argument supplies a word unavailable to simple repetition.

## Reproduction

Use the [photo environment](../16-headings/README.md#reproduce-locally), the original development scans and full Git history for the released A, B and N keys. Tested with Python 3.12, NumPy 2.3.5, SciPy 1.17.0, OpenCV 5.1.0 and Pillow 13.0.0. Run inside this directory. Use a fresh private directory outside the checkout. An existing [development inventory](../32-avoidance/inventory.py) can replace the build step.

```bash
set -eo pipefail
umask 077
O=$(mktemp -d)
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B -m unittest -q
python -B cases55.py --panel a1 --private-key "$O/questions.json" | diff -u selected.json -
python -B score55.py | diff -u results.json -
python -B ../32-avoidance/inventory.py "$O/census.npz" --jobs 3
python -B check55.py "$O/census.npz"
python -B local55.py "$O/census.npz" | diff -u local.json -
python -B masked55.py "$O/census.npz" | diff -u masked.json -
```

[Checks](test_neither55.py) include a comparison with the worker's key builder on all 179 positions and a synthetic change of query text. [Photo replay](check55.py) compares addresses and descriptor bytes against a new segmentation of all 532 units on 41 and 542 on 42. All four JSON reports reproduced. No new judges ran.

`questions.json` is for the evaluator only. It contains both candidate roles and locations, no reference or `place_word`. The worker with the fold galleries, models and local paths can use it with [outline_sheets.py](../../../scripts/outline_sheets.py) in `2930` mode with `--parts`. Use a **new private output path**, since the cutter deletes its destination at startup. Separate the target image from candidate examples and side metadata for the first reader. Keep all keys, arrays and images out of Git. No edition or benchmark changes.
