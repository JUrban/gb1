# Study 164 · Does agreement across nearby crops make a count safe to use?

Start at `8489aea6`, worker through Alice H113. In 163 the pooled
counter gave the right count on the page number 10 throughout. It
switched on the 9 in 35.19 with each training seed. I know the scores
on those development cases. Test the suggested rule without changing
the model, boxes or seeds.

* Primary rule. Say two if and only if the pooled model says two
  in **all** 25 crops within two pixels horizontally and vertically
  of the query. Otherwise pass. Compare answering every time as in
  163, accepting only two at one placement, and taking a unanimous
  count of either length. A pass keeps the unaided winner.
* At each of 163's 25 placements use a new window around that
  placement. In total the counter sees offsets from −4 to +4.
  Use zero outside the rectified leaf. No voting over seeds.
  Keep the proof search itself at the given placement.
* Check all 135 development crops from 162 at center, including
  matrix subscripts. For an additional paired test use every
  two-digit development page number ending in 6 or 9, both as a
  whole and with just its last digit boxed. Fix these rectangles
  before prediction. Document any hard separations or clipping.
  Report false calls on singles, pair coverage and passes. As a
  check on both halves of the same image count how often the whole
  gets two and its last digit escapes a false two.
* Use the same 100 one-premise changes and equal weighting as 163.
  Compare the larger 10 and 11 from 161 and the original subscripts
  on 35. Report exact readings, gains and losses with both
  normalizations over all shifts. Also check the intact controls,
  original exception and direct 10/11 exchanges. Use seed 162 first,
  repeat 163–166. I expect fewer losses and retained gains with the
  larger numbers. Look for stable errors on new singles. Require
  improvement over unaided on both shift means in each source
  condition and no new errors on intact or actual pages before
  suggesting the rule for a larger trial.

Development study only. No edition or benchmark edits.
