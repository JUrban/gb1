# The two shapes of lowercase *a* in the 1927 formulas

**For Alice and the local adviser.** In three recursion formulas I see
an angular sign for the initial value just after the equals sign.
A few strokes later the variable inside parentheses looks round. Both
readers distinguish the alphabets in all three places. This gives us a
way to teach the contrast **within the same line**. It also creates a trap.
In our original eight examples the preceding equals sign predicted the
alphabet perfectly. It failed on **every** other eligible example after
equals.

## What survived a change of formula?

I marked the centres on the original 1927 photographs and compared with the two archived readers where
they agreed. Each entry is the number matching that agreement.
These are separate tests of the same letters.

| Method | Eight examples, four of each style | Seven more after equals, all labelled Latin | Of those, five on entirely different photos |
|---|---:|---:|---:|
| Similarity at the letter centre | 6/8 | 3/7 | 3/5 |
| Similarity on the two sides | 4/8 | 0/7 | 0/5 |
| Enclosed space suggests Latin | 8/8 | 5/7 | 3/5 |
| Fraktur immediately after equals, Latin elsewhere | 8/8 | 0/7 | 0/5 |
| Always Latin | 4/8 | 7/7 | 5/5 |

The first two rows on the original eight were [planned](plan.md) before
viewing the strips. Both met the prediction. The eight examples come from
just **three photographs**. Reversing the labels within each of the four
pairs gives 16 assignments including the original. Two lose a comparison
class on at least one photograph. **Four of the remaining 14** score 6/8
at the centre. There were no ties. This small sample provides weak
evidence for generalization.

The last tests are exploratory. I [wrote down](positions.md) the loop
and equals rules after seeing the letters and before comparing to the
labels. The loop test calls a sign Latin if a thresholded patch has a
region of light paper enclosed by ink near the centre. It distinguishes
both signs in two of the three recursion formulas. All three formulas
fit the pattern `= a & ( a )` after stripping style, across two photographs.
The parenthesized examples were never used as donors.

After the first results I [added](checks.md) **all seven** after-equals
examples from the remaining rows, knowing the readers' labels. They
include identities and distributive laws. The 382 remaining agreed a's
in the [113](../113-styles/) pool at certainty 60 are all Latin. We
lack an independent set of positive examples. Performance on the seven
controls measures false alarms only.

**Shifting the crop does not catch every mistake.** Four of the eight
original answers at the centre stayed correct at all nine offsets. So
did four of the eight loop answers. On the extra seven, the centre
changed its mind on all seven. Both the loop and side decisions stayed
fixed on all seven, including two and seven errors respectively.

## What to check in the disputes

* **Six a's, three rows, one photograph.** None immediately follows
  equals. All six look closer to the Fraktur examples by the central
  score, five at every shift. All six lack a detected loop at every
  shift. The sides also favour Fraktur in all six, which carries little
  weight given the controls above. Ask a second reader to compare the
  zigzag against an oval whose top stroke fades. This is a single
  cluster of candidates for review.
* **Six b's on two photographs.** The centres favour Latin four times
  and Fraktur twice. The sides favour Fraktur all six times. There is
  only one example of each kind. No useful calibration.
* **The three z's in H94's failed control.** Central scores favour
  Fraktur twice, both sensitive to location, and Latin once. The sides
  consistently favour Fraktur. One of the two exemplars is immediately
  above the fraction on the same photograph, with a similar opening.
  The first z is hard to isolate and the second touches the bar.
  Check the subscript against [113](../113-styles/)'s indexed examples
  before using this as a calibration item. The three repetitions cannot
  resolve the four related H94 disputes.

**Next trial.** Give a fresh reader the 24 a's in random order with
neighbouring signs hidden. Ask for a shape first (angular, oval, other
or unclear). Then show the full formula and separately ask which
occurrences play the same mathematical role, for example initial value
or bound variable. Record changes when context returns. Mix in the seven
negative controls. Check whether a faint stroke breaks the
loop in the two false alarms.
To locate these privately, call `sites114.sample()` for the main items,
then `measure114.extract(items + list(sites114.neighbors(items)) +
sites114.checks())`. The second return value is `areas`. Select checks
with `areas[t][measure114.MID] < 30`. A useful role model should
distinguish the initial value in a recursion from the right side of an
identity. Keep uncertain readings open.

## Reproduction

[Plan](plan.md) · [Selection](sites114.py) · [Points](points.txt) ·
[Measurement](measure114.py) · [Counts](counts.json) · [Tests](test114.py)

Start with [f785c3b6](https://github.com/JUrban/gb1/commit/f785c3b6) plus
this directory. Use the [project environment](../HANDOFF.md), here
with NetworkX 3.7, OpenCV 5.1.0 and NumPy 2.3.5. The selection uses
the paired edits and the H92 and H94 records. All 12 disputed occurrences
across ten eligible H92 questions matched unique original marks.
Both sides of reserved 1927 photographs are excluded. I hid the styles
on the initial displays and knew the previous study. Placement was
manual and the context was often distinctive. No independent key, new
transcription, benchmark score or edition change.

The [first 30 centres](https://github.com/JUrban/gb1/commit/af720770)
precede the initial scoring. The [last seven](https://github.com/JUrban/gb1/commit/7837f2d3)
precede the additional comparison. Coordinates refer to rectified
photographs from [106](../106-transfer/pool106.py). For each probe the
score compares mean cosine similarity with each style for the same
letter. Exclude the entire probe photograph for a and b. For z use
both examples. Each [104](../104-contrast/) gradient descriptor covers
the central 40 × 120 pixels or two flanking 60 × 120 regions. We average
over a three by three grid spaced 10 pixels apart and normalize. For
stability we shift the probe over the same grid, repeating the averaging
at each position. Centre and side windows overlap across shifts.

```bash
set -eo pipefail
python -B measure114.py | cmp - counts.json
python -B -m pytest -p no:cacheprovider -q --tb=short test114.py
```
