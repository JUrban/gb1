# Study 147 · Does the reader need to prove a contradiction before asking?

**A repeated letter was enough to find the important question on
[page 49](../../../edition/pages/p049.md).** In [146](../146-stability/README.md),
the reader saw S twice at 49.13b. Given the complement marks, that
would say some S lies outside S. When I hid the marks, all three
detectors missed this contradiction. Asking about the first stable
repetition still found 49.13b. It elicited S and P, improving four
complete formulas on the other photograph.

This shortcut has a specific explanation. **All 57 binary reference
statements in these diagrams use two different letter names.** Even
a logically possible repetition such as `+SS` signals a reading error
in this sample. That empirical regularity does not make repetitions
invalid elsewhere.

[Initial plan](plan.md) · [Follow-up after the first detector missed the marks](transfer.md)
· Worker through [H113](../../../notes/NOTEBOOK.md) at
[f99f1a49](https://github.com/JUrban/gb1/commit/f99f1a49).

## A replay with the same three starting answers

Keep the M, S, A examples from 146, including their marked horizontal
positions. Let the reader request one more **pair** on one photograph.
It receives the two names and their positions. Score on the other
photograph, excluding the initial request rows and the earlier sites
excluded by 146. A formula is correct only if both names and both bar
decisions agree with [132](../132-proof-bars/centres.txt). Operators
and approximate positions are supplied. The starting answers and
the additional names here come from the reference.

| Choose the extra pair by | Ask on 49 | Correct on 50–51 /25 | Ask on 50–51 | Correct on 49 /23 |
|---|---|---:|---|---:|
| No request | — | 5 | — | 4 |
| Detected contradiction | 49.30 | 8 | — | 4 |
| First repeated name | 49.13b | **9** | 50.14 | **11** |
| Least familiar pair | 49.30 | 8 | 50.05b | 4 |
| Contradiction with reference bars for choosing only | 49.13b | 9 | — | 4 |

This table uses the detector calibrated on 47. The first repetition in
each direction was also the first repeated name in an inhabited
intersection (`+`). No whole formulas were spoiled in these fixed trials.
Both [archived readers](../139-one-example/README.md) supplied the
names at 49.13b and 49.30. Only C supplied 50.14. Neither supplied
50.05b by the unique row/operator lookup. Their replies did not
include clicks. The original M still requires simulation.

For the original **letter** comparison across both pictures and the
lists, supplying the reference bars for selection reproduced 79 → 98
on 145 positions, 19 fixes and zero harms. Choosing 49.30 gave 79 → 88,
ten fixes and one harm. This is a different denominator and outcome
from complete formulas on another photograph.

## What the ink says about the bars

| Detector | True bars /29 | False bars /85 plain sites | Both signs correct /57 |
|---|---:|---:|---:|
| Published strong stroke threshold, 0.5 | 5 | 0 | 35 |
| Same stroke, cutoff learned on page 47 | 29 | 9 | **48** |
| Logistic reader with [141](../141-junctions/README.md) positive updates learned on 47 | 26 | 34 | 29 |

The first detector looks for a short stroke in five directions at five
ink thresholds. It uses the published strong-candidate criterion as
a standalone test. Study 141's trained reader used additional features
and labeled proof examples. Here we supplied **no training bars from
49–51**. The follow-ups trained on 31 visible sites with 11 bars in
the lists on [47](../134-cases/README.md). We excluded 48, which
shares a photograph with 49. The [calibration](transfer147.py)
maximized balanced accuracy there and gave a cutoff of 0.06223.

At 49.13b, the stroke scores were 0.104 and 0.319. The strong cutoff
called neither barred. Calibration called both barred. At 49.30 the
scores were 0 and 0.383, so calibration detected the contrast. A
better tally of individual marks can still hide the crucial difference.

## How often did a question help?

Use all 122,264 ways of taking one starting example from each of the
three photographs, with equal weight. A site is stable if all ±2
horizontal shifts of the three examples in each of the wide and narrow
views yield the same name. Both sites must be stable and unasked.
Use five-position averaging as in 146. The least familiar pair minimizes
the sum of the two best similarities. Other rules take the first match
in manuscript order. A contradiction requires a repeated name in a
`+` pair with opposite detected bar states.

Keep every trial, including those with no request. For each of the 57 binary
statements, exclude it from scoring if it shares a row with an initial
request or is on the photograph where we ask. Mean eligible counts were 27.17
on 50–51 and 26.35 on 49. Starting scores averaged 3.14 and 4.28
respectively with the calibrated detector. Each cell below gives
**mean additional exact formulas per trial** after subtracting harms.
For each direction we use either simulated names or one of the two
archives for the additional pair. Archive entries show C / F.
No answer means no change, with no second request.

| Rule | 49 → 50–51 simulated | C / F | 50–51 → 49 simulated | C / F |
|---|---:|---:|---:|---:|
| Detected contradiction | 1.73 | 1.35 / 1.35 | 2.89 | 2.89 / 2.81 |
| Repeated name in `+` | 2.82 | 2.65 / 2.65 | 4.68 | 4.25 / 2.74 |
| Repeated name, any operator | 4.25 | 3.72 / 3.67 | **5.41** | 2.31 / 1.80 |
| Least familiar | **5.24** | 3.40 / 3.08 | 4.51 | 2.46 / 2.05 |
| Reference bars for choosing a contradiction | 2.66 | 2.58 / 2.58 | 2.80 | 2.80 / 2.80 |

* **Coverage.** On 49 a contradiction triggered in 40.8% of trials,
  repetition in 73.7% and unfamiliarity in 97.0%. In reverse the rates
  were 43.9%, 83.6% and 98.9%. Among issued contradiction requests,
  93.2% and 96.8% introduced a new name. Repetition gave 93.6% and
  94.3%. The predicted advantage in new names was inconsistent.
* **Same opportunities.** On the 49,867 trials with a flag on 49,
  flagging fixed 4.80 and spoiled 0.56 formulas on average, net 4.24.
  Repetition netted 5.19 and unfamiliarity 6.10. On the 53,663
  reverse trials with a flag, flagging fixed 6.90 and spoiled 0.31,
  net 6.59. Repetition netted 7.04 and unfamiliarity 4.94.
* **Three different initial names.** On 57,618 such trials, net
  gains from contradiction, repetition and unfamiliarity were
  0.99, 3.32 and 4.26 on 50–51 and 1.83, 4.25 and 3.32 on 49.
* **Other detectors.** With the original strong cutoff the contradiction
  rule netted 0.39 and 0.00. The transferred logistic reader gave
  0.66 and 0.59. Each uses its own bar decisions in scoring.
* **After scoring**, I gave contradictions priority and used the first
  repetition when none was found. This asks as often as plain repetition.
  With calibration the simulated gains were 3.86 and 5.21. With archive
  C in reverse the gain rose from 2.31 to 3.85 because the requested
  addresses were more often answerable.

## Next test for Alice

Test repeated names at **new** addresses, including genuine repetitions.
Before asking, check whether another reader can locate the pair. Compare
first repetition against the least familiar pair that has an unambiguous
address. Count unavailable answers and score whole formulas elsewhere.
Keep a contradiction as an extra reason to inspect a pair. The reader
must be able to leave it unchanged if Bernays meant to discuss an
impossibility.

These are familiar development pages. The trials reuse the same ink.
Initial examples include one from the target photograph, so this
measures the extra value of a question elsewhere. No new blind reader,
edition change or benchmark result.

## Reproduce

Use [132's environment](../132-proof-bars/README.md#reproduce), from
this directory. [Ink](ink147.py) · [Question selection](ask147.py) ·
[Cross-photo scoring](score147.py) · [Independent checks](test147.py).
The scoring command prints the full tables and archive availability.

```sh
export OPENBLAS_NUM_THREADS=1
python -B ink147.py
python -B score147.py
python -B test147.py
```
