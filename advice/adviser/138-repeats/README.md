# Study 138 · What to borrow from a parallel proof

**Borrow examples of how Bernays writes each letter. Check the
resulting statement against the rest of its own proof.** With locations
and operators supplied, copying a whole example gave 14/57 exact
readings. Recombining familiar letters and reading the negation bars
from the new photograph gave 29. Checking how the terms recur in the
proof raised that to 35, and checking the inference gave **37/57**.

This includes **12 of 24** occurrences for which there was no exact
example to copy. It also includes a failure worth showing the scholar
at [49.29](../../../photos/PB-Lect29-30/P3060490.JPG).

## Two adjacent formulas that should stay different

At the right end of row 29, Bernays has two premises, `+MP` and `+Mp`.
In this notation the first means *some M is P*, the second *some M
is outside P*. A lowercase letter is a capital under a short bar in
the photograph. In each column the next premise is `M>S`, *all M are S*.

The reader got **both** initial premises right from parts. It missed
the bar on the second conclusion at 49.32. The validity check could
restore that bar or erase the one on the premise. It chose to erase
the bar, leaving two identical valid arguments. This is the one newly
spoiled formula. A scholar should ask to inspect **both ends** of this
inference before accepting a repeated argument.

The same rule worked on [50.05a–06b](../../../photos/PB-Lect29-30/P3060491.JPG).
The first premise `p>m` says everything outside P is outside M. Reading
the next premise as `m>s` continues the chain to *outside S*. By
contraposition this gives `S>P`. Joint checking fixed both `M>s` and
`S>p`. These two improvements come from a single proof.

## Planned comparison

[Plan](plan.md) · [Reader](read138.py) · [Scorer](score138.py)

These are familiar development pages. The key is the study 132
[manual reading](../132-proof-bars/centres.txt). Train on page 49
and read 50 and 51 together, then reverse. They are **two photographs**.
Each of the 57 two-term statements is a target once. Give all methods
the centre of each formula, number of terms and operator. Hide all
target letters and their bars together. Treat the two terms as ordered,
even when swapping them preserves the meaning. The columns for zero,
one and many count occurrences of the exact signed target in the
**other photograph's marked examples**.

| Method | Page 49 /28 | 50–51 /29 | Zero /24 | One /14 | Many /19 | Exact /57 |
|---|---:|---:|---:|---:|---:|---:|
| Use each source occurrence at most once | 5 | 5 | 0 | 3 | 7 | 10 |
| Allow reuse | 7 | 7 | 0 | 6 | 8 | 14 |
| Read letters and bars separately | 17 | 12 | 11 | 5 | 13 | 29 |
| Also require three interlocking pairs | 20 | 15 | 13 | 8 | 14 | 35 |
| Also check validity when possible | 19 | 18 | 12 | 10 | 15 | 37 |

* Copy from a statement with the same operator, maximizing summed
  left and right ink similarity. For the one-use rule assign as many
  as possible first. The [Hertz](../137-hertz/README.md) example was
  exceptional. Here reuse fixes eight and spoils four. **Disagreement
  wastes review effort** on this sample. One-use was wrong on 19/23
  disagreements and 28/34 agreements, both about 83%.
* For parts, match either letter to either side of any example. Use
  the [133 detector](../133-joint/reader133.py) for short bars. A
  follow-up giving the same detector to the reusable copy method brings
  it from 14 to **25**. Thus much of the initial gain comes from looking
  again at the bars. Independent letter selection adds four over this
  stronger comparison.
* The [132 long-stroke detector](../132-proof-bars/ink132.py) locates
  16 disjoint steps with two binary premises and a binary conclusion.
  In each, choose the best six letters such that each pair shares one
  term with each other pair and there are three distinct terms in all.
  No supplied figure, term names or hand links. This fixes six and
  spoils none. Nine other formulas retain their independent readings.
* On those same triples, keep the chosen letters. Score all 64 bar
  patterns by summed log odds and require consistent premises entailing
  the conclusion. Keep the visual bars when impossible. For instance
  50.24 needs an extra existence premise that we do not supply. This
  step fixes three and spoils one. **10/16 complete triples** agree
  with the key, with 36/48 individual formulas right inside them.
* In 200 shuffles of the letter scores within photograph, operator
  and side, keeping bar evidence and geometry, the final reader got
  5.65 formulas on average, maximum 13. The scores carry information
  about location. The two folds share material, and a single step
  can change multiple decisions. No manuscript-wide rate follows.

## Would a reader find the right parallel?

For this task alone, a proposed formula missing from the catalogue
counts as a refusal. An incorrect transcription can earn a correct
refusal. Among 33 targets with a parallel, distinguish copying the
wrong one from missing a match. Among 24 without one, count invented
matches. Absence elsewhere on the page is outside this test.

| Method | Found /33 | Wrong one | Miss | Invented /24 | Correct refusals | Right answer /57 |
|---|---:|---:|---:|---:|---:|---:|
| One use | 10 | 20 | 3 | 18 | 6 | 16 |
| Reuse | 14 | 19 | 0 | 19 | 5 | 19 |
| Parts | 18 | 4 | 11 | 4 | 20 | 38 |
| Three pairs | 22 | 5 | 6 | 4 | 20 | 42 |
| Proof | 25 | 3 | 5 | 4 | 20 | 45 |

## Follow-up after seeing the errors

Can we learn the notation of a particular passage? [Leave out one
triple](shared138.py) and score candidate three-letter alphabets by
summing the best fits to all other triples in that photograph. Then
restrict the omitted triple to the winner. Also try requiring the same
ordered pair of terms in every conclusion. Bars may vary.

All 16 choices recover M, P, S and the ordered conclusion S, P. On
50–51 there was only one possible alphabet. The alphabet alone and
the conclusion rule both score **38/57**, one gain at 49.29a and no
further whole proof recovered. Assuming the same ordered **first
premise** instead drops the score to 33. Generalize the notation
cautiously when Bernays changes figures.

**Next question for Alice.** Eight of the 20 planned reader errors
use A and B, neither available from page 49. Can one request for a
new letter example unlock several of them? Rank formulas by how poorly
both letters match any exemplar. Ask for one reading per photograph,
add its two letter crops and score only the other formulas. Compare
against every possible single request and count any damage to M, P, S.
Keep the two columns at 49.29 as a check on false agreement.

## Reproduce

Use the [132 environment](../132-proof-bars/README.md#reproduce).
From this directory, run the following with one BLAS thread for speed.

```sh
export OPENBLAS_NUM_THREADS=1
python -B score138.py
python -B shared138.py
python -B test138.py
```

The scripts print the individual comparisons, controls and changes.
No images, edition edits or benchmark updates are included.
