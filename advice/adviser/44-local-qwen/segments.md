# What words can the short Qwen reader still reach?

On the [25 development pages of fold 2](forward2.md), choosing
one numbered line saved 22 word errors, leaving 299. Some lines
may contain two separate difficulties for which different numbered
answers contain the right word. Estimate how many additional errors
one could remove by choosing a reading for each part separately.
This is a ceiling study using frozen outputs. No reader gets any
new information and no beam or prompt is tuned to the key.

## Fixed before checking the remaining errors

Use the original 25 CPU replies and the exact options Qwen saw.
Verify the seal and replay against the packet. Respect the spacing
rule on every option. Score all 189 clean rows (1,093 words).
Leave every row without an offered choice unchanged, including in
the full beam comparison. Retain the cost of the other 343 rows in
the target counts and number of decisions. Do not use any other
notebook, reserved page or still open panel.

* First measure the best displayed **complete** line. Count the
  remaining avoidable errors separately for rows where Qwen
  changed the text and where it stayed with first.
* Use a word as a divider only when it is alphabetic, at least
  two characters long, occurs exactly once in every displayed line,
  and precedes or follows every other such candidate in the same
  order in every line. Reject both members of an inverted pair.
  Compare literal whitespace-delimited tokens, including punctuation
  and formula markers. Keep each divider exactly once. Allow any
  displayed stretch between consecutive dividers, including empty
  stretches and those before the first or after the last divider.
  Assess the minimum possible edit distance over these recombinations
  by advancing an edit-distance table across each branch and merging
  at the next divider. Check against exhaustive enumeration on small
  examples. Also measure combinations with the same rule but allowing
  only branches with the **same number of formula markers as first**
  within each stretch. Give their best errors relative to both first
  and the unrestricted complete-line score.
* Separately measure the best complete member of the original
  recogniser beam including undisplayed candidates. Count occurrences
  of reference words absent from the entire set of displayed options,
  then from the entire beam. Also count deficits allowing each token
  the maximum multiplicity found in any one option, including the
  first reading. These are optimistic lower bounds on residual errors
  in an individual whole-line selection. They do not measure ink loss.

If the unrestricted combinations remove at least eight errors beyond
the displayed complete-line ceiling on at least four pages, and
the constrained version still removes at least five, try a separate
Qwen segment-choice test. If the full beam instead adds at least
ten over the displayed complete-line ceiling, investigate a different
way of selecting which alternatives to show. Report both thresholds.
A large gap from Qwen to the best displayed line is evidence of room
for better selection within the same budget.
