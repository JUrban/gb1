# Study 175 · Can the size of the writing choose the examples?

Start at `c2de39a0`, worker through `f99f1a49`. In [174](../174-transfer/README.md)
other page numbers helped on page endings but hurt on digits in formulas.
Can size and thickness recover the advantage of knowing the role of the
digit? Reuse the same 27 endings and 12 formula digits. This is a test
of example selection on familiar development material.

## Fixed choices

For each possible digit (2, 4 or 8) offer a pair of labeled examples,
one page ending and one formula digit. **Only one per digit** reaches
the 174 reader. Each ending comes uniformly from the unflagged endings
off the entire query photograph. First use the same page 35 subscripts
as in 174. Repeat with a uniform choice per digit among [173's](../173-examples/README.md)
26 denominator marks from pages 39 and 40. Those photographs are also
outside all queries. Average over every combination. Examples are at
center. No extra reader on skips.

Compare five choices from the same pairs.

* Match role, ending for ending or formula for formula.
* Toss an independent fair coin for each possible digit.
* Take the closer example by width and height of the tight ink.
* Take the closer by stroke thickness alone. Use four times the
  mean distance of ink pixels to the nearest background pixel,
  after subtracting half a pixel from each distance. Use Euclidean
  distances and a blank border. This approximates width on a long
  straight stroke and also responds to filled intersections.
* **Primary**. Take the closer by all three measurements.

Use squared distances between natural logs, with equal weight per
coordinate and a fair coin within `1e-10` of a tie. The three geometric
choices see no role, page or target label. Select again on each
query shift. Keep both gradient comparisons, agreement and ties from
174. Retain the two single-role baselines separately.

## Prediction

I expect matching all three measurements to recover at least half
the gain in correct readings from matching the role over fair coins,
with no increase in wrong readings over coins. Test each group
separately with the original page 35 examples at center. A nonpositive
role gain leaves that recovery undefined. Repeat at all 25 placements,
reporting means. Check whether the conclusion also holds without
the three flagged endings and without the seven 2s on page 83.
Compare against the alternative formula sources. Report how often
a matching role was selected even when not supplied. These trials
cannot establish a causal effect of pen width or a change in edition
quality. Do not change readings, doubt marks or benchmarks.
