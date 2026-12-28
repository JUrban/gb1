# Retrieval check after finding the passages

I found 17–18 by concordance and read 25, 44–47, 50–52 and the note
on 55. I know the desired targets. Before trying the worker's row
ranker or any window scores, test whether it would have found 18
from the incomplete context available on 50. Use the same 76 leaves
and the second column only of the input to each collator. Do not
supply the proposed edits, the book terms or the missing formula.

* Query the [worker's row tool](../../../config/scholar_search/search.py)
  at 50.20, at the name of the operation on 50.17 and at the
  corresponding membership rule on 18.09, looking back in reverse.
  Use the first eight *distant* results. Expect at least one hit
  on 18 from 50.17. Check both page hits and hits close enough to
  show the full rule.
* Try five rows before, centred on, and after a missing row. Mask
  that row and count each distinct query stem once. Score each
  possible centred five-row destination with the worker's inverse
  document frequencies, once per common stem. Also try a single-row
  destination displayed with its neighbours. Take the best centre
  per distant page. Break ties by page then row, report the tie
  range for the target page. To find the **actual witness condition**
  the displayed five rows must cover 18.06–09 (reverse 50.17–19).
  Exclude struck words and test again with them included. Report
  the effect of withholding each individual query stem in the
  forward five-row prefix case. No tuning or generalization rate.
* Count a page containing a different proof of the same theorem
  separately from the stated target. The division into pages and
  the lexical search do not by themselves establish equivalence.
