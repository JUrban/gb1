# Study 141 · When the negation bar touches the letter

**Follow the horizontal stroke through its intersection with the P.**
On [page 49](../../../photos/PB-Lect29-30/P3060490.JPG), the last
two columns of row 29 begin with propositions that say opposite
things. Some M is P on the left. Some M is **outside** P on the right.
Both columns continue with *all M are S*. The right conclusion thus
also needs a bar on P. An earlier reader produced two copies
of the same valid argument. The best follow-up here recovers the
difference in both the premise and the conclusion.

The first test failed. A 31-pixel straight segment also fits the top
of a plain P. On the same development pages a **45 × 3 pixel**
segment worked much better. I would compare this version to the old
reader on new pages before using it to suggest edits.

## How much did the reading improve?

These are separate comparisons. Each cell counts exact agreements.

| Task | Study 133 features | Study 140 positive update | New 45 × 3 feature |
|---|---:|---:|---:|
| Bars on 49–51, visual alone | 100/114 | 101/114 | 107/114 |
| Same bars, after proof checks | 107/114 | 109/114 | **113/114** |
| Both signs right in a formula, after proof checks | 50/57 | 52/57 | 56/57 |
| Every tested sign right in a proof | 17/21 | 18/21 | 20/21 |
| **Hide the letters too**, before example replies | 36/55 | 38/55 | 42/55 |
| Same hidden letters, after two replies | 38/55 | 40/55 | **44/55** |

The first four rows supply the letter names, formula centres, operators,
four unary statements and the two [133](../133-joint/README.md)
existence assumptions. All binary term polarities are hidden. The last
two rows give centres, arity and operators. The reader must also infer
which letters occur, with logical checks only on triples of binary
statements. [Study 139](../139-one-example/README.md) supplies one
ordered pair of letter names per photograph at 49.31a and 51.11b.
Both questions are excluded before and after. Train on 49 to read
50–51 and vice versa. These are two photographs and familiar manual
[reference readings](../132-proof-bars/centres.txt).

The last column uses the original features **plus one measurement**
of the horizontal stroke. It recovers four whole formulas missed by
the 140 positive update and loses none at the original centres. Those
four are two linked P pairs, **49.28/30** and **49.29d/32**. It retains
the correction on 51.02b/04b. The near-perfect 113 counts only the
bar decisions given the letter identities. Among the 11 remaining
whole-formula errors after replies, 51.12a has the right letters
and a spurious bar over B.

## Did the detector actually find the right mark?

[First plan](plan.md) · [Marked points](probes.txt) · [Image code](trace141.py)
· [Scoring](score141.py) · [Follow-up](checks.md)

I marked one point per usable reference bar before scoring. The
clipped M at 47.13d has no usable window. It retains zero evidence
when scoring the lists. For each of five ink masks, keep pixels that
belong to at least one straight segment in any of five directions
near horizontal. This operation, a morphological opening, can retain
a cross stroke while removing a stem. Score the resulting components
with the same geometry as [140](../140-endpoints/README.md).
A hit requires the winning component above the right letter to contain
the marked point in at least one mask. The detector never sees that
point. A tall patch is connected ink over 20 pixels high at the point
in the original hysteresis mask. Such mergers can include neighboring
marks as well as the letter itself.

| Ink retained | Tall patch hits /26 | Other hits /17 | Any candidate on plain letters /114 | Strong false candidates /114 |
|---|---:|---:|---:|---:|
| Original components | 6 | 16 | 6 | 0 |
| Straight 31 × 1 | 22 | 15 | 40 | 18 |
| Straight 45 × 1 | 22 | 16 | 17 | 2 |
| Straight 45 × 3 | 23 | 16 | 16 | 0 |

Strong means a five-mask average of at least 0.5. This measures the
candidate before classification. The three-pixel version located
all **29/29** proof bars and **10/14** usable list bars. A hit says
where the algorithm looked. It can still assign the wrong polarity.

All 18 strong false candidates in the first test were among the
32 plain Ps and Bs. At 50.12 and 50.14 the plain Ps scored 0.790
and 0.718. Lengthening alone reduced these to 0.529 and zero.
The thick segment gave zero at both, and also zero at the plain P
at 49.29c. It found the adjacent real bars at 49.29d in two masks
and 49.32 in three. Their mean scores, 0.251 and 0.419, were low.
A blanket cutoff of 0.5 would discard both.

## Which measurement to use

**The first prediction failed.** I expected ≥42/55 after the replies
when both detectors could raise the estimated odds of a bar. The short
segment gave **38**, spoiling 50.12 and 50.14. Lengthening to 45 × 1
recovered 49.29d and 49.32 but also spoiled 49.26, for 39. The
[follow-up](checks.md) tried thickness 3 on the same material. Its
best result came from allowing evidence to lower the odds too.

Each row starts with the 133 features. *Raw* adds the component
score on the original masks. *Stroke* adds the score on the opened
masks. *Both* fits both scores together in one logistic regression.
*Raise* starts from the baseline log odds and takes the maximum with
the raw model wherever the raw score is positive (study 140). The
variants with dimensions then also take the maximum with the stroke
model wherever the stroke score is positive. Only the first numeric
column omits reasoning. The last column requires both letters and
both signs right after the two example replies.

| Extra evidence | Visual /114 | With proof /114 | Formulas /57 | Proofs /21 | Lists /44 | Hidden /55 |
|---|---:|---:|---:|---:|---:|---:|
| None | 100 | 107 | 50 | 17 | 40 | 38 |
| Raw | 95 | 109 | 52 | 18 | 44 | 38 |
| Raise raw | 101 | 109 | 52 | 18 | 42 | 40 |
| Stroke 31 × 1 | 99 | 105 | 48 | 16 | 42 | 36 |
| Both 31 × 1 | 94 | 107 | 50 | 17 | 44 | 36 |
| Raise 31 × 1 | 101 | 107 | 50 | 17 | 42 | 38 |
| Stroke 45 × 1 | 104 | 109 | 52 | 18 | 43 | 40 |
| Both 45 × 1 | 105 | 109 | 52 | 18 | 44 | 40 |
| Raise 45 × 1 | 102 | 107 | 50 | 17 | 43 | 39 |
| **Stroke 45 × 3** | **107** | **113** | **56** | **20** | **44** | **44** |
| Both 45 × 3 | 107 | 111 | 54 | 19 | 44 | 42 |
| Raise 45 × 3 | 104 | 111 | 54 | 19 | 44 | 43 |

With 45 × 3 alone added, the visual reader found 26 real bars and
added four spurious ones, correcting eight decisions and spoiling one
relative to the visual baseline. With proof checks it found all 29
and added one, correcting six and spoiling none relative to the
baseline with those checks. That gives 56/56 decisions on 49 and
57/58 on 50–51.

For the separate list task on 47–48, train on the 58 sites on
50–51 only. Page 49 shares a photograph with 48. Supply letters,
operators and positions. Before the local list rules, the baseline
got 32/44, raw 35 and stroke 32, 35 and 37 in order of increasing
length then thickness. The list column above uses the rules. All
three groups had a unique best reading in each run. Raw already
reached 44/44, so the lists tell us little about the relative merits
of the two detectors after reasoning.

## How much depends on where we point?

[Placement plan](placement.md) · [Replay](shift141.py)

A separate feature extraction path with no probe inputs matched all
three original score vectors exactly at zero shift. In each of 100
paired trials, move the two letter positions of each expression
together by up to five half-scale pixels per axis. Keep training
positions, letter identities and proof links fixed. Here are the means.

| Reader | Visual /114 | With proof /114 | Formulas /57 | Proofs /21 |
|---|---:|---:|---:|---:|
| Baseline | 94.96 | 103.48 | 46.99 | 15.87 |
| Raise raw | 96.79 | 105.42 | 48.63 | 16.55 |
| Stroke 45 × 3 | 104.75 | 111.67 | 54.73 | 19.82 |

After reasoning, 45 × 3 beat raise raw 99 times and tied once on
each of the three counts. It beat the baseline in all 100. Its
bar count still ranged from 101 to 114 correct. This checks
placement on the same ink. The hidden-letter task was not shifted.
Choosing the detector after seeing results on these pages makes a
fresh comparison essential.

## Next question for Alice

At 51.12a both detectors report zero for B. The visual reader still
calls it barred. If A is empty, both `-AB` and `-Ab` follow, where
lowercase denotes a complement. Validity alone cannot decide. The
next column has `+AB` implying `+A` (51.12b to 51.14). Its contrapositive
would give exactly the missing choice. Does Bernays place such pairs
side by side consistently enough for this to work?

Try retrieving a neighboring inference with reversed premise and
conclusion roles and opposite assertion signs. Use it to request
a side-by-side ink check. Include 51.08b and 51.11b as a control
where similar formulas really **differ** on B. Count false matches
and ask a reader to point to the distinguishing stroke before
accepting a change. Leave the edition and doubt marks intact.

## Reproduce

From this directory in the [study 132 environment](../132-proof-bars/README.md#reproduce)
with the original photographs, run

```sh
export OPENBLAS_NUM_THREADS=1
python -B score141.py
python -B check141.py
python -B shift141.py
python -B test141.py
```
