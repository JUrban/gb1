# Study 161 · Transfer the subscript check to page numbers

Start at `f55ab41e`, worker through H113. Study 160 left just one
handwritten 10 to test. Searching T/M lines on the same development
leaves also found no spare 10 in running text. Can we get one from
the pagination? This tests a change of context and scale.

* Take every eligible page number of at least two digits ending in
  0 or 1. There are 11 pairs from 10/11 through 120/121 after excluding
  the reserved photographs. Keep both sides of a pair together.
  Check for handwriting at the top and mark one box around each
  entire number, excluding punctuation where possible. Document
  any missing or mismatched labels before scoring. No individual
  digit boxes, parity, side, neighbors or file identifiers as features.
  I know the likely numbers and have seen some of these pages.
* Read the final digit, with the choice restricted to 0 and 1.
  Use 160's frozen loop on the right and mean cosine from single
  subscripts, excluding the target photograph. Compare matching
  the whole number to the original 10 and 11 from 35, even where
  the prefix differs. Add a comparison against always guessing 1.
  Report paired success, errors by digit and both normalizations.
  Check all 25 common shifts by up to two pixels on each axis.
* To distinguish scale effects from handwriting effects, repeat on
  tight masks resized to 30 pixels high with width proportional,
  area interpolation and threshold 128. This approximates the height
  of the two target subscripts. Do not treat this as fresh handwriting.
* If 10 and 11 are both present, try replacing **both** corresponding
  score vectors on the page 35 controls with those of the new examples.
  Use the original eleven definition crops. Test each method before
  and after resizing, on the intact controls and each 10 ↔ 11 exchange
  just as in 160. Also check the real 35.20 exception with those two
  other positions replaced. Distinguish pairwise preferences from
  winning among all legal lists.

I expect the loop to work on 10 and 11. A loop in the preceding digit
of 101 could trigger it, and an open zero could fool it. The last
digit alone may be insufficient to distinguish a new 10 from the
single-digit alternatives. No edits to the edition or benchmarks.
