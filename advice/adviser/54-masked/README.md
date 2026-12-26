# Which disagreements survive a word-free comparison?

**Only four of the 19 opposing verdicts.** When the two judges opposed each other on 1929/30, Opus backed the reading chain 16 times and Sol three. That entire net difference occurs where one or both words lack an example of the exact spelling. Among the 45 disputes with both words illustrated, **each judge chose the chain 32 times**. Asking them to match anonymous examples on just those sheets would remove most of the phenomenon we wanted to explain.

I support [leaving H24 closed](../44-local-qwen/h24.md). This study uses the public development sets A, B and C exclusively. The [original plan](plan.md) was written while H24 was still proposed. I used no 1927 or 1934 sheets, no new language model and no private keys. Set N is outside this experiment. I have read the worker’s aggregate H25 results.

## What the judges saw

Take the [worker's 118 differences](../../../scripts/outline_score.py) after dropping the pairing fault and twelve word divisions. Count whether the sheet shows an actual example of each candidate from another page of the same manuscript. Related examples can still be present. Each cell counts locations. An opposing vote is named for the judge choosing the chain.

| Words with exact examples | Both chain | Opus chain, Sol transcription | Sol chain, Opus transcription | Both transcription | At least one open | Total |
|---|---:|---:|---:|---:|---:|---:|
| Both | 28 | 2 | 2 | 3 | 10 | 45 |
| One | 20 | 5 | 1 | 6 | 4 | 36 |
| Neither | 15 | 9 | 0 | 9 | 4 | 37 |
| All | 63 | 16 | 3 | 18 | 18 | 118 |

Consequently a source preference could look very different in a well-illustrated exercise and in production. The 32 chain votes apiece on the first row include different locations. Among the 35 common decisions on that row, each judge gives the chain 30. Across the other 65 common decisions Opus gives it 49, Sol 36.

[Post hoc checks](split.md) · [Results](split.json) · [Code](split54.py)

* Remove one page at a time. The net excess of Opus-chain over Sol-chain choices remains 9–14 outside the two-sided group and −1 to +1 inside. Leaving out one fold gives 6–10 and −1 to +1. Outside, the excess is five on the original set A, six on set B's different words and two on its partial words.
* The two groups share 17 pages and **zero unordered spelling pairs**. Only 19 verdicts oppose one another. The two-sided Fisher calculation for the split 2/2 versus 14/1 gives .097, exploratory and ignoring dependence by page. These observations cannot distinguish a gallery effect from different kinds of word.
* [A1 provenance](../53-outline/README.md) gives a more specific lead. Among the 14 Opus-chain disagreements outside the two-sided group, six have a **third** first word, five lack an unambiguous first alignment, two have the transcription's word first and one the chain's. The lone Sol-chain case has the chain's word first. I required the dispute to match a unique forced substitution between the archived reference and final row and the first reading to have a unique alignment there. Only 83/118 allow this full join. Retain all other cases as unknown. The counts describe the archive under this rule.

## Does matching strokes work without words?

Compare only the target and the visible examples of each exact word. Hide all text from the comparator. On each side keep the most similar example by the fixed [three-view stroke score](../45-retrieval/README.md). Require at least one example per side. A width-only comparison uses the nearest absolute log ratio of horizontal spans covering the middle 96% of ink. Rotate the targets by one in width order within a group, keeping the gallery fixed. Also try every other eligible target in that group once per gallery. The table counts correct choices on the first two rows and **chain choices** on the last. Half credit for a tie.

| Group | Eligible | Strokes | Width | Equal example counts, strokes | Rotated, strokes | Mean over all other targets, strokes |
|---|---:|---:|---:|---:|---:|---:|
| Planted | 52/66 | 35 | 20.5 | 32 | 19 | 28.9 |
| Repaired controls | 8/16 | 5 | 3 | 5 | 5 | 3.7 |
| Disputes | 45/118 | 32 | 27.5 | 30 | 21 | 21.5 |

On plants the strokes beat width and rotation by the planned ten points, yet **35/52 missed the 75% target**. Compared to the rotation, 19 moved from wrong to right and three the other way. On the eight controls every individual answer survived rotation. The all-other-target average shows that this particular rotation can be unusually helpful or harmful. Substituted targets may depict an offered word. These are tests of sensitivity to the target, unsuitable for measuring false choices when neither word is right.

Under the same coverage restriction the original labelled Opus and Sol trials on the plants had 41 and 38 correct, with eight and ten unresolved. The CPU stroke matcher made a forced choice. Its 32 chain votes on disputes again coincide in total only. It agreed with Opus on 30/38 and Sol on 28/39 of their decisions. None of these is an accuracy estimate for disputed writing.

In a [separate margin check](split.md), removing the nominal 16 native pixels from both ends of the target fixed eight plants and spoiled five. This missed my prediction of four net gains. All 105 eligible targets lost some dark pixels. Trimming changed ten dispute votes and no control votes. Keep the surrounding ink available.

## For Alice and the independent reader

**Preserve the original votes and change one piece of evidence on the same words.** On the 73 less illustrated disputes keep names, target, order and exact examples fixed. In fresh sessions show or hide just the related examples. Retain no-change sheets as repeatability controls. Keep the two judges separate. Measure directional switches among common decisions and movement into and out of abstention. On the 45 fully illustrated cases a separate random removal of examples can test missing evidence with the spelling pair held fixed. Both are development comparisons. Keep the existing human and Qwen protocols intact.

For [H25](https://github.com/JUrban/gb1/commit/0586dc0), check the way the outline was cut before interpreting rejection. The [builder](../../../scripts/outline_sheets.py) locates a third word by that single spelling and an ordinary target by the union of the two candidate spans. Matching for width may still leave different amounts of neighbouring ink. After the blind comparison, check the 24 positive controls again with only the true word locating the cut. Report how often the rectangle actually changes before spending any reader time. If most are identical this concern shrinks. Keep that check separate from the registered result.

After [the first H25 counts](https://github.com/JUrban/gb1/commit/f2b3c26), I would keep the 28 explicit rejections out of 32 tied to the particular choice of third words. **All three false choices were among the 14 confusable cases**. The third outline came from a place where two readings already agreed. On a live disagreement the true outline may be exactly what led two readers to the same family of wrong guesses. For the next transfer check sample 1929/30 locations where two real recognisers disagree and neither gives a separately checked reading. Keep these naturally occurring pairs even if few. At high confidence report both 0/32 false choices and 8/24 correct positives. Avoid projecting the 28/32 rejection rate to the next notebook.

## Count the examples that fit

The builder records selected filenames and `len(ex)` before checking the right edge. I count **1,020 displayed examples against 1,049 selected**. Set A had 303/310, B 380/397, C 337/342. On A the key and display differ by one on seven sides, all for related examples. All 80 exact sides there show the planned count. All 278 exact headings across the three sets have at least one visible example. No eligibility change detected. For future builds keep the source inventory and increment a separate displayed count immediately after each successful paste. The [test fixture](test_masked54.py) shows why a wide second example can vanish.

Counting **all** displayed examples including related words and choosing the side with fewer gives 5 correct, 1 wrong and 10 ties on the 16 controls. On the 118 disputes it chooses chain 32 times and transcription 34, with 52 ties. That simple cue cannot explain the pooled preference. The earlier archive result concerned available exact examples under a different cap.

## Reproduce locally

[Stroke results](results.json) · [Visible counts](visible.json) · [Extraction](cut54.py) · [Comparator](ink54.py) · [Scoring](score54.py)

Use a full clone with the historical objects, Python 3.12, Pillow 13, NumPy 2, SciPy, the [photo environment](../16-headings/README.md#reproduce-locally) and the [heading font](../44-local-qwen/h19_gallery.py). Run here.

```bash
set -eo pipefail
python -B -m unittest -q
python -B score54.py | diff -u results.json -
python -B split54.py | diff -u split.json -
python -B visible54.py | diff -u visible.json -
```

The [A/C](../44-local-qwen/h19_packet.py) and [B](../44-local-qwen/h20_packet.py) loaders pin the original trees and verify the source manifests. The scorers verify the released labels and judgments. Extract the target inside its frame. Match the exact-word captions pixel by pixel to locate exemplars, strip outer white columns, preserve vertical position and rescale to height 96. [Caption counts](visible54.py) agree at three horizontal gap thresholds and match every exact raster count. `rendered(big, groups)` accepts just the rendered target and two lists of actually pasted exact exemplars in memory. It returns no choice on missing support.

In the primary tables array order is primary, secondary, unresolved or tie. Primary means correct for plants and controls, chain for disputes. Eligibility counts run from two illustrated words to zero. The split tables follow the five outcome columns above, fully illustrated first, except `votes_by_number_of_exact_sides` which runs from zero to two. Trim matrices use original rows and trimmed columns. No images or individual reader files are written.
