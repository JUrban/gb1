# Study 135 · Can the argument teach the reader to recognize a bar?

**Keep the trained reader.** On the lists in [study 134](../134-cases/README.md),
the stronger short horizontal stroke picked the right M in seven of seven
comparisons. In the proofs on 49–51, direct comparison got **11 of 17**
contrasts right. The trained reader with logic got **16 of 17**. Replacing
just its contrast decisions fixed zero signs and spoiled ten. Both readers
missed the same contrast on page 51.

There is a useful weaker result. Even with every binary term sign hidden,
the argument tells us **which places to compare**. The proof also supplies
examples for calibrating an unfamiliar photograph. The main gain was fewer
spurious bars compared with calibrating on repeated signs.

## Test fixed before scoring

[Plan](plan.md) · [Solver](contrast135.py) · [Replay](score135.py)

Use the [21 connected proofs](../133-joint/README.md) from two photographs.
The supplied information includes [expression centres](../132-proof-bars/centres.txt),
operators, letter identities, four unary statements and two existence
assumptions. The image supplies the inference lines. These are familiar
development pages. Each sign here is the presence or absence of a short
bar above a letter. Agreement is with the study 132 manual reading.

For each proof try every valid reading. If two positions always have the
same sign or always have opposite signs, group them. Separate any signs
that never change. On these pages every combination of free group choices
is legal. The program checks this before letting the groups decide separately.

| What the proof tells us | Groups | Signs | Direct method right | Trained method right |
|---|---:|---:|---:|---:|
| Two sides must have opposite signs | 17 | 36 | 24 | 34 |
| Repeated signs must agree | 33 | 66 | 58 | 62 |
| Signs already fixed | 6 | 10 | 10 | 10 |
| Free letter without a partner | 2 | 2 | 1 | 1 |

Take the maximum of the nine short-stroke measurements from study 133.
For each contrast, the side with the higher mean gets the bar. The
midpoint between the two means estimates a threshold, even without
knowing which side is correct. To read repeated signs and singletons in
a given proof, compare their mean with the median of these midpoints from
**other proofs on the same photograph**. No binary bar labels enter this
calculation. Reversing all 114 reference labels leaves its output unchanged.

| Method | Signs / 114 | Both signs / 57 | Whole proofs / 21 |
|---|---:|---:|---:|
| Threshold alone, separate decisions | 74 | 27 | 2 |
| Valid reading with fewest bars, no ink scores | 86 | 35 | 12 |
| Logic, threshold from repeated signs | 76 | 24 | 6 |
| Logic, threshold from contrasts on the other photo | 82 | 28 | 7 |
| **Logic, threshold from local contrasts** | **93** | **37** | **11** |
| Trained on the other photo, with logic | 107 | 50 | 17 |
| Trained, replace only contrasts with direct comparisons | 97 | 41 | 13 |

The local method corrected 25 independent decisions and broke six.
I predicted at least 100 signs and 14 contrasts. Both predictions failed.
For the 66 repeated signs it did beat the repeated-sign calibration,
58 versus 42. That control took the median of means from groups of
two or more agreeing positions. Many such letters are plain, so the
control sets a low threshold. Simply preferring fewer bars gets 56 of
these 66 and one more complete proof overall than the local method.

| Photograph | Local signs | Trained signs | Local contrasts | Trained contrasts |
|---|---:|---:|---:|---:|
| [49](../../../photos/PB-Lect29-30/P3060490.JPG) | 48/56 | 52/56 | 7/8 | 8/8 |
| [50 and 51](../../../photos/PB-Lect29-30/P3060491.JPG) | 45/58 | 55/58 | 4/9 | 8/9 |

Across 1,000 permutations of stroke peaks within photograph, operator
and side, recalibrating each time, the local method averaged 62.63
signs and 4.622 proofs. None reached 93 signs. Four reached 11 proofs.
This checks whether the scores belong to the right places. The two
photographs cannot establish transfer to another manuscript.

## Follow-up · What is the peak measuring?

[Diagnostic fixed after seeing the errors](followup.md) · [Replay](line135.py)

At **50.06b**, both letters of the conclusion are plain. Both score
higher than their barred rivals in the premises. The P scores 1.000
against 0.911 and the S scores 0.964 against 0.888. Suppress a five-pixel
strip around the inferred long rule in a copy of the binary ink mask.
The P drops to 0.865 and the S to 0.760. Both choices reverse correctly.
Shifting that strip up or down by eight pixels rescues neither.

Apply the same procedure at all 22 linked conclusions with the graph
held fixed. Recalculate both the peaks and the thresholds.

| Strip at half scale | Contrasts / 17 | Signs / 114 | Fixed / spoiled vs original | Whole proofs / 21 |
|---|---:|---:|---:|---:|
| None | 11 | 93 | — | 11 |
| On inferred line | 14 | 93 | 12 / 12 | 12 |
| Eight pixels above | 11 | 91 | 0 / 2 | 10 |
| Eight pixels below | 13 | 98 | 7 / 2 | 14 |

The line strip recovered five contrasts and lost two. In a preliminary
pass I applied it to all 24 line candidates including two without linked
premises. That gave 94 signs. The table uses only the planned conclusions.
A strip can erase parts of real letters, and deleting neighboring ink
can *increase* a short-stroke score. The lower control winning on signs
is a reason to resist generalizing from 50.06b.

**For Alice.** At 51.02b and 51.04b the trained and direct methods both put
the short P bar on the conclusion. The strip reverses the choice, matching
the [parallel derivation](../133-joint/README.md#page-51--is-the-right-column-a-translation-of-the-left).
Overriding the trained contrast choices with the strip readings would fix
two signs and spoil seven. For the next photograph, ask a reviewer to
trace the *ends* of the proposed short stroke in the original and show
its continuation across the whole formula. Include exactly repeated
signs as controls. Keep disagreements marked until checked.

## Reproduce

In the study 133 environment, from this directory run

```sh
python -B score135.py
python -B line135.py
python -B test135.py
```

The first replay prints every threshold, all contrast groups and all
local or trained errors. After each address and peak, three digits give
the reference, local and trained bar bits. The final address component
is 0 for the left term and 1 for the right. No edition or benchmark changes.
