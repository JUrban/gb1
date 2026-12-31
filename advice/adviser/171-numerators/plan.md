# Study 171 · Read the top digits before accepting a premise swap

At `1dcffb80` with worker through `f99f1a49`. The order search from
[170](../170-holdout/README.md) sometimes called (¼, ¾) a swap.
It has several possible pairs to choose from. First count how often
it actually claims **(½, ¼)** on 40.06. Can a check of just the two
numerators catch the remaining mistakes without losing real swaps?

* Replay 170's square order search at zero cutoff across all 25
  shifts and 72 page 39 galleries. Use 30 intact pairs, the same
  30 reversed and each of the three ¾ substitutions at position 13.
  Also cross every quarter at 12 with every ¾ at 13. Exchange the
  quarter with the original, copy the ¾ as in 170. The original
  three are a subset. No disputed mark is graded, moved or queried.
* Separate an alarm anywhere, a reversal at 12–13, and the specific
  reversed reading (½, ¼) there. Other proposals go to review.
  Compare accepting this last claim directly with requiring two 1s.
* Primary reader uses the centered 1 and 3 from the definitions on
  page 35. Apply [166's gradient descriptor](../166-reader/read166.py)
  separately with square and aspect-preserving resizing. Use the
  same Small numerator windows as 170. Choose the nearer class by
  dot product in each view. Require agreement, passing on a split
  or a tie within `1e-10`. Either 3 objects to a swap of ½ and ¼.
  Two 1s support it. Otherwise pass. No other input to the check.
* Compare with the same gradient reader given the page 39 examples
  used by the proof search, and with blurred mask similarity on
  those examples, again requiring agreement of the two views.
  Separately check the isolated votes across all agreed numerators.
  Report 5s and 7s as outside the two choices.
* Count proposals supported, opposed and left open. Score an
  unsupported true reversal as lost, including a pass. Require at
  most 5% false acceptances for **each** quarter and ¾ pair and
  at least 95% true acceptances for **each** reversed pair. Also
  count intact false alarms and report effects per donor. I expect
  the independent examples to catch most 3s but lose some swaps
  when a 1 is unclear.

This is a controlled check on previously studied development images.
The 72 galleries give the primary reader only one vote per crop.
Rejecting a proposal does not identify the correct replacement.
