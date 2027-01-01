# Study 186 · Which half contains the 2?

Start at `b3099318` with worker notes through `f99f1a49`.
[185](../185-numbers/README.md) supplied the position of a 2 in
each number. Can one example find it when only the outer box is
given? What if there are zero or two 2s? This is retrospective.
The handwriting, labels and some nearest matches are familiar.
Freeze the comparison before computing the side scores.

## Materials

Use all 28 complete two-digit indices in [162](../162-count/matrix.tsv)
and both [page references](../185-numbers/references.tsv) in 185.
The final cropped 22 on 83.09 stays excluded. There are ten 12s,
five 21s and five other numbers with one 2. Thirteen have 2 on
the right. The remaining boxes are five 11s, three 22s and two
13s. Keep all ten as controls. Labels are working readings.
Give each box one vote and show results by photograph too.

Use [185's cut](../185-numbers/numbers185.py) with the same
small-component filter. Repeat two pixels either way. Compare
separate components to straight cuts on the same eligible subset,
then use components where available and the original cut elsewhere.

## Rules and predictions

Use cosine similarities of the two gradient views from 185.
Treat differences of at most 1e-10 as ties. Use only image features
to score the sides. The main reference is 40.03a. Compare to always
guessing right and to the exact average over all eight denominator
2s on page 40. Count wrong answers and skips separately.

* With the promise of one 2, choose the side with greater mean
  similarity to the reference 2. Skip a tie. I expect 40.03a to
  find at least 16 of 20 and beat the average denominator by at
  least two boxes. Show 12s and 21s separately to reveal side bias.
* Add one example of 1 from [35.11](../159-slip/indices.tsv).
  Rank instead by mean similarity to 2 minus mean similarity to 1.
  Does that help when deciding between 12 and 21?
* Without the promise, compare each half with both examples.
  Require both views to prefer 2 on the same side and both to
  prefer 1 on the other. Otherwise do not name a side. A vote for
  1 here means closer to the alternative, even for a 3, 5 or 6.
  For comparison also try just requiring both views to agree on
  the side closer to 2, without using a 1. Each answer on a control
  is a false assertion of exactly one 2. I expect the two-example
  rule to locate at least 12 of 20 with at most one wrong side
  and at most one false assertion among the ten controls.

The forced choices only test orientation. A reader that requires
one 2 cannot independently confirm the number of 2s in a formula.
No edition, training data or benchmark changes.
