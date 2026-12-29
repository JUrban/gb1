# Study 140 · Where does Bernays's short bar end?

**The best use of a detached stroke was to choose between two
plausible proofs.** In the right column on
[page 51](../../../photos/PB-Lect29-30/P3060491.JPG), the old reader
put a bar over the P in the conclusion. The photograph shows a separate
short bar above the P in the premise. Putting it there instead fixes
both signs and makes the argument agree with the parallel proof on
the left. The two fixes represent **one decision**.

Checking for a detached bar also helped on the lists on 47–48.
There the combination of ink and the supplied list rules got all 44
signs right at the marked centres. The result fell to 41.18 on
average when the centres moved. On the proof pages the new visual
feature by itself was unreliable, especially where the bar touched
a letter.

## What happened at the difficult places?

A sign is the presence or absence of a short negation bar over a
single letter. Here are three points I marked on real bars after
scoring. The [pixel check](contact140.py) finds the whole connected
patch of ink containing each point, in full-resolution page pixels.

| P position | Patch in standard mask | Height across five masks | What is connected? |
|---|---:|---:|---|
| 51.02b | 64 × 12 | 9–13 | A detached stroke |
| 49.29d | 58 × 63 | 44–63 | The short bar and the P |
| 49.32 | 251 × 54 | 41–81 | Even the long line joins the patch at lower thresholds |

At **51.02b**, having no M outside P is equivalent to all M being P.
Given some S in M, it follows that some S is in P at **51.04b**.
Moving the bar to the conclusion also produces a valid argument, with
the opposite conclusion. Here the full-page component scores were
0.487 on the premise and 0.048 on the conclusion. This agrees with
[133's independent comparison of the two columns](../133-joint/README.md#page-51--is-the-right-column-a-translation-of-the-left).

At **[49.29d and 49.32](../../../photos/PB-Lect29-30/P3060490.JPG)**
the bar detector gives zero at both real bars. The long line above
the conclusion makes this particularly difficult. The new method
leaves [138's false duplicate](../138-repeats/README.md) in place.
A zero component score is weak evidence against a bar.

At **51.12a** both component scores are zero, just as at **51.08b**,
and the barred B at **51.11b** scores 0.878. The new measurement separates
these three cases by the presence of a detached bar. The combined model still puts both
bars on 51.12a before reasoning. Given the unary premise that A is
empty, checking the proof rules out a bar on A. It leaves the B
unresolved and the model chooses the wrong sign. At **50.06b** the
visual reader still adds a P bar, which proof checking removes.

## Planned test

[Plan](plan.md) · [Image measurements](ends140.py) · [Scoring](score140.py)

Add one feature to the [133 visual reader](../133-joint/reader133.py).
Find short, broad components above each predicted term centre on the
original warped page. Average the best match in each of five masks
using different ink thresholds. The cut control first clips the page
to 73 columns around the term. That can give a long line two artificial
ends. No ink is erased in the full version. All four models fit the
same regularized logistic regression on the other photograph.

### Proofs on 49 and 50–51

As in 133, supply formula centres, operators, letter names, four
unary statements and two existence assumptions. Hide all 114 binary
term signs. The reader detects the inference lines. The reference
is the [132 reading](../132-proof-bars/centres.txt). These familiar
pages share two photographs.

| Reader | Signs /114 | Both signs /57 | Whole proofs /21 | Real bars found /29 | False bars | Signs fixed / spoiled |
|---|---:|---:|---:|---:|---:|---:|
| Original visual | 100 | 45 | 12 | 23 | 8 | — |
| Add full feature | 95 | 40 | 9 | 17 | 7 | 2 / 7 |
| Add cut feature | 94 | 39 | 10 | 16 | 7 | 2 / 8 |
| Side and full feature alone | 97 | 40 | 11 | 13 | 1 | 8 / 11 |
| Original with logic | 107 | 50 | 17 | 24 | 2 | — |
| Add full feature, with logic | **109** | **52** | **18** | 25 | 1 | 2 / 0 |
| Add cut feature, with logic | 109 | 52 | 18 | 25 | 1 | 2 / 0 |
| Side and full feature, with logic | 105 | 48 | 17 | 22 | 2 | 3 / 5 |

I expected at least 102 independent signs. The full feature instead
dropped agreement on 49 from 51 to 45 of 56 and gained one on 50–51,
49 to 50 of 58. **Every one of the original eight false bars lay
among the 40 terms of the 20 binary conclusions.** On those 40, adding
the full feature lost three real bars and removed one false bar.
Elsewhere it lost three more real bars. Seeing the full stroke helped on just one more
independent sign than the cut control. Both fixed the same proof, so this proof alone
cannot establish the benefit of seeing the stroke ends.

### Transfer to lists on 47–48

Train only on the 58 sites on 50–51. Page 49 shares a photograph
with 48 and stays out of training. Keep the [134 local rules](../134-cases/README.md),
given letter identities, layouts and list membership. One clipped M
gets zero evidence. Compare with the project gap readings. The last
column shows groups with every term correct after applying the rules.

| Reader | Independent signs /44 | With rules /44 | Signs fixed / spoiled vs original with rules | Complete groups /7 |
|---|---:|---:|---:|---:|
| Original | 32 | 40 | — | 5 |
| Add full feature | 35 | **44** | 4 / 0 | 7 |
| Add cut feature | 32 | 40 | 2 / 2 | 5 |
| Side and full feature alone | 34 | 44 | 4 / 0 | 7 |

The full feature recovered the M decisions at 47.11a/c and the first
vertical pair on 48. It found only six of 15 real bars independently.
The rules supply substantial information. For example, when exactly
one of two M positions must have a bar, a weak preference can settle
both signs even if neither score reaches the independent threshold.

## Checks after scoring

[Follow-up plan](checks.md) · [Replay](check140.py)

**Order and placement.** At the original centres the combined reader
has a unique optimum. Side and component alone has 32 tied best
readings, the worst scoring 34/44. With zero ink scores, taking the
first legal reading under the local rules scores 38/44. This uses the
local rules only, unlike the stronger ordering control in study 134.

Move each target formula by up to five half-scale pixels per axis,
using the same displacement for both letters. Repeat 100 times on the
same pages. Count the first maximizing assignment and also the worst
of all maximizers under the reference.

| List reader | Mean first /44 | Mean worst /44 | Perfect draws | Uniquely perfect |
|---|---:|---:|---:|---:|
| Original | 37.96 | 37.96 | 1 | 1 |
| Add full feature | 41.18 | 41.18 | 17 | 17 |
| Side and full alone | 43.86 | 32.56 | 93 | 0 |

The combined score improved in 85 paired draws and tied in 15. The
apparent 93 perfect draws for the last method depend on tie order.
These shifts test sensitivity on the same ink.

**Hidden letters.** Repeat the [139 Recurring questions](../139-one-example/README.md)
at 49.31a and 51.11b. Only the responses supply target letter names.
Hold all other letter evidence fixed. This solver checks only steps
with three binary statements. Exclude both questions from both counts.

| Bar scores | Before replies /55 | After /55 | Fixed / spoiled after vs original |
|---|---:|---:|---:|
| Original | 36 | 38 | — |
| Add full feature | 36 | 38 | 2 / 2 |
| Add cut feature | 36 | 38 | 2 / 2 |
| Side and full feature alone | 35 | 38 | 4 / 4 |
| Follow-up, raise scores only with component evidence | 38 | **40** | 2 / 0 |
| Follow-up, always take larger score | 38 | **40** | 2 / 0 |

The planned full model fixes the P pair on 51 and spoils 49.11a and
49.12a. Side and component alone does solve 51.12a after the reply,
but breaks four other formulas. For the follow-up, allow the combined
model to increase the old log odds when the component measurement
is positive. This preserves the gains on 51 without those losses on
49. Taking the larger log odds everywhere ties it. Both also score
101/114 independent signs and 109/114 with the supplied-letter proof
solver. Neither solves 51.12a. Treat this as one promising decision
to verify on new material.

**For Alice.** At 49.29d and 49.32, trace a horizontal path through
a junction with the P and measure how far it continues on either side.
A bar can have two free ends even when it touches the letter in the
middle. Compare against the adjacent plain P on 49.29c and the long
line at 51.12a. Freeze a larger set of connected strokes before using
this to suggest any change to the edition.

## Reproduce

Use the [132 environment](../132-proof-bars/README.md#reproduce).
From this directory run

```sh
export OPENBLAS_NUM_THREADS=1
python -B score140.py
python -B check140.py
python -B contact140.py
python -B test140.py
```

The scripts print comparisons and measurements. No photographs, new
edition readings or benchmark changes are included.
