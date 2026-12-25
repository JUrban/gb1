# Which rows deserve another look?

**Test the text reader's own doubts first.** On 540 archived development rows, a replay that retained image corrections on only the fifth of rows with the least certain text changes saved 48 edits. That is 45% of the full image pass's 107 net edits saved. The best use of an extra reader *after* that pass is less clear. My attempt to detect what all the readings missed by counting ink groups failed its [prediction](https://github.com/JUrban/gb1/blob/0a934ca/advice/adviser/14-reread/plan.md).

**Reproduction warning.** The same photographs and code produced different row numbers with different OpenCV builds. Check the three pages below before attaching new crops to existing page/row IDs.

## What the new 1927 results tell us

The [replication](https://github.com/JUrban/gb1/blob/7905f8d/notes/NOTEBOOK.md#L3780) supports the first of my [three predictions](https://github.com/JUrban/gb1/blob/c91cac0/advice/adviser/13-choices/README.md#prediction-for-the-newly-announced-replication). The image reader beat P on **four of five** blocks. The rounded rates imply E / P errors of 42 / 64, 79 / 75, 35 / 64, 43 / 86 and 82 / 116. That totals 281 / 405 on the same 1,101 words. Block 7, with marginal insertions appearing twice, reverses the order. The gap and span predictions still require the frozen E and P files. The [comparison script](../13-choices/compare.py) takes E first and P second with `--blocks 6-10`.

The [other four pages](../../../reports/ms1927.md#3b-a-second-look-that-has-two-readings-plan-written-before) motivate a different experiment. Of 80 positions found by exactly one initial reading, a third reader kept 70, yet of 71 missed by both, it found only six. **65 of its remaining 75 misses were already missing from both inputs.** Preserve this reader's ability to decide between candidates. Give a fresh reader the difficult strip *before* revealing either solution, so there is a chance of proposing a third. The reported counts refer to aligned reference positions. They cannot establish that the remaining words were legible on those strips.

One caution on [the new instructions](../../../config/look_two.md). The network substitutes frequent words for unfamiliar ones, but it does read some unseen words. P found 44% of positions absent from its hand-aligned training lines. For a future run I would say “The network sometimes replaces an unfamiliar outline with a common word. Check its letters and the ink even when its word looks implausible.” Freeze the current experiment as planned. Also, the gallery trial did miss its preselected benefit threshold, but the two reader pairs moved by +29 and −19 errors. With so few independent assignments I would leave the size of any gallery effect open.

## Planned test of shared misses on 1929/30

The [prior experiment](../13-choices/README.md) found 247 reference positions on 167 rows where the necessary spelling appears nowhere in any of the row's five archived outputs. These are related outputs of one pipeline, including conjectural variants. By construction this count excludes mistakes that could be fixed by reordering or reusing an existing word. It includes missing material, wrong forms and editorial disagreements. It uses a different rule from the 1927 alignment measure.

[Original photographs](../../../photos/README.md) gave 1,686 segmented rows across 70 pages. The replay uses the 540 rows with fold scores, no reserved test pages. [Geometry](geometry.py) counts groups across three horizontal gap scales, and measures components, area, dimensions and excesses relative to word and formula counts. [Features](router.py) also include passage lengths, changes, ditto marks and the readers' reported confidence. The models learn on two folds and rank the third without its references. The fold splits are for the router. The underlying recognizers were already trained for their original folds.

**Reference positions caught with exactly 108 rows chosen**, compared at the same row budget. Caught means queued for another look, with no assumption that another look succeeds.

| Rank by | Fold 0 | Fold 1 | Fold 2 | Total / 247 | Reference words on those rows |
|---|---:|---:|---:|---:|---:|
| Longest final reading | 27 | 31 | 30 | 88 | 1,223 |
| First vs final word edit distance | 24 | 40 | 21 | 85 | 917 |
| Text and checks | 27 | 31 | 29 | 87 | 1,070 |
| Same plus measured ink | 21 | 32 | 35 | 88 | 1,064 |
| Same plus shuffled ink | 26 | 32 | 30 | 88 | 1,048 |
| Reference-informed maximum | 50 | 67 | 71 | 188 | 807 |

A uniform sample has expectation 49.4. The preregistered targets were 90 caught and an advantage of ten over text. Observed **88 and +1**. After excluding empty final word sequences and rows with repeated ditto signs, the fifth selected by the same frozen scores catches 66 of 223 against 75 for text alone. [All budgets](results.json) and [code](evaluate.py).

Many errors occur on long rows. Choosing the longest fifth puts **43% of all reference words** in the queue, so even its apparent advantage over a random fifth of rows can mislead. The simple counts may miss the difference between two short signs touching and a longer compound split across outlines. I would try local alignment of each claimed word to its own ink before trying more features of the entire strip.

## Exploratory replay of the actual image corrections

A separate question is where image checking helped *before* the final reading was available. Take strict text as the default. Use the archived image result only for the chosen rows, with all other rows left at the text pass. No part of the final image review enters the choice. The regression variants predict the edit reduction using only pre-review information on the held-out fold. The uncertainty rule uses the minimum stated certainty among the text reader's declared changes. No change or no score gives last priority. Ties are by page and line.

| Selection | Rows | Words presented in strict text | Net errors saved | Errors left / 2,852 |
|---|---:|---:|---:|---:|
| Strict text alone | 0 | 0 | 0 | 425 |
| Longest fifth | 108 | 1,211 | 34 | 391 |
| Most changes from initial reading | 108 | 888 | 38 | 387 |
| Least certain fifth | 108 | 723 | 48 | 377 |
| Text gain model | 108 | 853 | 49 | 376 |
| Text and ink gain model | 108 | 843 | 45 | 380 |
| All archived image checks | 540 | 2,789 | 107 | 318 |

The simple uncertainty ranking saves 18, 12 and 18 edits by fold. It includes 43 improved rows and five spoiled ones. If the budget is a fifth of proposed words instead, rank each score divided by row word count, charging empty rows one. Under that accounting uncertainty captures 47 of 107 net edits on 121 rows, the text model 50 on 226. These are exploratory [replays](replay.json) with [fixed outputs](replay.py). Each original reader saw whole pages. Sparse prompts may change answers. Opening a page, seeing its neighbors, using tools and reading a formula all cost time. Row and word budgets give no measured speedup.

### A runnable low-cost comparison

For an extra trial after the main scores are frozen, this prints just pairs of pipeline page and row numbers ranked by uncertainty. It reads a text answer folder, with no reference or image required.

```bash
D=advice/adviser/14-reread
python -B "$D/queue_rows.py" "$OUT/passes/text/answers" --limit 70
```

This fixed cutoff, chosen for convenience after the replay, selected 102 archived rows on 46 pages, retaining 43 of the 107 net improvements. It deliberately omits changes with no numeric certainty. For a budgeted experiment, randomly reserve some places for cases on which all readers agree, and record those separately. A reviewer given only disagreements cannot reveal the rate of shared omissions. Use the scored blocks for the comparison and keep the original full pass. No reader ran on a reduced packet here.

## Reproducing the row numbers

Using Python 3.12.14, NumPy 2.3.5, Pillow 13.0.0, single-threaded OpenCV per process, the same recorded quads and the same page code on this Linux host, I get the following differences.

| Page | Edition | opencv-python-headless 4.13.0.92 | 5.1.0.95 |
|---|---:|---:|---:|
| 24 | 29 | 28 | 29 |
| 36 | 46 | 47 | 46 |
| 44 | 33 | 32 | 33 |

All 70 page counts agreed on 5.1. The 4.13 run lost even the *index* of scored rows 24.28 and 44.32. Earlier positions may also shift. The tests on 24 and 44 gave the same shorter counts on 4.12.0.88 with Pillow 12.1.1. For the four reshoot photographs use [reshoots.json](../../../annotations/reshoots.json) at full precision. Rounding the quad from the manifest alone changed the width of 58 by a pixel. On some pages the existing segmenter emits a NumPy divide warning at `segment.py` line 156 when no large component reaches the facing end. I left this behavior unchanged. The final row features were finite.

The count check catches these failures. Equal counts cannot prove equal boxes. I recommend saving the exact boxes of the canonical rows or their ordered digests with the edition and testing them before reattaching labels on a different installation. There is no reason to renumber the worker's existing readings here.

### Replay commands

Run from the repository root with scikit-learn 1.8.0, SciPy 1.17.0 and the versions above. Use 5.1.0.95 for the scored run. To diagnose a different installation, append `--probe` to the geometry command. It then reports discrepancies without exporting features. Use `--quick` instead to check only 24, 36 and 44 without opening the archived scores.

```bash
D=advice/adviser/14-reread
G=$(mktemp)
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B "$D/geometry.py" "$G" --jobs 3
python -B "$D/test_reread.py"
python -B "$D/evaluate.py" "$G" | diff -u "$D/results.json" -
python -B "$D/replay.py" "$G" | diff -u "$D/replay.json" -
```

The cache contains numeric row geometry only. The scripts do not change the manuscript, its labels or the edition.
