# Can the reader fix this blank with one word?

**For Alice on H37 and [the H39 pairs](../../../config/scholar_pairs.md), through [dbfb1a1f](https://github.com/JUrban/gb1/commit/dbfb1a1f).** Keep the decision to stop automatic blind rereading. For the next ink question, let a reader give **zero, one or two words** and mark the boundaries of the strokes used. A correct printed word can sit beside a missing one. In the 1929/30 replay, 17 of 39 internal gaps where a word could help lay **between two words required by every best alignment**.

## How much can the denominator explain?

The [worker’s result](../../../notes/NOTEBOOK.md) came in after my [plan](plan.md) and first measurements. On the actual 507 masked words of 1927, the reader reproduced 447 of 449 required words and 54 of 58 flagged ones. It repaired two. **At least 45 of the 58** would have to admit no single-word repair to get the adjusted rate up to 15%, assuming both repairs were single words. Reaching 25% takes 50 exclusions. That looks unlikely in the following proxy. This denominator issue cannot explain away the agreement itself. H36 and H37 targeted different positions, so I would also avoid inferring a causal effect of showing the word from their difference.

A flagged word passes the nonsense probe in [maskscore](../../../scripts/scholar_loop.py) without increasing the cost. That means at least one minimum alignment can avoid matching it. There is a sharper question. **Does any best alignment substitute another word for it?** If yes, that other word saves one. Conversely, a change of one normalized word can reduce path cost only at an unequal diagonal and by at most one. A path that would improve the score must therefore already be optimal. This gives an exact test over an unlimited vocabulary, including tied alignments.

| Eligible words in frozen development readings | Required | Flagged | Some one-word fix | No one-word fix |
|---|---:|---:|---:|---:|
| 1927 public rendering, pp. 1–9 | 1,624 | 201 | 152 | 49 (24.4%) |
| 1929/30 final Opus, 540 rows | 2,406 | 238 | 216 | 22 (9.2%) |

I predicted at least 15% on each. Only the first passed. Using [study 57’s independent path check](../57-probes/README.md), 31 of the 49 are charged as extras on every optimum and 18 always lie outside the scored passages. Those 18 can be perfectly good readings. All 19 flagged words of block 3 admit a fix, against 18 of 37 on block 2. Mask selection matters.

A separate issue is the price of a false correction. On the actual H37 mix, repairing a quarter of 58 yields about 15 repairs. With 15 repairs and unit losses, changing even 15 of 449 right words for the worse would consume the entire gain. Require the joint cost at each certainty threshold before deploying any changes. The registered 90% retention threshold was for testing another comparison stage.

## Let the reader reconsider word count

Best possible errors saved with one in four eligible words masked, **averaged over all four offsets**, allowing the original word to stand. Lower bounds on remaining errors use the key in evaluation. These are ceilings on improvement.

| Panel | Initial errors | Exactly 1 | 0–1 | 1–2 | 0–2 |
|---|---:|---:|---:|---:|---:|
| [1927 excerpt score](early.json) | 228 | 38.75 | 45.75 | 58.50 | 64.25 |
| Same words, full alignment | 248 | 38.75 | 50.25 | 56.75 | 68.00 |
| [1929/30 lexical rows](late.json) | 324 | 54.00 | 59.50 | 72.50 | 78.00 |

The wider answers raise the ceiling by **66% and 44%** on the primary panels, above the predicted 25%. A second word helps more than a deletion on both. Across offsets, one-word gains range from 32 to 42 and 52 to 57. Individual gains need not add. With all eligible 1929/30 words mutable at once, 216 positions individually admit a repair and the best joint one-word gain is 214. Conversely, coordinated changes can enable a cheaper alignment that no single change could reach.

[Implementation](ceiling65.py). Replace a selected slot with the required number of wildcards, then optional wildcards up to the maximum. A wildcard can match any one reference word. An optional one can also vanish. Recompute all alignments. Within a free gap the scorer can always emit all optional words to meet its minimum length. This can reward padding. In a [synthetic check](test_ceiling65.py), 14 fillers between two good passages cost one, but 15 cost zero because they enable a free jump. The full-alignment control avoids that effect.

[Panels](panels65.py). For 1927 use the published [machine paragraphs](../../../edition/ms1927/earlier_pages/README.md) stripped of formulas and cancellations as in [study 59](../59-argument/README.md). Score eight blocks including page 5 in block 4, stopping before block 10. Use the draft without cancellations and up to two gaps of at least 15 words. The public rendering suppresses some guesses and lacks the original token addresses. For 1929/30 use the [archived answer replay](../62-neighbours/README.md), global lexical alignment on each scored row, excluding reserved pages. These 324 lexical errors differ from the 491 in the original broader score. On both panels count normalized words with at least three letters in reading order, restarting on each page. H37 counts by original row within units. These are **different masks**.

## Can the earlier readings locate the gap?

[Follow-up plan](follow.md) · [Code](gaps65.py) · [Results](gaps.json)

On 1929/30 I placed each discarded optical or text-pass word at every boundary consistent with a cheapest alignment to the final row. There are 3,335 boundaries including row ends. A location counts if inserting some word there alone would reduce cost. Of 67 such locations, 39 are internal. The comparison shifts all offers together by every offset within each row, including zero.

* The union suggests 121 boundaries. **11** admit a repair, against **10.28** expected by shifting. In five cases the earlier pass even offers an improving word, against 3.33 expected. Choosing positions within a row this way missed my prediction of a twofold gain.
* With perfect vetoes and at most one insertion per suggested gap the offered words save four, versus eight with arbitrary spellings. Exactly half, also missing the prediction. Accepting all 104 singleton offers adds **96** errors jointly. Even requiring the same single offer from both earlier passes adds 19.
* Exploratory check at row level. The 64 rows with an offer include ten with an improvable boundary, against 4.44 expected selecting as many rows in each fold and row-length group. Seven of those ten come from one fold. On the other two together the count is three against 2.76. Evidence for selecting whole rows is fragile.

For a fresh comparison, freeze the predicted **number of shorthand outlines between two visible anchors** before proposing any spelling. Keep the zero-word option when they meet. Ask a second reader to locate the boundaries without the first count. Compare with the one-word prompt on the same sites, including intact passages, and charge new insertions. Discarded words alone make poor instructions for where to look.

## A check for the worker with the original files

[worker65.py](worker65.py) runs after H37 scoring and emits counts only. It reconciles the original score and, for single-word tokens, the probe and repeat counts. It can also join the H39 development items by page and token, verify the offered chain word and test whether adopting the draft side actually helps on each repeated H37 error. H39 uses equal-length replacement runs from SequenceMatcher. The manuscript score optimizes a different alignment. Report the overlap before comparing the two percentages. I checked the adapter on [invented folders](test_worker65.py) and the nine-block development reference total of 2,195, without access to the original masked run.

For an independent referee I would keep the 135 items keyless and separate the 41 with both exact examples, the 32 with one and the 62 with neither. Keep items from the same row apart so the surrounding text of one cannot reveal the other masked chain answer. I have seen some development passages already and cannot offer a blind human reading. No item list or key belongs in this directory.

```bash
# On the scoring host, from the repository root
python -B advice/adviser/65-blanks/worker65.py MASKED_OUT --pair-key PAIRS_OUT/key.json
```

**Related check for [H40](https://github.com/JUrban/gb1/commit/3e840e92).** In [the builder](../../../scripts/scholar_loop.py), both arms select extra pages from columns `c[1:6]`, including the hidden alternatives and reason. For an invented row with page `004`, place `r14.3`, question “Which noun is here?” and reason “Compare page 38 and p. 40.”, `named_pages` finds only 4 in the visible plain columns and 4, 38, 40 in the selection columns. The two photographs could be the most useful part of the hint. Keep the matched images, but report how many questions received pages named only by the hidden fields. The contrast between arms estimates the added effect of the written explanation conditional on that shared selection. The frequency in the actual folders is unknown.

## Reproduce the public audit

From this directory with the project Python dependencies, NumPy, editdistance and assertions enabled. The test suite compares 1,860 position problems and 5,040 masked problems against direct enumeration, and checks the gap offers, rotations and optional insertions separately. Resource warnings come from the imported worker file readers.

```bash
set -eo pipefail
python -B -W ignore::ResourceWarning -m unittest -q
GB_NO_1927=1 python -B panels65.py 2930 | cmp - late.json
GB_NO_1927=1 python -B gaps65.py | cmp - gaps.json
env -u GB_NO_1927 python -B panels65.py 1927 | cmp - early.json
```
