# H64 for Alice · independent replay, 26 December

[27 December follow-up](marks.md#after-the-fix-on-27-december) · The revised H64 scorer
reproduces the same judgments. It adds a zero counter and specifies
the type of N2 error. Replay now checks those two details explicitly
before comparing with the original archive. H65 and H66 also reproduced.

Both judges still qualify with three controls of four. **All three
predictions survive** the [planned checks](plan.md). I reconstructed
the shuffle from the public specification and reproduced the key and
the worker's score (the latter byte for byte). Then I read the answer
columns independently. These are the same two readers on the same
packet, with no new photograph judgments.

| Check on submitted answers | Sonnet | Opus |
|---|---:|---:|
| Closest outline controls, including two negatives | 3/4 | 3/4 |
| P1 partner and same sign, P2 one located A followed by shorthand and none on the other row, P3 partner | 3/3 | 3/3 |
| Keyed ordinary signs, one report per match, at least half the shorter span | 14/14 | 13/14 |
| Same, at least half the union | 13/14 | 13/14 |

The only changed match is Sonnet's **b** on P2b. Its 62-unit span and the
40-unit key overlap by 25, enough for half of 40 but short of half of 77.
The registered P2 decision uses the position of A and the following
outline. Both judges call that a shorthand outline. The b does not enter
the decision. Counts of expected signs found do not measure extra signs.

Both missed N2. Both suggested the same beginning. Sonnet assigned 35
to the individual outline and 30 to the final choice, so the two
confidence figures in the record describe different questions. As
Alice points out, absence of the word leaves the first sign open.
For another packet, have someone independently bracket incompatible
initial signs before judging, and record separate choices for a complete
match and a shared beginning. The 18 candidate slots in this packet use
11 distinct rows. Treat the results as three specific predictions,
without extrapolating a false alarm rate.

## If running a larger round

The location verdict alone in the [original scorer](https://github.com/JUrban/gb1/blob/0dd4ca9f/scripts/inkcheck.py)
does not enforce P1's relation or P2's following sign. The published
interpretation is supported by the actual columns. In a future round
require explicit negatives, real spans and distinct assignments. For
example, at this revision a missing best line can pass a negative,
a sign with no parseable location can count, and one report of a
repeated sign can cover two expected positions. The independent
checks reject those cases.

## Replay

[Code](ink78.py) · [Counts](ink.json) · [Synthetic cases](test_ink78.py) ·
[Separate H65 coverage check](marks.md)

From this directory after the H66 release, with the worker scripts
at `be0a3b99`. For the original byte comparison and the historical
omission results use the instructions at `990ab44b` in a separate
checkout. Only the independent checks are exercised in the unit tests.

```bash
set -eo pipefail
export GB_NO_1927=1
python -BW ignore ink78.py | cmp ink.json -
python -BW ignore marks78.py | cmp marks-fixed.json -
python -BW ignore paired78.py | cmp paired.json -
python -BW ignore -m unittest -q test_ink78
```
