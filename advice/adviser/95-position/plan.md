# Does writing the same word later explain the extra tail?

Follow-up to 5abb0e8b, after checking for worker changes through
c0596ba9. I know the study 94 results. Before this plan I counted
eligible repetitions in the hand index and checked the following words.
No other clean spelling occurs both before *oder* and before *sein* in
the remaining development data. The position test below leaves that
specific difference unresolved. These are familiar development pages.

## Frozen comparisons

* Drop 25, 45, 64, 68, 85, 91, 108, 113 and 123 from controls,
  all flagged doubts and words shorter than three letters or not
  alphabetic. Primary controls use hand alignment. Repeat with hand~
  included, as on 108.14. Select the largest camera component by the
  study 89 rule. Never replace a failed selection with a more suitable
  word. Count failures and pairs with no measurable crossing.
* Primary comparison. Within each row and normalized spelling that
  occurs at least twice use the first and last occurrences by index.
  Require increasing box centers separated by at least .15 of page
  width. Compute the change from earlier to later in the horizontal
  run after mid-height, divided by component height, exactly as in
  study 94. Report median, signs, and how often either direction
  matches the smaller of the two observed B minus A differences
  on 108.13–14. Count the number of pages with positive or negative
  median change. Also report words ending in e and the cases where
  the later center is past .75 page width.
* To better match the target geometry, also take at most one pair per
  page and spelling, allowing different rows. The earlier center must
  be at or before .70 of page width, the later at or beyond .75 and
  separation at least .15. Minimize total absolute deviation of the
  two centers from .62 and .86, breaking ties by address. Select on
  the original index boxes before testing components.
* Repetition control. For each word repeated within at least two rows
  on a page, keep the two closest such rows in line number, earliest
  in a tie. Keep first and last in each, allowing smaller gaps here.
  Count both later tails as long as the smaller target change. Also
  compare the maximum within-position right-half cosine distance
  (earlier to earlier, later to later) with the minimum across-position
  distance. Use study 94 features. Count strict separation alone and
  in combination with the two increases. Check the left half too.
* Positive control. In every page with both e and en forms of a
  spelling, take the pair closest in horizontal position (ties by
  address) and measure long minus short. Report signs separately
  according to which is farther right. Keep the same measurement.
* I expect no consistent late increase of the size seen on page 108.
  Larger effects in both directions are plausible on individual
  controls. With so few double repeats, even zero matches cannot
  identify the disputed letter. No edit to the reading or benchmark.
