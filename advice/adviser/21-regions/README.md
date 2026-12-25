# Find a whole passage without reading the words

**I would try one extra look at manuscript page 14, around the arrow.** The selected region runs from y 1316 to 2016, full width. It contains two short lines set apart on the right, and their long curved pointer. I verified the crop against the page. A different pair of lines crosses most of the upper half. It extends far outside the crop. Give the reader an overview too. Ask where the two lines attach, mark the extent of cancellations and record the drafts separately. The test here is whether the reader receives a useful visual unit. No 1927 transcription went into choosing the crop.

## Which cue gets the passage?

[Plan](plan.md) • [manual marks](marks.md) • [first failures](development.md) • [frozen detector](https://github.com/JUrban/gb1/commit/b653b59) • [results](results.json).

For each rectified page allow at most one full-width crop 700 pixels high, one quarter of the page. Count a hit only when **the entire marked interval** lies in the crop. On the seven additional 1927 pages I recorded nine large changes of layout at preview resolution before running the detector. Four pages have such marks. I marked conspicuous small cancellations separately. These are my visual judgments on this sample, without an independent annotator or word-level adjudication.

| Selection | Sent of 7 | Large of 9 | Small of 10 | Uncertain of 5 | Development hits on 20, 21 |
|---|---:|---:|---:|---:|---:|
| Always take top quarter | 7 | 2 | 0 | 0 | 2 |
| Long strokes | 7 | 2 | 1 | 0 | 0 |
| Shared ink | 7 | 1 | 2 | 1 | 1 |
| **Both signals near each other** | **5** | **4** | **1** | **0** | **2** |
| Uniform random y, expectation | 7 | 0.91 | 1.95 | 0.37 | 0.14 |
| Oracle placement, separately optimized per column | ≤7 | 5 | 6 | 4 | 2 |

The four large hits are the crossed top of 12, the aside and arrow on 14, the interlinear material on 16 and the separate upper-right part of 78. On 15 the window catches a small alteration. The combined method abstains on 91 and 104. Across the original 15 and these 7 pages it sends 17 of 22, about **19% extra page area** plus any overviews. No claim about token cost. Most misses of large changes reflect the budget. There are several on 12 and 14, one taller than the window. A better placement on 16 could get two. Expanding each marked interval by 40 pixels on each side lowers the combined count to three. Shrinking by 40 leaves four and raises top-of-page and strokes to three each. A few boundaries matter.

The detector sees a dark edge on 20 as a vertical line 1,912 pixels tall. It detects the crossed paragraph on 14 via two oversized paths, one in each direction. These are the only two pages with oversized stroke detections here. **Show an overview before trusting a crop.** The signals can include binding shadows, ordinary rules, and unrelated text in the space between two shared marks. This selector is weak at finding small cancellations. None of the counts measures words recovered.

## How to run it

For a single full-size rectified colour page, from this directory. Use Python 3.12 and the dependencies in [kit 14](../14-reread/README.md#reproducing-the-row-numbers), especially OpenCV 5.1.0. Use a new private destination for each page. The default `stroke` is the first baseline. Specify `joint` for the combined detector.

```bash
O=$(mktemp -d)
python -B locate.py "$PAGE" "$O/example" --method joint
```

Use `--check-lines "$LINES"` when the original pipeline lines JSON is available. If a candidate exists, give only `example/reader` plus an unlabelled original overview to the layout reader. The reader folder has the exact PNG region and a short task. Otherwise there is no reader folder. In either case `selection.json` records boxes in zero-based half-open page coordinates, indices of supporting signals, oversized signals and counterfactual selections. All photos and their derivatives stay local.

[locate.py](locate.py) takes the clean mask and closes pinholes with an elliptical element of radius 3% of local text scale rounded to pixels, at least one pixel. In each component, find the longest ink path advancing one column at a time with a vertical step of at most one pixel. Repeat transposed. Keep paths at least six local scales long. Ignore vertical paths centered in the outer 3% of the width. The stroke weight is squared path span. For the other cue use the area of each pair's shared components [as before](../18-ownership/README.md). For the combined detector give one vote to the union box of a path and a shared pair if their boxes are within one text scale along both axes. Multiple votes can refer to the same ink. Sum the weights of fully covered cues for each possible window. Choose the topmost optimum, then recenter on its included cues, staying within the page. With zero score, abstain.

Reproduce from this directory including all 22 already scored pages. The [seven added ones](selected.py) use the old page map. IMG_1144_S requires forcing a single leaf. Confirm any intended live reuse against the actual row rectangles. We check the aggregate counts here against our own reconstruction.

```bash
O=$(mktemp -d)
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B ../18-ownership/reconstruct.py "$O/pages"
python -B selected.py "$O/more"
python -B assess.py "$O/pages" "$O/more" --jobs 3 | diff -u results.json -
python -B locate.py "$O/more/p014.png" "$O/aside" --method joint
python -B -m unittest -v
```

[Tests](test_regions.py) check path finding and optimum placement against exhaustive search on 100 small random examples each, edge exclusion, voting, abstention and the saved measurements. [Assessment](assess.py) uses the fraction of all 2,101 possible vertical starts that cover each mark for the random control, and exact maximization for the upper bounds.

## What I would test next

Select a new batch by geometry **before** any rows are judged lost. Compare equal reader budgets for the joint crop and the same ordinary strips in shuffled assignment. Give both arms the same page overview. Require a box, a role, and proposed links such as “continues”, “inserted at” or “replaces” before words are supplied. Score the attachment independently of the resulting words. Include empty detections and false alarms. Freeze the result. Then compute the original word scores with at least two predeclared presentations, surviving only and all layers in the editor's order. An order inferred after looking at the answer remains an oracle. A small model trained on the verified links could propose the next reading unit even where a long pen stroke is absent.
