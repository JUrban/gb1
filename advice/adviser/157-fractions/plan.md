# Study 157 · How much of a Hertz table can the argument read?

Starting at `98ba9bfc`. Worker through H113. I know these examples,
[the earlier proof](../10-hertz-reply/README.md) and the
[reports on isolated digits](../../../reports/hertz_checks.md).
This is a development check. There is a discrepancy to keep separate
from judging the writing. In 40.04, 06 and 07 the unbracketed digits
in the [edition table](../../../annotations/formulas/p040.tsv) give
6 twos, 8 fours, 8 eights. Section 1b reports 6, 7, 9 for the 22
agreed cuts. The two uncertain denominators in 07 are extra.

* Transfer the scaled arrow locator of 156 unchanged from 31.05,
  including the later bottom margin. Inspect 38 and 39 and the dyadic
  list at the top of 40 (stop before the shorthand after its dashes).
  Mark live arrow centres by hand before scoring. Use the same
  tolerances as 156. Compare fixed size. Check what would be lost
  by requiring letter groups as in 156 on this different notation.
* Supply 40.02 and 03, the structure of the twelve sequents on
  04, 06, 07, integer subscripts and numerators only. Lose **all 24
  denominators at once**. Try each of 2, 4, 8 giving a proper fraction,
  independently even on adjacent repeats. No midpoint prescription,
  fixed return arrows, row maxima or ordering. Require exactly the
  increasing implications on the eighths grid, then independence
  under deletion of each of the 15 rules. Compare with also requiring
  the earlier rows through 04 to present the quarters grid on their
  own. Check which digits are forced in every solution, in particular
  the two in square brackets and the premise before the arrow into 3/8.
  Compare with hiding just the bracketed pair. I expect several
  table readings and the return arrow from 5/8 to force 3/4 more
  strongly than the premise into 5/8.
* Mark boxes for all 24 denominator digits from the photograph by
  hand before measuring. With the current row excluded use the
  nearest other example per class and the mean per class. Compare
  blurred masks normalized to a common square by cosine similarity.
  Exclude the bracketed digits as examples and from accuracy. For
  each row also hide all its denominators and combine these image
  scores with the proof constraint, giving only the unbracketed
  answers from the other rows. Report ties and numbers of possible
  readings. The two bracketed readings are **reconstructions**.
  Report their visual choices separately. No edition or key changes.

## Marks before measurement

Each row of `arrows.tsv` gives page, row, x, y. Count live
rightward arrows in sequents. Exclude the drawing on 38 and
the crossed-out writing on 39.13. On 39.04 I see shorthand and
a subscripted letter, no separate arrow. Include the mixed 38.06.
Search both whole leaves and y < 1300 on 40 (list through dashes).
Each line of `digits.tsv` gives row, x0, y0, x1, y1 in reading
order, right and bottom exclusive. Everything in rectified original
pixels. Use the 156 binary mask, crop to ink extents, resize to
32 by 32 and blur with sigma 1.5. Compare all three names first,
then filter to proper fractions, then require the argument to work.

## Follow-up after the first pass

Eight tables survived. All gave both bracketed 4s. Both isolated
classifiers put 4 first twice and matched all 22 other digits. Check

* the table count by separate forward chaining, and how often
  completeness alone forces these digits. Try changing one numerator
  anywhere to another odd numerator below 8 while hiding all 24
  denominators. Keep the first two rows supplied.
* the digit result with aspect ratio preserved, box shifts of up to
  two pixels on each axis, and one reference per class instead of
  all. Keep the target row out in every case. Compare with the two
  wave-one tables and the numerical tally in the isolated report.

The one-numerator search leaves 7/8 as a rival for the second
premise into 5/8. Use the preceding photograph's example 39.17
(3/4 → 7/8) as a gallery, one 3 and one 7 for all such numerators,
one 4 and one 8 for the binary denominator questions, square and
aspect-preserving masks. `parallel.tsv` gives page, source row
or 1-based target slot, numerator or denominator, label and box.
All 40 target labels are for selecting and scoring these contrasts.
I know the readings and marked the locations.

## Three answers after inspecting the eight survivors

The one-example reader varied across choices, and comparison with
39.17 changed under resizing. Simulate three correct digit replies.
Compare all 6 × 8 × 8 choices of one clear digit per class, allowing
any row and excluding those three from scoring. Read independently,
then restrict by numerator, then require one of the eight solutions.
Give the replies as hard facts in the joint test. Compare the number
of forced readings without image scores and a uniform random survivor.
For comparison allow a solver to ask about any three digits, chosen
to separate the eight survivors (ties in manuscript order). Check
whether three answers always suffice without relying on the actual
digits. Cases share a photograph and the eight answers are known.
