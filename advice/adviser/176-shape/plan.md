# Study 176 · Does the shape of 4 travel?

Start at `644a8767`, worker through `f99f1a49`. The three inline 4s
in [175](../175-size/README.md) motivate this test. Can a choice
based on the slant and crossbar of a mark recover **other** 4s
without turning more 2s and 8s into 4s? Freeze the rule before
viewing the new locations.

## Inventory

Use [150's development rows](../150-renamings/find150.py).
On layer T replace each dollar-delimited span by a space, take
`(?<!\d)[248](?!\d)` and exclude all photographs for 35, 39, 40.
There are 21 occurrences on 15 photographs, eight 4s, twelve 2s
and one 8. Locate by hand with the text known. Record anything
missing, expanded from shorthand, struck or ambiguous before
scoring and leave it outside the single-digit test. Keep touching
neighbors or punctuation within a straight cut. Use tight Small
crops as in 174. These are new locations on familiar pages.

## Selection and reading

Use [175's pairs](../175-size/plan.md). Independently offer a page
ending and a page 35 subscript for each digit. Use only the 24
eligible endings, always dropping the target photograph including
its facing page. Repeat separately with page 39–40 denominators
instead of page 35. Keep the size and thickness rule for choosing
the examples of **2 and 8**. Only vary the example of **4**, on
every query regardless of what the text says.

For the primary choice use squared Euclidean distance between two
measurements on the tight binary masks.

* Slant is the median rightmost ink x in the upper band at 20–40%
  of height minus the same quantity at 75–95%, divided by height.
  Use row centers, lower endpoint inclusive and upper exclusive.
  Skip empty rows. If a band is empty use the nearest occupied row
  to its midpoint, preferring the earlier row.
* Estimate the crossbar's vertical position by the mean fractional
  row center between 30% and 80%, weighting each row by its ink
  pixel count to the fourth power. Use the same endpoint convention
  and fallback as for slant.

Compare with 175's size and thickness for 4, each new measurement
alone and always taking the formula example for 4. Split ties within
`1e-10` evenly. Use 175's two gradient comparisons with one example
per digit, all draws averaged exactly. No retries.

## Test

At the recorded boxes with page 35, I expect at least **one extra
correct 4** in expectation over size and thickness, with no increase
in expected false 4s on the other digits. Report wrong calls,
skips and 4s separately. Repeat across 25 query shifts by up to
two pixels per axis and the second bank of examples. Also replay
the 39 familiar marks from 175 separately as a diagnostic. No
edition changes or benchmark claims.
