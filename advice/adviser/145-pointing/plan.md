# Study 145 · What are three points worth?

Before scores. [144](../144-centre/README.md) improved from 69 to 92
correct on 147 sites for a narrow view when both examples and targets
were positioned by eye. With the wider view it went from 79 to 85.
Can we get much of the benefit when only the three queried letters
come with precise locations? H113 (worker through f99f1a49) flags
difficulty finding formulas in two dimensions. Is a better location
of one exemplar enough to help on other rows?

## Fixed conditions

Use [144](../144-centre/centre144.py)'s 157 letter sites, offsets,
operator information and archived marks on three photos of pages
47–51 of 1929/30. Familiar development data. No new readers or keys.
Reuse its primary full, all-row questions (47.16a right, 49.16a left,
51.11b left). Exclude the same ten question sites as 144. Change
only x at the examples, only x at the targets, and both. Reuse the
45 × 31 full window, 21-column narrow one and the same 231 shifts.
Names are simulated from the reference. Earlier photo wins ties.
Evaluate after all three replies. Report fixes and harms, also on
rows containing no question. Repeat with the actual archived answer
availability from 139, charging for missing replies.

Compare four ways to set x on each side.

* Original offset from the connective.
* Mean ink x in the original window as in 144.
* New automatic estimate. A letter spans a connected body even
  if the first window truncates it. Search a wider 91 × 51 window
  centred at the initial estimate on the same binary half-size mask.
  Use 8-connected component boxes of width 8–50 and height 10–40,
  area at least 30, missing the window boundary. Rank by squared
  distance between box centre and expected position, in units of
  15 pixels horizontally and 10 vertically, minus log area.
  Use the winning box midpoint x rounded to nearest pixel.
  Fall back to mean ink x if none pass.
* Marks from [144](../144-centre/clicks.txt). Only marks on queried
  examples count as a three-point system. Marks on targets are a
  diagnostic. Report distance to these marks and accuracy with all
  other photographs labeled too.

I expect narrow examples to benefit when pointed out, but less than
when pointing out the targets. Check whether a wider search brings
the automatic method closer to the marks than a single ink average.

## Dependence on which three questions were chosen

Enumerate every triple of one site per photo (31 × 68 × 58). For
each, score the 154 unasked sites and compare with original positions
for both widths. Average agreement and paired gains and losses over
triples, including the numbers of triples helped, unchanged and hurt.
Also compare on just the triples supplying the same three names in the
same order as the fixed test. Report the benefit of adding three
points to automatically located targets. This is a sensitivity check.
Never pick the best triple using the reference. The trials share
photos and labels, so their count measures coverage of choices and
cannot support a claim of new data or independent replications.
