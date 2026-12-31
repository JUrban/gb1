# Study 173 · When to ask for another handwritten 2

**The preselected example failed.** On the six handwritten halves
from [172](../172-hidden/README.md), adding the 2 on
[30.01](../../../edition/pages/p030.md) recovered **0 of 30** misses.
Three examples from page 29 passed the same test, one of them
provisional. The only passing example to recover all 30 misses
also turned 60 correct readings of 8 into abstentions.

**Try the extra examples only when the reader abstains.** In an
exploratory check, requiring support from at least two of the five
twos on [29.20–21](../../../edition/pages/p029.md) recovered all
30 misses and introduced no false 2. All 30 are repeated views of
**two physical marks**. This rule needs a fresh test.

## Change one example at a time

The page 35 reader of 172 asks whether a denominator is 2.
With the other agreed fractions fixed on [page 40](../../../edition/pages/p040.md),
only one of eight possible premise pairs on line 6 starts that way.
The positives are six agreed halves in the table. Negatives are nine
4s and nine 8s, including the two denominators of [39.17](../../../edition/pages/p039.md)
and four additional 8s from the table. The index repeated as 39.18
counts once. Positions 18 and 21 remain out. The photos used for
examples and queries are disjoint in each trial.

Each mark gets 25 placements within two pixels of its box. Both
gradient comparisons must prefer the same digit. With page 35 alone,
120 of 150 half presentations gave 2. The other 30 were skipped.
Of 450 negatives, 415 were right, 25 were wrong and 10 were skipped.
None gave 2.

| Extra 2, left to right in row | Recovered /30 | False 2 /450 | Previously correct 4 or 8 lost /415 | Meets plan |
|---|---:|---:|---:|---|
| 30.01, primary | 0 | 0 | 15 | No |
| 29.20a | 30 | 0 | 60 | Yes |
| 29.20b | 30 | 15 | 30 | No |
| 29.20c | 25 | 0 | 20 | Yes |
| 29.21a | 5 | 0 | 30 | No |
| 29.21b | 0 | 0 | 20 | No |
| 29.19, provisional | 25 | 0 | 20 | Yes |

All retained the 120 hits. The [plan](plan.md) required at least
15 recoveries and zero false 2s. It allowed skips on negatives.
For 29.20a the 60 losses were at positions 15 and 24 and on 39.17.
For 29.20b the 15 false 2s all came from the 8 on 39.17. Without
that extra photograph this example would have passed. Only 29.20b
changed position 23, from a wrong 4 to a skip at every placement.

Replacing the original 2 gave identical answers on pages 39 and
40. Adding it kept both halves on 40.03 and every half on the
unused example page correct at all placements. Replacing it with
30.01 lost 15 of 25 on 29.20a to abstention. In particular, being
easy for the original reader to recognize did not predict which
example would help that reader.

## Follow-up for Alice

Keep every definite answer. On a skip, try each example from the
two-reader formula proposals on 29.20–21 separately alongside
page 35. Count how many distinct examples elicit a 2. Exclude the
provisional 29.19. Allow each example's box to move independently
by up to two pixels per axis, with page 35 fixed. For each query
the least possible support counts examples that vote 2 at **every**
placement. The most counts examples that do so at **any** placement.

| Originally skipped | Presentations | Support range /5 |
|---|---:|---:|
| 2 at position 5 | 5 | 3–4 |
| 2 at position 17 | 25 | 2–4 |
| 4 on 39.17 | 5 | 0–1 |
| 8 on 39.17 | 5 | 0–1 |

Thus two votes separate these four marks even as both source and
query boxes move. The five examples share a photograph and an
argument. We chose the rule after seeing the failures. The reader
still calls the 8 at position 23 a 4 every time. A confident
mistake never gets a retry.

**Next test.** Freeze the two-vote rule and ask about a different
group of denominators with 4s and 8s from another photograph.
Count confident errors separately from recoverable skips. In
particular, check whether the false calls on 39.17 return when
examples come from different passages. Keep the doubt marks and
benchmarks unchanged.

## Reproduce

Started at `7df2ac37`, worker through `f99f1a49`. Plan and
[boxes](examples.tsv) at `ab6ea6c7`, main comparison at `cb278403`.
Use [172's environment](../172-hidden/README.md#reproduce) and
the original development photographs for pages 29, 30, 35, 39
and 40. Run here with

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B study173.py
python -B retry173.py
python -B test173.py -v
```

The tests replay 172, compare centered decisions with direct
distances and the earlier replacement reader, and recompute
all 5,000 example votes on skipped crops by distance. No images
or prediction files are included.
