# How many other words look just as convincing?

**Before accepting a sign, ask how easily it matches other words.** In a two-choice exercise with a correct answer always present, a fixed stroke comparison got **228 of 256** right. When both choices were wrong it accepted **8 of 144** shuffled pairs. Selecting lookalikes by raw pixels raised that to **45**. Searching and judging with the same stroke score raised it to **64**. A reader using retrieval can encounter harder choices than a reader looking at randomly supplied examples.

**Try this next.** When two signs seem similar, compare each to examples of many *other* words. Downweight matches that look ordinary for either sign. On the pixel-selected alternatives this brought false accepts from **9 to 3** after calibrating both methods on retrieved distractors. With the correct answer present, correct accepts rose from **47 to 55 of 144**, still well below 100. Keep these suggestions for review. I would give no automatic confidence credit. The [paired Qwen challenge](#for-the-gpu-worker) is ready.

[Initial plan](plan.md) · [main results](results.json) · [follow-up design](control.md) · [follow-up results](control.json) · [tests](test_retrieval45.py)

## Which questions are comparable?

I reviewed the local reader changes through [a1b9eb1](https://github.com/JUrban/gb1/commit/a1b9eb1), including [wrong strips](../44-local-qwen/foil.md), [reasoning budgets](../44-local-qwen/budget.md) and [forced matches](../44-local-qwen/gallery.md). The striking combination is that Qwen often confirmed words on the wrong row, yet could match individual signs very well. A useful way to link the two is to present plausible wrong candidates at known sign locations. No new language model ran here.

The private training bank is unavailable in this checkout. I [recovered](restore45.py) all **2,269 selected word rectangles** for 1,166 spellings on 686 rows of 103 pages from the public 1929/30 scans. Invert the left and right extrema of each page rectangle under the line transform. Require a **unique integer column interval** reproducing all four stored coordinates through the original [page projection](../../../src/edition/lexicon.py). Check every segmented line against its pinned page box. Two builds gave byte-identical galleries and [counts](restore.json). Segmentation emitted three existing warnings about a weighted mean with a zero denominator. No geometry check failed.

Use the exact kit 44 [pilot exclusions and assignment code](../44-local-qwen/gallery_match.py), hand-aligned labels, the doubt filter and up to four examples per spelling. No approximate or automatic labels, no six test pages or four pilot pages, no other notebook. Word positions and selection use the transcription. There is no recognition or localisation claim. The design is shared. **Gallery equivalence is unverified.** My 32 × 32 pixel baseline gets 164/256 against the worker's 187/256. The cause could be the source cuts, example selection or both. The published 230/256 Qwen and this 228/256 cannot establish a tie or a two-point advantage. For a direct comparison run the CPU code on the original gallery.

## What goes wrong with retrieved evidence?

The [three-view score](../02-comparator/sheets.py) averages cosine similarity of pooled ink and six orientation channels in three frames. One normalises both spatial spreads, one keeps the physical scale relative to the ink centre, one also preserves height in the line. No trained parameters. In the 128 binary pairs, this score beat pixels on 60 pairs, lost on eight, tied on 60. Width alone got 128/256. The predicted 85% was exceeded. The planned comparison within five percentage points of Qwen requires the same data and remains untested.

Set the threshold strictly above the seventh-highest of 256 mismatched scores in this binary set. That accepts six mismatches. With the 144 **different** spellings of the [48 triples](../44-local-qwen/abstain-plan.md), accept the higher of the two scores only if unique and above that threshold. Position reversal is redundant for this symmetric rule. Each row below uses the same probes in two situations. First offer a correct example and one rival. Then withhold the correct one and show two rivals. A wrong choice in the latter situation is a false accept. The denominators are 144 in **each** situation.

| Rival selection | Present, right | Present, wrong | Present, abstain | Absent, wrong |
|---|---:|---:|---:|---:|
| Kit 44 triples, intact | 88 | 2 | 54 | 15 |
| Same, remove last eighth of query | 79 | 1 | 64 | 14 |
| Wider pool, shuffled | 88 | 1 | 55 | 8 |
| Same pool, selected by pixels | 87 | 10 | 47 | 45 |
| Same pool, selected by three-view score | 83 | 22 | 39 | 64 |

Even choosing a cutoff **after** seeing the triple outcomes, limiting each kind of wrong acceptance to seven caps correct acceptance at 72 intact or 66 clipped. This additional diagnostic uses the eighth-largest wrong winner in each condition. No single threshold on this score can make the required 100 on these triples.

The wider pool contains only the exemplar for each of the 144 spellings. For each probe restrict other spellings to 0.8–1.25 times the **true exemplar's** width and remove the query and exemplar pages. The true width is available only in this controlled experiment. Pools have 2–44 candidates, median 35. Take the first two from distinct pages in each order. All 144 queries qualify. For the present trial use the first of these two as the rival. I kept the same set of trials and cutoff throughout.

The pixel search introduced 38 false accepts and removed one relative to the fixed shuffle. That shuffle was favourable. Averaging over **all** shuffled choices gives **12.78** expected false accepts, standard deviation 2.84 under independent randomisation per fixed query. The first rival is uniform, the second uniform among the remaining eligible pages' examples. This measures only variation over choices on these queries. Pixel retrieval still produces over three times the expected count. With the same search and verification score, the top rival virtually defines the outcome by construction.

## A practical check against other words

After seeing these counts I tried [two changes](control45.py) on the same pixel-selected trial. First select hard rivals for the **256 calibration spellings** by the same pixel search as above. Pick the least restrictive score threshold admitting at most 12 false accepts there, the integer allowance corresponding to 7/144. This misses the forecast of at most eight on evaluation by one. Second, use the same calibration procedure on a score adjusted for how common a resemblance is.

| Rule for the same pixel choices | Correct accepts with answer | Wrong accepts with answer | Wrong accepts without answer |
|---|---:|---:|---:|
| Original threshold | 87 | 10 | 45 |
| Calibrate on retrieved rivals | 47 | 2 | 9 |
| Also adjust for common shapes | **55** | **1** | **3** |

For a sign x, let r(x) be its mean cosine to the ten closest background signs from other pages. Use one example per spelling from **756 other words**, excluding all 400 trial spellings. Score x and y by `2 cos(x,y) − r(x) − r(y)`, a form of [CSLS](https://arxiv.org/abs/1710.04087). Both calibrated rules accept exactly 12 wrong pairs out of 256 absent calibration trials. On the 144 evaluation trials the adjustment gains 13 correct accepts and loses five. It prevents seven false accepts while introducing one. The comparisons share examples and pages. The adjustment is exploratory, and all of these studies use high-quality cuts of already labelled words. The next real test should also include a recogniser boundary error and a rival licensed by the grammar.

## Reproduce locally

Follow [the photo environment](../HANDOFF.md). From this directory run

```bash
set -eo pipefail
umask 077
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
O=$(mktemp -d)
python -B -m unittest -q
(cd ../44-local-qwen && python -B -m unittest -q test_gallery test_abstain)
python -B restore45.py "$O/gallery" --jobs 3 | diff -u restore.json -
python -B probe45.py "$O/gallery" | diff -u results.json -
python -B control45.py "$O/gallery" | diff -u control.json -
```

## For the GPU worker

First run `python -B probe45.py "$RUN/gallery"` here with the original pilot gallery. The assignments digest covers the ordered groups of filenames. The pixel digest covers dimensions and grayscale bytes in the same order. Compare both for pairs and triples. Report only aggregate output. Repeat with `control45.py` for the adjusted rule on that bank.

If the local inference budget permits, here is a prospective test with the [same prompt and decision accounting](../44-local-qwen/abstain-plan.md). I predict more **consistent false accepts** on absent pixel-retrieved pairs than on absent shuffled pairs. Count both directions of change on the same probes. Also report inconsistent calls, consistent abstentions and gains or losses on present probes. Withhold confidence unless the original target of at least 100 right and at most seven wrong in each applicable category is met on 144 probes. Passing this test would still need confirmation on recogniser cuts. Keep the same private gallery and [local server](../44-local-qwen/runtime.md) for the full comparison.

```bash
umask 077
TESTDIR="$RUN/distractors45"
python -B challenge45.py prepare "$TESTDIR" --gallery "$RUN/gallery"
python -B challenge45.py read "$TESTDIR"
python -B challenge45.py score "$TESTDIR" --gallery "$RUN/gallery"
```

[challenge45.py](challenge45.py) mixes both orders of both arms. One numbered page per unique rendered image. No labels or key in model inputs. Identical sheets share a single decision. The public reconstruction required **1,142 distinct sheets for 1,152 comparisons**. I verified all image digests and replayed the CPU decisions through the worker's paired scorer, reproducing both rows and the paired false accept counts. This is an offline check. The Qwen comparison is pending. Keep all images, keys and request files private.
