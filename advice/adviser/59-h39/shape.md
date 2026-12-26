# Do predicted collisions look alike in Bernays's hand?

**The test missed one of three registered thresholds.** The
potentially shared pair had the more similar right edges 64.05%
of the time. It also had the more similar left edges 59.35% of
the time. That gives a **4.70 point** difference against the
required 5. The final contrast, comparing right minus left
distances within each pair, gave 56.06%. Its target was 55%.

This gives a reason to keep studying [sign compatibility](signs.md)
as a description of a whole word. It is insufficient evidence to
attribute the effect specifically to the ending. The difference
between 4.70 and 5 points is small relative to uncertainty in the
measurement. Do not treat a compatibility flag as evidence that
Bernays left something out.

## How to read the comparison

Two spelling pairs undergo the same change after equally long
prefixes. The b1 encoder can give both words in one pair a common
sign sequence. The words of the other pair stay distinct. The score
is the fraction of these comparisons in which the first pair has
the more similar handwriting, with ties worth half. Each of the 44
surviving spelling strata has equal weight in the primary result.

| 1929/30 development gallery | Strata | Comparisons | Right | Left | Right minus left distance |
|---|---:|---:|---:|---:|---:|
| All matched changes | 44 | 216 | 64.05% | 59.35% | 56.06% |
| Require deletion on both words in the shared pair | 30 | 128 | 66.90% | 61.49% | 56.19% |
| Each residual string pair weighted equally | 16 types | 216 | 71.69% | 57.38% | 58.03% |

The last column counts wins after subtraction on each image
comparison. It need not equal the difference of the two percentages.
The secondary analyses vary with weighting and which comparisons
remain. The primary condition governs the conclusion.

Start with 201 spelling pairs in 45 strata. Six pairs have no
examples on distinct pages. Excluding comparisons that share a
word and dropping unmatched pairs leaves 107 potentially shared
pairs and 84 distinct pairs. Comparisons reuse words and pages.
Of 44 strata, 25 favor the prediction on the right, 11 oppose it
and 8 tie. On the right minus left contrast these counts are
20, 13 and 11. Dropping each of the 103 pages in turn leaves
40 to 44 strata. Right scores span 61.20–67.13%, left 55.19–61.43%
and the contrast 52.54–62.59%. These ranges measure sensitivity.

The separate 1927 H39 reader sees none of these classifications.
The gallery comparison uses real cuttings with expert word labels.
It has no labels for whether an ending is physically present.

[Plan](shape-plan.md) · [Code](shape.py) · [Tests](test_shape.py) ·
[Counts](shape.json). Two runs gave byte-identical results using the
[same b1 source pins](signs.md) and [image manifest](edges.json).

```bash
python -B -m unittest -q test_shape
python -B shape.py "$ROOT/data/ms1927/gallery" "$ROOT/data" | cmp shape.json -
```
