# Study 139 · Which single example should a reader supply?

**Ask for a shape that recurs where the reader is struggling.**
On [page 51](../../../photos/PB-Lect29-30/P3060491.JPG), both
selection rules asked for a formula containing A and B. Neither
letter was in the examples from page 49. The least familiar instance
helped with one letter elsewhere. The recurring instance helped with
ten letters, completing **two other formulas**. Both archived readers
gave the requested letter names. All gains came from this one passage.

## What the reader bought

The [138 proof reader](../138-repeats/README.md) got 37 of 57 binary
formulas right on the original photographs. It was given locations,
arities and operators. It saw all the examples from the other photograph,
with pages 50 and 51 kept together. Eight errors involved A and B.
For each photograph I asked for one ordered pair of letter names and
added the two crops to the gallery. The reader still had to decide
negation from each target's own ink and proof. I knew these development
pages and the key before the [plan](plan.md).

The most useful question was about **51.11b**, the second premise at
the far right. Bernays puts a short bar over the B. The gallery gets
the shapes labeled A and B. Copying the bar would spoil both gains.

| Other occurrence | Before | After | Manual reading |
|---|---|---|---|
| 50.20a | `M>M` | `M>B` | `A>B` |
| 50.20b | `+MP` | `+MB` | `+AB` |
| 51.08a | `-MS` | `-AS` | `-AB` |
| 51.08b | `-MM` | **`-AB`** | `-AB` |
| 51.11a | `+Mp` | `+Mb` | `+Ab` |
| 51.12a | `-mm` | `-ab` | `-AB` |
| 51.12b | `+MP` | **`+AB`** | `+AB` |

Lowercase denotes a capital with a negation bar. `>` denotes inclusion,
`+` a nonempty intersection and `-` an empty one. Ignoring bars only
for the letter count gives **10/14** identities, up from zero. At
51.12a both identities are now right and both bars are wrong.
On the photograph the long inference line runs into the tops of the
letters, a plausible cause. The Unfamiliar rule picked that very
example. It recovered just the B at 51.12b.

## Planned comparison

[Selection and transfer](example139.py) · [Scoring](score139.py)

Each policy spends two requests. Omit both requested places from
**both** scores for that policy. Different choices exclude different
items, so compare the change within each row. With the original centres
and correct answers there were no newly wrong formulas.

**One fix crossed into a different proof.** The reader groups only
steps with three binary formulas. I also scored distance with the
[full manual graph](../132-proof-bars/centres.txt), including one-term
statements, after selection. The fix at 51.08b shares a proof with
51.11b. Both lead to the one-term conclusion at 51.13. The other fix,
51.12b, belongs to the separate proof ending at 51.14. Neither fix
was a logical consequence imposed by the solver.

| Policy | Page 49 | Pages 50–51 | Exact before → after /55 | Net |
|---|---|---|---:|---:|
| Unfamiliar | 49.14b | 51.12a | 37 → 37 | 0 |
| Recurring | 49.31a | 51.11b | 36 → 38 | +2 |
| Outside | 49.10 | 51.11b | 36 → 38 | +2 |

* **Unfamiliar** takes the lowest sum of the two best cross-photograph
  letter matches. **Recurring** scores a potential example by how much
  either of its two crops could improve each other letter's best match.
  Sum positive improvements. Neither rule sees target letter names.
  **Outside** restricts Recurring to candidates and recipients outside
  detected three-line binary proofs. It was motivated by the known
  failures on A and B. On 49 only one candidate qualifies, with no
  recipients.
* Across **all 28** possible requests on page 49, none changed the
  exact score. On 50–51, 25 of 29 gave zero, three gave one fix and
  only 51.11b gave two. Asking uniformly on both photographs therefore
  yields 5/29 ≈ **0.17** additional formulas in total. Restricting
  to the eight Outside candidates on 50–51 raises the mean to 5/8.
  The prediction of at least two net gains for Recurring and an
  advantage over Unfamiliar held at the supplied centres.
* Correct answers left the false duplicate at 49.29c–d unchanged.
  **Order matters.** Reversing AB at 51.11b lost both gains. Reversing
  MS at 49.31a spoiled four other formulas, two outside that triple.
  One of them was the previously correct 49.29c.

### Can the archive answer without knowing the letters?

Match by page, row and operator using the [136 parser](../136-review/archive136.py).
Require one binary target of that operator on a gap row and one
parseable reply. Of 57 targets, 32 pass the address screen. C supplies
32 replies and F supplies 28. The two archives even list the formulas
within 51.11 in different orders. Both give AB for the minus expression
([C](../../../annotations/gaps2930/answers/wave1/c05/page051.edits.tsv#L12),
[F](../../../annotations/gaps2930/answers/wave1/f05/page051.edits.tsv#L13)).

Neither archive can uniquely locate 49.14b or 49.31a by this rule.
Charge for each unanswered request. The results in the table still
hold for either reader. Screening addresses **before** ranking moves
the page 49 requests to 49.32 and 49.28 respectively. Both readers
then answer both, with no gain on 49. On 50–51 neither question
changes. Recurring now goes 37 → 39 of 55. Its net gain stays two.
Archive agreement checks availability. The readings and manual key
share project history.

## Sensitivity to where the letters are cut out

[Follow-up plan](stress.md) · [Replay](stress139.py)

I shifted only the target letter windows by up to five half-scale
pixels per axis. For each of 100 draws, repeat selection and transfer
with correct replies, holding bar evidence and the proof graph fixed.
Counts are across repeated views of the same pages.

| Policy | 49 fixes / harms | 50–51 fixes / harms | Mean net per two requests |
|---|---:|---:|---:|
| Uniform, exact expectation | — | — | +0.14 |
| Unfamiliar | 6 / 3 | 2 / 6 | −0.01 |
| Recurring | 30 / 20 | 87 / 5 | +0.92 |
| Outside | 0 / 0 | 96 / 0 | +0.96 |

On 50–51, Recurring chose 51.11b in 54 draws and beat Unfamiliar
in 69, tying in 29. Asking at 51.11b regardless of the shift yielded
two fixes only 20 times, one 54 times and none 26 times. Outside has
an important built-in advantage here. All eight candidates in that
region start wrong because the training alphabet lacks A and B. On
49 it has nowhere to transfer. Its zero harms tell us little about
safety in mixed passages.

**For Alice.** Test a question that distinguishes a short bar from
a long rule. In the left proof at 51.10/12a, `-A` implies `-AB` and
also `-Ab`. Logic can reject the double-bar reading but leaves the B
open. Compare that B to 51.08b and the barred example at 51.11b.
Use the same procedure on real bars near inference rules, count any
erasures, and keep a separate score for familiar letters alongside
new ones. No edition or benchmark changes here.

## Reproduce

Use the [132 environment](../132-proof-bars/README.md#reproduce).
From this directory run

```sh
export OPENBLAS_NUM_THREADS=1
python -B score139.py
python -B stress139.py
python -B test139.py
```

The scripts print the single-request comparisons, archived responses,
changes and perturbation counts. No images are written.
