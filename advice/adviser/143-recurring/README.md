# Study 143 · Which handwritten letter should a scholar name?

**When examples are scarce, ask about a shape that recurs where the
reader is struggling. Then look back.** In a simulation starting with
no labels, one reply per photograph led to 110 correct letters in
215 unqueried positions. Always asking for the least familiar shape
after the first photograph gave 86. Both readers used the same
nearest-example matcher on Bernays's actual handwriting.

That leaves 105 misses even with the better strategy. The reader knew
where each letter was. The test measures agreement with an existing
transcription at selected positions. It does not measure continuous
reading, word error, or performance against a human.

[First plan](plan.md) · [Sequential plan](followup.md) · [Further checks](robustness.md)
· [Image reader](letters143.py) · [Pair scoring](score143.py)
· [Reading in order](stream143.py) · [Checks and transfers](robust143.py)

## Reading in manuscript order

Use 246 single-letter positions on 57 rows of 20 development pages of
1929/30, from 16 photographs. Pick one position per photograph. Simulate
a reader naming that letter correctly according to the archive.
Save only the 16 labeled examples, including the pictured strokes.
Score on the same 215 positions after excluding **every question asked
by either policy**. Both ask about the same B on page 22 to start.
The remaining requests all differ.

| Which shape to ask about | Different letters learned /24 | Earlier replies only | Include current reply | Look back with all 16 |
|---|---:|---:|---:|---:|
| Least familiar | 10 | 46/215 | 61/215 | 86/215 |
| Recurring | 9 | 57/215 | 93/215 | **110/215** |

The earlier-replies column is computed separately at each photograph.
The first has no examples and scores zero. The current reply fixed 39
and broke three for Recurring. Looking back then fixed another 24 and
broke seven. The nine names cover 175 of the 215 target letters, against
166 for the ten. Even perfect matching to the nine would miss 40.
This sequential experiment followed the paired result below.

### Where looking back helped

In 21 of 24 fixes, the required name was absent from the examples
available when the target was first read. Ten come from a single
capital A on [29](../../../edition/pages/p029.md) at (1336, 1048)
in rectified pixels. Back on [22](../../../edition/pages/p022.md)
the only possible first answer had been B. The other gains include
two f's on 31 from 32, two u's on 31–32 from 43 and four c's on
31–32 and 53 from 55. A y from 104 fixed one letter on 51 and one
on 60, but also turned a correct B on 29 into y.

For Alice, **keep the source of each proposed change**. If the
scholar disputes the A on 29, all ten repairs need review together.
For a direct test, hide that example's label and ask whether a formula
on 22 can identify its role before looking up another A. Keep the
earlier B choices and the y false match in the review packet.

### Dependence on the start and the comparator

* Rotate the starting photograph through all 16 positions. Recurring
  wins 16 times after the current reply and 16 after looking back.
  The final advantage ranges from 2 to 72, averaging 22.94 letters.
  With earlier replies alone it wins ten and loses six.
* Remove each photograph entirely and reselect all remaining requests.
  The final advantage ranges from 6 to 33. Removing 22 gives six.
  Removing the 122–123 photograph gives 15. The common recipients
  change with the questions.
* In 2,048 simulated uniform draws, choose one random position on
  each photograph, including the first. Exclude both policies' questions
  afresh for each draw. Recurring beats Random 1,935 times after
  looking back, ties 22 and loses 91. On average it gets 107.85
  against 86.62 on 215.49 positions. These repetitions measure
  sensitivity on the same ink. They supply no new test pages.

## First experiment with a fixed set of examples

For each target photo train on each of the other 15 in turn, giving
240 requests per strategy. Also try all other photographs at once.
Ask once on the target. For each trial remove both requested
positions from **all** three scores. Repeat with both entire rows
removed. A position can be tested 15 times with different sources.

| Already labeled | Recipients | Before | Least familiar | Recurring | Recurring fixes / harms |
|---|---:|---:|---:|---:|---:|
| One photo | 3,214 | 675 | 979 | **1,257** | 633 / 51 |
| One photo, other rows only | 1,793 | 397 | 574 | **766** | 398 / 29 |
| All other photos | 214 | 138 | 142 | **146** | 8 / 0 |
| All other photos, other rows only | 110 | 75 | 75 | **77** | 2 / 0 |

With one source, 2,133 of 3,214 recipient labels are absent from
the source alphabet. Recurring fixes 536 of these, Least familiar
293. On already represented letters Recurring gains 97 and spoils
51. Summing over sources, it beats Least familiar on 13 of the 16
targets and loses on three. The photograph of 122–123 supplies
124 of its 278 extra correct readings. Outside the queried rows
the advantage falls to 192 in total but grows as a share of the
remaining positions. Of 14 targets with recipients there, nine
win, three tie and two lose. With the larger gallery only five
of 214 recipient names are missing. My concern about net harm
with that gallery was not borne out.

**Could we just have guessed a common letter?** Keep the query,
its answer and each original reading. Randomly reassign the
similarities to the new example over the scored recipients. The
exact expected net gain of Recurring with one source drops from
582 to 345.51. Thus 41% disappears, short of my prediction of at
least half. The reply itself and the distribution of its scores
already help a lot. With the full gallery the shuffled gain is
−0.46 against eight for the real matches.

For a separate cost comparison score all positions except the one
each reader asked about. With one source, mean net corrections per
request are 2.73 Recurring, 1.71 uniform random and 1.48 Least
familiar. With all other sources they are 0.75, 0.17 and 0.44.
Uniform means are exact averages over candidate requests.

## A case where the strategy fails

On [66.12–14](../../../edition/pages/p066.md) the two clearly
repeated x's on each of the first two lines are valuable examples.
Yet over 15 galleries Recurring always picks a right-hand argument,
ten times the b on line 13 and five times the a on 12. Least
familiar asks for x nine times. Recurring loses four net against a
gain of 17 for Least familiar. A large improvement in visual
similarity can occur between **different** letters in similar
parentheses.

The [worker's H77–78 checks](../../../reports/scholar_loop.md)
already question the c on 66.14. A renaming of the bound x to y
in the preceding line would leave b on the right, and the two
archived sign judges both read b. I also see a similar stroke to
the b above. The literal reading is still disputed.

As a sensitivity check, substitute all of their agreed alternatives
from those seven questions wherever present, changing training,
replies and evaluation together. Five appear here, two each on 60
and 123 and one on 66. The two requested positions on 118 are absent.
The one-source gains change to 581 against 307, on 66 to −2 against
17. On the full gallery they become nine against three. Sequential
final scores become 111 against 87. The conclusions survive. Keep
the edition unchanged.

## Implementation and limits

Take the alphabetic formula positions of [105](../105-flanks/README.md).
Exclude the entire camera image shared by 24 and the reserved 25,
leaving 246 of 269. Check camera IDs against all six reserved pages.
The positions came from two locators agreeing, with 39 hand positions
on 122–123. The panel was built to check formula letters. It
overrepresents some repeated shapes and uses familiar photographs.

Use the [138](../138-repeats/read138.py) blurred 45 × 31 patches
on half-size ink masks. Compare by cosine over 231 shifts. A query
adds one labeled shape. Recurring maximizes the sum of positive
improvements over existing best similarities, excluding its own
site. Least familiar minimizes current best similarity. Neither
uses the target names for selection. Earlier examples win exact
ties. For the shuffle expectation each recipient gets a probability
of updating equal to the fraction of incoming scores strictly above
its original score. Multiply by the change if it updates and sum.

**Next test.** On new development photos, compare the recurring
criterion with one that requires the shape to recur on a different
row after masking surrounding parentheses. Include page 66 as a
known failure control. Have a separate reader answer from the ink
with permission to pass. Charge for every request and report harms
after looking back, grouped by the example that caused them.

Run in the [132 environment](../132-proof-bars/README.md#reproduce)
from this directory. The programs read original photos locally.
No image derivatives are needed in Git.

```sh
export OPENBLAS_NUM_THREADS=1
python -B score143.py
python -B stream143.py
python -B robust143.py
python -B test143.py
```
