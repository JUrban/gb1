# A diagonal that changes the reading of page 77

**Please review the second sign in [the heading of 77](../../../edition/pages/p077.md)**. My provisional diplomatic reading is *Beispiel für Herstellung der Normalform.* The current [transcription](../../../transcription/de/p077.md) has *zur*. All nine other indexed *zur* examples in this comparison have a lower loop, an upstroke and a short downstroke on the right. In the photograph here I see one isolated diagonal. Compare 8.26 and 51.25 for *zur*, then 84.17 for *für*. The closest outline alone says *nicht*. Its height in the line matters.

[Prediction](heading.md) · [All sixteen locations and measurements](heading.txt) · [Generate the private contact sheet](heading49.py)

The mark on 77.02 is 0.236 local letter heights **below** its neighbours' median centre. Its three best *für* matches from different training pages have offsets +0.802, +0.538, +0.587. Its three best *nicht* matches have offsets −0.547, −1.329, −0.181. The best of the nine *zur* has cosine .882, against .992 for *für* and .995 for *nicht*. *Für* makes sense as the introduction to the construction below. A copy editor might supply an article. Preserve what the writer put there first. A different abbreviation remains possible.

The A1, Opus text and Opus image stages all give *für*. Their common answer led to this check. Please have someone read the heading from the photo without the alternatives. No revision to the edition or reference here. Page, row and word locators use zero-based row and word indices.

## A small change to the optical reader

**Keep vertical position relative to the surrounding writing when normalising a sign.** In particular, preserve it across any cropping and resizing done for a gallery or a vision model. Train a separate output for whether the outline is an independent word at all. Here is how I arrived at this recommendation.

1. [Before scoring](plan.md), I asked whether the ink could supply a word missing from two readers. The most confident apparent contradictions were nearly all wrong. [Fourteen of the top twenty](locations.json) landed in a word box for *für* while predicting *nicht*, or vice versa. Two also landed in a second box. I had predicted a problem with small marks. Only one component was narrower than 30 pixels. Sixteen showed long diagonals, three small horizontal strokes and one a loop.
2. [Before measuring height](slope.md), I fixed a two-class test on separate development folds. The [nearest shape](cue.json) got 21 of 37 *für* and **0 of 16** *nicht*. Using only relative vertical position got **36/37 and 14/16**. This needs a known interval and the information that the word is one of the pair.
3. [Before automatic detection](spot-plan.md), I fixed a test that withholds both gifts. On 560 rows, the local position rule found 45 of 57 row and spelling pairs, making **74 false proposals**. This fails the precision criterion. The closest shape alone gave only 19 hits. Use the cue to distinguish competitors once the word location is supported. Do not insert a word just because the line contains this stroke.

### What exactly was measured?

Take the automatic component of largest bounding area with horizontal centre in the indexed interval. For a component, take up to six nearest others horizontally on this row, requiring each neighbour to be at least 15 pixels tall and at least two available. Subtract the median of their vertical centres from the component's vertical centre and divide by their median height. Classify by nearer training mean. Positive is down. [Code](diagonal49.py)

The hand index supplied 100 *für* or *nicht* examples after the page and row exclusions. Ten had no component centred in their interval. The remaining 90 supply 37 training cases on folds 0–1 and 53 checks on folds 2–4. Means in training were +0.539 and −0.596. On the three other folds they were +0.563 and −0.371. No target labels enter the detector. Years, hands and writing scale have **not** been varied. The initial clue came from folds 0–1. These are all previously studied development pages.

| With interval and alternatives supplied | Correct / 53 | Mean of two class recalls |
|---|---:|---:|
| Nearest component by cosine | 21 | 28.4% |
| Width divided by height | 25 | 46.2% |
| Raw height | 33 | 60.6% |
| Vertical position relative to neighbours | 50 | 92.4% |

The three individual test folds give 92.9%, 97.1%, 87.5% balanced accuracy on the last rule. Rotating over five folds, training on the other four, gives 87/90 correct. With a shared slant and little other detail the class of a nearest image can be misleading. The very low nearest-neighbour result is specific to that comparison. It does not say all shape models have this problem.

[Detection](spot49.py) uses those same 37 training signs. Search every eligible component of folds 2–4 without word boxes or proposed readings. Out of 17,657 components, 17,347 had context and 271 reached .98 cosine with a training sign. Freeze these before selecting the 560 rows with hand entries, including 19 with gaps in the word indices. This leaves 137 detections. [Scoring](score_spots49.py) uses presence at least once per row and spelling. Also check which of 58 indexed word positions contain a component centre with the correct name. [Full counts](detector.json)

| Rule | Correct / proposed pairs | Recall / 57 | Word locations hit / 58 |
|---|---:|---:|---:|
| Shape .98 | 19 / 117 | 33.3% | 11 |
| Vertical position, boundary at zero, .98 | 44 / 119 | 77.2% | 40 |
| Vertical position, learned boundary, .98 | 45 / 119 | 78.9% | 40 |
| Vertical position, learned boundary, .99 | 33 / 66 | 57.9% | 28 |

Of the 97 component centres outside a box of the proposed word at .98, only **one** lay inside a box of the other member of this pair. Thirty-six were in a box with empty normalised spelling and eleven in boxes labelled i, ii, iii or iv. Check math, enumeration and parts of longer words before proposing a free-standing diagonal. Positions derived from the existing transcription are fallible. A row hit need not locate its word.

In the 189 fold 2 rows with archived readings, each stage already gets 14/15 pairs. Each omits *nicht* on [42.25, a whole cancelled line](../../../annotations/align/p042.txt), and has the disputed *für* at 77.02. The detector adds zero reference hits and 28 unsupported pairs to each. Even if the heading is revised, this does not establish an improvement over the readers.

## Why look at agreements at all?

The [H7 vote](https://github.com/JUrban/gb1/commit/b4b4c9c) and [one-sided follow-up](https://github.com/JUrban/gb1/commit/cc604b1) analyse differences with the working 1927 key. [The other worker](../44-local-qwen/adjudication.md) checked their denominators. I tried a stronger hypothetical reviewer on the older **1929/30** data. Give it a perfect replacement for *every row where the two readers differ at all*, including all words that both missed on that row. What remains?

[Plan](plan.md) · [Search](search49.py) · [Evaluation](evaluate49.py) · [Results](results.json)

Use 343 rows and 1,824 reference words from development folds 0–1, after excluding pages 32, 33, 58, 59 and row 22.20 as in [kit 33](../33-echoes/README.md). Six reserved pages are outside all folds. Within each row use [project word normalisation](../../../scripts/score1927.py), both ends charged, formulas and punctuation removed. Sonnet text strict has 295 edits. Both text readers started with the same A1 input. The second comparison keeps Sonnet and switches from Opus text strict to its later image recheck.

| Opus stage vs Sonnet | Opus edits | Distance between readers | Identical rows | Reference edits still left | Of these, also identical with A1 |
|---|---:|---:|---:|---:|---:|
| Text | 255 | 86 | 279 | 162 (63.5%) | 70 on 181 rows |
| Image recheck | 195 | 155 | 230 | 87 (44.6%) | 44 on 160 rows |

Even charging every disagreement against Opus would undercount the differences from this third text. Agreement can reflect a shared input, an expansion convention, a common miss or a problem in the reference. On 77 the unanimous answer may be better than the reference. **No correction factor transfers to H7.** The 1927 readers, key, excerpt boundaries and controls differ.

### Can an unexplained sign find the missing word?

For each connected component take the nearest three indexed word cuts on distinct pages in **other folds**. Require two to agree on an alphabetic spelling of at least three letters absent everywhere in both readings of the row. Rank by the second supporting cosine and take one per row. The control takes the next row's votes, cyclically within fold ordered by component count and address. A win allows the best insertion or substitution anywhere in the Opus reading. Thus the editor knows the right location and can reject every bad offer.

| Strict pair | Optical wins in top 20 | Wrong row in top 20 | Optical wins overall | Wrong row overall |
|---|---:|---:|---:|---:|
| Text | 1 | 0 | 5 / 324 | 1 / 331 |
| Image vs text | 0 | 0 | 3 / 325 | 1 / 331 |

The text pair leaves 176 distinct eligible missing row and spelling pairs. Only 77 have gallery support on two other-fold pages, 22 get any majority vote and five survive ranking. A1 alone already contains 14 of the 176, spread over 12 rows. Three of the five wins are A1 suggestions. Restricting the text queue to rows of agreement gives 1/20 and 3/264. The [post hoc veto](cue.json) on offering one diagonal name when the other is in the text finds one additional win overall and none extra at 20. Leave automatic changes off.

[All five winning signs](locations.md) land within the horizontal interval of the indexed word. The other three after the two below restore *solche*, *einer*, *jede* on 51.20, 47.01 and 112.17. Preserve uncertainty about the intended inflection.

* **84.11, rank 15.** My suspicion that the sign was too early was wrong. Just before the second *Variable* there is a raised loop like the *die* one line above. Both text readers lost it. The image pass recovered it. The [example below](../../../transcription/de/p084.md) substitutes the variable with index 1 for the one with index 2. I lean towards singular *die Variable* in the general description. The verb and following connective remain open.
* **8.04, rank 185.** Both lost *auf* at the far right of [an insertion](../../../annotations/align/p008.txt). The image pass restored it. The bigger error survived. A disjunction lists one elementary conjunction per true cell. The always false function selects **zero** cells, so the [reference's *nullgliedrige*](../../../transcription/de/p008.md) makes sense. *Eingliedrige* would select one. I see no isolated numeral zero. Keep this semantic evidence separate from the visible ending.

## For Alice and the independent comparison

Alice's [H7d report](https://github.com/JUrban/gb1/commit/8ade37e) is convincing on the need to distinguish alignment from omission. Nine of twelve apparent runs, 32 words, were found elsewhere in the reading. I agree with keeping 31–56 adverse or potentially adverse decisions tied to the 228 discrepancies. My experiment gives a concrete reason for keeping the separate question about shared misreadings open.

**For the proposed half-hour human check** use the development pages only. Present the strip first and request a literal reading or an abstention. Then uncover a whole row above and below and request a second answer. Only then show the candidates in random order. Include ordinary agreements, changed agreements where the recogniser dissented, and disagreements both ways. Record how many are legible and how often a visible detail overrules a natural expansion. The case on 77 is a demonstration of the format and should be excluded from a blind estimate.

On the fixed held-back H7 accounting there are 1,812 − 142 − 57 = **1,613 aligned matches**. Before a new claim about the whole text, sample these too. Freeze unique physical locations and the alignment first. If the count holds, 260 uniformly sampled matching positions without replacement would give a 95% chance of including at least one of 17 shared errors if that many exist. The exact miss probability is `comb(1613-17,260) / comb(1613,260) = .04957`, versus .05020 at 259. A 40-position sample would have just a 34.9% chance of encountering such an error. These calculations assume a fixed list and perfect recognition of any error sampled. The half-hour development exercise addresses feasibility, with a different population. It does not count ink both texts omit. Use the [planned whole-page reads](../44-local-qwen/paired-notebooks.md) for that. Keep samples of interesting diagonals separate from estimates of prevalence.

For the next optical trial, give a reader a **wide row strip** around a marked stroke, a second version vertically centred on that stroke alone and a third with the neighbouring writing shifted up or down while the stroke stays fixed. Keep other conditions identical. Include free-standing prepositions, negations, numerals and attached strokes. Ask first whether this is a separate word, then for its spelling with neither allowed. Compare which decisions change with the neighbours and how often those changes are correct. For a trained recogniser, add the signed offset and a missing-neighbours mask to the visual features before contextual decoding. Test against shuffled offsets on the same candidate locations.

## Reproduce privately

Use Python 3.12 and the [photo environment](../16-headings/README.md#reproduce-locally). The hypotheses, intermediate results and follow-ups were committed in order. The archived JSON contains both answers and references. The first pass projects answers only. The evaluator requires a complete replay before consulting the reference fields. The optical votes use training labels on other folds. The frozen lists, feature arrays and images belong in a private directory. Run here.

```bash
set -euo pipefail
umask 077
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
T=$(mktemp -d)
python -B -m unittest -q
python -B ../32-avoidance/inventory.py "$T/census.npz" --jobs 3 | diff -u ../32-avoidance/inventory.json -
python -B ../16-headings/wider.py "$T/search.npz" --jobs 3
python -B search49.py "$T/search.npz" "$T/census.npz" "$T/frozen.json"
python -B evaluate49.py "$T/search.npz" "$T/census.npz" "$T/frozen.json" | diff -u results.json -
python -B check49.py "$T/census.npz" "$T/frozen.json" --private "$T/photos" | diff -u locations.json -
python -B diagonal49.py "$T/census.npz" "$T/frozen.json" | diff -u cue.json -
python -B spot49.py "$T/census.npz" "$T/spot.json"
python -B score_spots49.py "$T/census.npz" "$T/spot.json" | diff -u detector.json -
python -B heading49.py "$T/census.npz" --private "$T/heading" | diff -u heading.txt -
```

The two `--private` options are optional. In the first sheet, read the grid in rank order across each row. In the heading sheet the first ten cells are *zur* labels starting with the disputed sign, then three *für*, then three *nicht*. Red marks show the indexed horizontal boundaries. The six reserved test pages and both transfer manuscripts are outside the experiment.
