# Why did both views always prefer a repeat?

The [primary run](inventory187.py) flagged all 34 sets. On the
two originals the independent reader chose 12 for 11 on page 83,
and 21 for 11 and 22 for 12 on page 86. Every mistake added a
2. Each complete assignment has exactly four 2s. Subtracting a
constant from the similarity to 2 leaves their ranking unchanged
but can change the repeat warning. Check this explanation on
the primary cut before tuning any threshold.

* Use the two 12s from [93.05](../162-count/matrix.tsv) as a
  separate, familiar calibration photograph. For each view take
  the mean of the four half margins (similarity to 2 minus
  similarity to 1). Subtract this mean per proposed 2 from
  every candidate on 83 and 86. Only the aggregate balance of
  1s and 2s on 93.05 matters. No test mark sets the offset.
* Compare with centering on the eight halves in the current
  shuffled set itself. This assumes balance even when one
  substitution has changed it. Report the 12 ↔ 21 exchanges,
  which preserve the total number of 2s, separately.
* For each original, find the interval of offsets in each
  view where the best complete assignment scores at least as
  high as **every** assignment with one repeat. If the interval
  is empty, a shared offset in that view cannot fix the warning.
  This is a diagnostic, never use the resulting endpoints to
  classify the simulations.

Report the same flags against the original targets and compare
matched rankings and exact assignments. I expect at least one
false alarm on an original to disappear with centering on 93.
Treat both checks as exploratory.
