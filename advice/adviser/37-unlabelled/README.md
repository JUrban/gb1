# Which gaps repeat each other?

**Three of the ten strongest comparisons share a German pair in the development reference.** I predicted at least five. Six strong matches are mathematical expressions. The conjunction of four marks can reproduce a formula, or just two outlines and a colon. I would use this search for finding comparisons, especially in the mathematics. It has no authority to copy a reading across pages.

[Plan](plan.md) · [rankings committed before text comparison](https://github.com/JUrban/gb1/commit/122e781) · [first look at the photos](visual.md) · [counts and ranks](overlaps.json).

## Same operation on known lines and on the gaps

Start from [kit 34's two address sets](../34-gaps/plan.md). The reference lines span 67 pages, the U lines 75. Compare lines within each set, always on different pages. Use left-to-right runs of four connected components in the [automatic inventory](../32-avoidance/README.md#search-results). Take the mean cosine for aligned components. Require at least two positions where **both** rectangles are 40 pixels wide or more and 45 high or more. Keep the best run for each unordered pair of lines. This leaves 97,773 eligible development pairs and 91,540 in the gaps. Sort by decreasing score then page, row and position. Greedily use each line once per ranking. No spelling or manual bounding box enters this ordering.

[Scores](overlaps.py) count a consecutive pair or triple shared **anywhere** in the two normalized texts, with at least one word of length five or more. This can both miss an inflection and count a match in the wrong place. Use word references on development, the earlier machine proposals in the gaps. The latter measure only agreement. Each cell gives pairs / triples.

| Search | Development 10 | Development 20 | Gaps 10 | Gaps 20 |
|---|---:|---:|---:|---:|
| Four | 3 / 1 | 5 / 3 | 3 / 1 | 6 / 3 |
| Four, no size check | 2 / 0 | 5 / 1 | 2 / 1 | 3 / 1 |
| Three, same size check | 4 / 2 | 6 / 3 | 3 / 1 | 6 / 2 |
| Four, reverse one side | 0 / 0 | 0 / 0 | 3 / 1 | 3 / 1 |

Without any image or size constraint, only 245 of 138,147 possible development pairs share a qualifying word pair, 51 share a triple. There are 77 rows with no scored words. In the gaps, 38 of 536 lines lack machine proposals, leaving 121,434 of 140,785 comparisons with both texts. Of those, 464 have pairs and 58 have triples. All top twenties have readings. The totals describe opportunities before removing repeated lines.

## What the actual marks show

* **19.20 and 42.12**. I recognised a comma followed by *so bekommen wir* on both lines and on 84.19, after seeing the same sequence on 17.05 in [the previous study](../34-gaps/README.md). All three predictions agree with the available texts. Both 28.07 and the previously studied 107.08 repeat this in the thirteenth gap match. Another pair, 28.20 and 50.23, has *so bekommt man*. Compare the pen strokes as well as subject and verb before choosing an ending.
* **29.19 and 48.12**. The first outline looked the same. I doubted the second because of its tail. Both machine proposals end *ergibt sich*. In contrast, the match at 18.13 and 42.15 is **→ A))**. The agreement on *die Formel* is incidental.
* **8.20 and 9.15**. A near-perfect visual repetition at the ends. The reference gives *disjunktiver Normalform* after a stop on the first, *disjunktive Normalform* on the second. The first looks grammatically doubtful. This comparison receives no text credit.
* **114.12 and 115.10**, the strongest gap match, have **𝔄(A)**. The letters have different roles. They lead to [the two orders of quantification and an abbreviated formula](../38-binding/outcome.md). A much weaker analogy links 93.17 to 115.11, with different argument types. See also [the next definition](../39-zahlsein/lead.md) on 117. No adjacent word credit for either formula match.

## Replay

From this directory use [the private component inventory](../32-avoidance/README.md#for-the-worker). Each entry in [pairs.json](pairs.json) gives page, zero-based row and zero-based starting position on each side, then score. Both starts count from the left even in the reverse control. The pattern in the scores has one character per rank, 3 for a triple, 2 for a pair only, dot for neither and dash for a missing reading.

```bash
umask 077
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B -m unittest -v
python -B pairs.py "$O/census.npz" | diff -u pairs.json -
python -B overlaps.py | diff -u overlaps.json -
python -B view37.py "$O/census.npz" "$O/vis37" --seed 571
```

[view37.py](view37.py) makes the first ten comparisons in each set from the original photos. Give only the reader folder to a fresh reader, with a new seed. Keep the key and all crops outside the repository. I inspected both sheets before joining the rankings to text. I knew portions of the manuscript and had already explored several matches.
