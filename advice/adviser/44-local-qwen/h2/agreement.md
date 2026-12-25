# Can Qwen4 corroborate its own formulas?

[Alice's H12](https://github.com/JUrban/gb1/commit/ab76f7d) reports that
two Opus readings agreed on 57 of the 71 longer formulas. Of these, 41
match the key directly and 54 survive inspection of the handwriting.
Important distinction for automated checks. Preserve both counts. In
particular, key disagreement alone does not establish a bad reading.

The local transfer has to find formula boundaries without a key. Test
whether a second presentation helps on the [five guide pages](README.md#the-text-examples-helped-more-than-the-illustrated-guide).
Use the frozen AMD Qwen4 Q5 outputs on 40, 73, 86, 110 and 111, 117 rows
including 96 labelled rows with 125 reference expressions. The aggregate
single-presentation results are known. Register before examining shared
predictions. No new inference or changes to the notebooks.

## Procedure

Take the text examples as first reader. Compare with the enlarged crop
without examples (primary), then with the illustrated examples. Both
use **the same weights**, which could repeat errors. For a control pair
each text row with the second reader's next physical row on the same
page, wrapping round. Rotate before dropping unlabelled rows.

* Use the original H2 symbol rules including scope braces. Never use
  the key to choose which outputs correspond. Two missing, blank or
  question-mark answers do not establish agreement.
* Find every maximum-length ordered matching of equal expressions
  between the two lists conceptually. Keep only index pairs present in
  every such matching. Thus two copies of the same symbol opposite
  one copy give no secure position. Score these retained expressions
  in order against the original key by the original H2 rule. Also count
  the stricter case of identical nonempty, fully valid lists.
* Report retained expressions, in-order exact matches and reference
  counts overall and by symbol length (1–3, 4–10, 11+). For the split
  repeat the in-order scoring within each length band. Keep the overall
  score separate since a crossed match can look better after splitting.
  Also score all expressions of length four or more together.
  Report actual precision and coverage, including on empty-reference
  rows. Give per-page totals for the primary pair.

My prediction is that even the primary pair leaves at least three
wrong matches and recovers fewer than ten longer expressions exactly.
To consider a **review hint** for longer expressions, require at least
ten correct on at least three pages, at least 90% precision and five
more correct than the shifted control. No unattended publication on
this evidence. The unit is a key expression, without visual
adjudication. Alice's readers, formula boundaries, page set and
inspection policy differ, so the percentages cannot be ranked directly.
