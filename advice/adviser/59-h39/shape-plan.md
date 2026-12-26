# Do predicted collisions actually look more alike?

26 December. The [sign result](signs.md) on 1927 does not use any
evidence that Bernays followed these rules. Test on the separate
[development gallery](edges.md) of 1929/30. The images and the
old edge classifiers have been studied. I counted support using
the index and b1 before specifying this comparison.

## Match the spelling change

Use the H39 prefix screen on every unordered spelling pair in the
gallery. The sign rules classify 232 as potentially shared and 1,507
as distinct. There are only eight triples matching the same starting
word, prefix length and rival length with one neighbour in each
class. Instead, compare **different stems** with exactly the same
common prefix length and the same two residual strings, including
the empty string. Order each pair by length then lexically. This
gives 45 eligible strata containing 115 potentially shared pairs and
86 distinct pairs before image exclusions. Do not compare two pairs
that share a word.

## A contrast with a left-edge control

Take the same image features as in [the one-outline test](production.py).
For each word pair average squared distance across the rightmost
40 percent of two normalized outlines from distinct pages. Average
across examples on the two pages first and then across ordered page
pairs. Do the same at the left. Exclude a word pair with no such
examples. Require both types of word pair in a stratum.

For each matched comparison score a win if the potentially shared
pair has smaller distance, half if tied. Average comparisons in each
stratum then strata equally. Repeat on the difference between right
and left distances, where smaller means that the right edge looks
more similar relative to the left. This controls in part for general
similarity of a stem, including shared short forms.

**Prediction.** Right edge win fraction at least .60, at least .05
above the left and at least .55 on the difference. Require all
three to call this evidence for a specifically terminal effect.
Report how much the scores move when omitting one page at a time
and when weighting each residual-string pair equally across prefix
lengths. Also separate comparisons needing both endings to drop.
Repeated forms and sparse cuttings make this a development test.
No picture can tell us by this statistic alone what the writer
omitted on a given occasion.
