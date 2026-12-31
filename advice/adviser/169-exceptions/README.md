# Study 169 · Can the reader spot an exception to the return pattern?

**Use the return pattern to suggest a reading and check departures
against the ink.** Enforcing it gave all 22 agreed fractions in
1,788 of 1,800 settings on [page 40](../../../edition/pages/p040.md).
But the proof also works with the premises reversed on line 06.
Requiring agreement between two views of the handwriting recovered
that reversal exactly in only **602/1,800** settings. It raised
**416 false alarms** on the unchanged photograph.

These are simulations on one familiar table. No exception was
discovered in the manuscript. Keep both disputed denominators open
and the doubt marks as in [H113](../../../notes/NOTEBOOK.md#L22601).

## Why a correct argument can still defeat the reader

On 40.06 Bernays goes from **(¼, ½) to ⅜**, then from **⅜ back to ½**.
[Study 168](../168-clean/README.md) required such a return to the
second premise, allowing returns to appear in different places.
Writing **(½, ¼)** instead leaves the consequences unchanged. Now the
return goes to the first premise. The original search cannot give
this exact reading, even with perfectly legible digits.

I checked all 199 exchanges of unequal fractions among the 22 agreed
positions. Only three preserve the required consequences and keep
every rule indispensable. Two exchanges (3 with 15, 7 with 24) still
permit a full set of returns. They serve as controls. The third is
the premise reversal at 12 and 13.

I also checked all 132 single replacements. Seven work. In eighths,
positions 1 and 13 can change from 4 to 5, 6 or 7. Position 8 can
change from 2 to 3. None still fits the pattern. I moved the scores
for whole photographed fractions and used every eligible occurrence
as a replacement, leaving its source in place. Average over donors
within each change, then weight all seven changes equally. Positions
18 and 21 stay fixed at their reconstructed values for generating
these trials. Neither supplies a donor, destination or scored label.

## Detection and reading are different outcomes

“Flag” means a unique winner outside the 1,536 paired tables.
“Exact” requires all 22 agreed positions to match the simulated
reading. Each resizing uses [167's Small crops](../167-strokes/README.md),
25 placements and 72 choices of examples from page 39. All 24
photographed positions provide evidence. These are repeated settings.

| Search | Resizing | Unchanged flag | Unchanged exact | Reversal flag | Reversal exact | Replacements flag | Replacements exact |
|---|---|---:|---:|---:|---:|---:|---:|
| Strict pairing | Square | 0% | 99.3% | 0% | 0% | 0% | 0% |
| One exception | Square | 51.0% | 48.8% | 100% | 69.2% | 96.1% | 89.9% |
| Require agreement | Square | 23.1% | 76.6% | 50.1% | 33.4% | 88.8% | 87.9% |
| Proof only | Square | 51.3% | 48.4% | 100% | 48.4% | 96.1% | 54.6% |
| Strict pairing | Keep aspect | 0% | 99.3% | 0% | 0% | 0% | 0% |
| One exception | Keep aspect | 93.6% | 6.4% | 88.8% | 33.4% | 99.9% | 95.6% |
| Require agreement | Keep aspect | 23.1% | 76.6% | 50.1% | 33.4% | 88.8% | 87.9% |
| Proof only | Keep aspect | 95.1% | 4.9% | 96.4% | 4.9% | 99.9% | 19.3% |

One exception adds 12,288 proof-valid single changes and 3,072
premise reversals to the strict search. Both resizings must choose
the same exceptional table across all 24 positions for agreement.
Otherwise keep that resizing's strict winner. Proof alone considers
44,513,280 tables. No first-place ties occurred.

With square crops, forcing the strict reading instead of allowing
one exception increased mean errors from 0.63 to 2.02 on the reversal
and from 0.15 to 1.07 on the replacements. On unchanged ink it cut
errors from 0.53 to 0.02. Agreement still spoiled 410 previously
exact readings there and flagged 22.4% and 23.1% on the two control
exchanges. **No planned detector met the 5% false alarm limit and
50% detection requirement.** My expectation that the reversal would
be easier to recover than the replacements was wrong.

## Follow-up · One handwritten half

In 380 of 416 false alarms under agreement, the only error among the
22 positions was the ½ at position 13. I then [set a cutoff](margin.md)
on the score advantage over strict pairing using the unchanged page.
With square crops the cutoff was 0.11394. It flagged 5% on each control,
58.9% on the reversal and 76.5% on the replacements. Exact restoration
on the last two was 44.1% and 74.2%. This clears the numerical targets
in a follow-up calibrated on the very same ink. Neither control
exchange touches position 13.

I swapped the ½ at 13 with each of the other five agreed halves,
then tried the same reversal with the cutoff fixed. Detection rose
to 97.2–100% and exact restoration to 89.9–99.3%. On the corresponding
intact tables the alarm rate was 0–5%. The crops moved in pairs, so
the result concerns the placement of these two examples together.

**For Alice.** Try withholding an entire photographed fraction when
setting the cutoff. In particular, can the reader distinguish a
legitimate unusual ½ from a premise change when it has never seen
that hand sample in calibration? Keep a pass option and count
intact readings spoiled alongside corrections.

## Reproduce

Based on `2e9e8fa5`, worker through `f99f1a49`. [Plan](plan.md) at
`138452fa`, [candidate sets](tables169.py) and [main trial](trial169.py)
at `08dd3e18`. The cutoff plan at `b854ecbb` followed the primary
scores. The equal-value swaps are exploratory. Use
[168's environment](../168-clean/README.md#reproduce) and development
photographs. From this directory run

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B tables169.py
python -B trial169.py
python -B margin169.py
python -B hand169.py
python -B test169.py -v
```

The first two fields of the trial output give resizing (0 square,
1 keep aspect) and method. Tests independently check all 16,896
extended candidates by forward chaining, compare score updates with
direct sums, verify donor weights, exclusions and ties, and replay
the full grid. Only scripts and aggregate findings are included.
