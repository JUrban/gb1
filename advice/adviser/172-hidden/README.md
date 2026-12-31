# Study 172 · Which digit settles a proposed swap on 40.06?

**Ask whether the first denominator is 2.** Even given all 20
other agreed fractions, the proof permits **eight** readings of
the two premises on [40.06](../../../edition/pages/p040.md).
One premise is ¼, the other can be ½, ⅝, ¾ or ⅞, in either order.
Only **(½, ¼)** has a 2 below the first bar. Each other single
digit of that proposed reading is shared by four rivals.

This matters for [171](../171-numerators/README.md). Its check
against 1 and 3 accepted (⅝, ¼) as (½, ¼) in **15,900 of 18,000**
simulated settings here. The argument does not exclude that 5.
These trials reuse known marks on one table. The recorded reading
is (¼, ½). Nothing here warrants changing it.

## Hide both premise images

Leave positions 12, 13 and the disputed 18 and 21 free. Fix the
layout and integer indices as in [158](../158-index/README.md).
Require exactly the increasing implications on the eighths grid
and require every rule to be indispensable. Enumerate all 2,401
completions of the four unknowns given the other 20 readings.
The first three rows impose additional assumptions about returns.

| Allowed departures from pairing | Complete tables | Possible ordered pairs | Reduced numerator pairs |
|---|---:|---:|---|
| None | 1 | 1 | (1,1) |
| One reversal | 2 | 2 | (1,1) |
| One reversal or one changed fraction | 6 | 5 | (1,1), (1,3), (1,5), (1,7) |
| Proof alone | 16 | 8 | All four above and (3,1), (5,1), (7,1) |

If only one departure is allowed, ruling out an 8 below the
**second** bar excludes both 5 and 7. With the proof alone either
premise can contain an eighth, so that strategy needs both bars
checked. Excluding 8 at both still leaves four pairs.

Next hide the same four positions and score the 20 others from
the photograph. Keep **all** pairs tied for highest total similarity
within `1e-10`. Each column below counts settings out of 1,800
across 25 shifts and 72 page 39 example sets, using square Small crops.

| Allowed departures | Contains recorded pair | Contains reversal | Permits 5 or 7 | Only one pair |
|---|---:|---:|---:|---:|
| None | 1,800 | 0 | 0 | 1,800 |
| One reversal | 1,800 | 1,210 | 0 | 590 |
| One reversal or one changed fraction | 1,800 | 1,168 | 1,168 | 632 |
| Proof alone | 1,491 | 1,491 | 1,800 | 0 |

**Why do 632 settings appear decisive?** In a [follow-up](reopen172.py)
I held every other position of each winning table fixed, including
its choices at 18 and 21, then tested all 49 pairs by the proof
alone. In every one of those 632 settings the eight possibilities
returned. In 522, the only difference from the agreed visible
readings was at position 17. Restricting the number of departures
elsewhere can decide the hidden pair without seeing its ink.

## A test using the denominators

Combine each of five photographed quarters with each agreed half
or each eligible example of ⅝, ¾ and ⅞. Exchange like values with
the originals. Copy replacements, keeping their sources in place.
Test both orders. All 130 tables are proof-valid. Positions 18 and
21 remain untouched and ungraded. For this replay the full
[171 reader](../171-numerators/top171.py) sees the entire table as before.

Each row counts the specific claim **(½, ¼)**. The top check
requires two 1s at all five nearby placements from 171. The bottom
check uses isolated denominators and examples of 2, 4 and 8 on
page 35. Both square and aspect-preserving gradient comparisons
must favor 2 or 4 over 8 for each denominator. Otherwise defer.

| Simulated pair | Settings | Proposed | After top check | After both |
|---|---:|---:|---:|---:|
| ¼, ½ | 54,000 | 0 | 0 | 0 |
| ½, ¼ | 54,000 | 54,000 | 54,000 | 43,200 |
| ¼, ⅝ | 18,000 | 300 | 300 | 0 |
| ⅝, ¼ | 18,000 | 17,700 | 15,900 | 0 |
| ¼, ¾ | 27,000 | 22,676 | 312 | 312 |
| ¾, ¼ | 27,000 | 4,075 | 48 | 48 |
| ¼, ⅞ | 18,000 | 360 | 0 | 0 |
| ⅞, ¼ | 18,000 | 17,640 | 0 | 0 |

**The bottom check failed its own test.** On its own it retained
at least 95% of settings for 20/30 quarter–half combinations and
15/15 quarter–¾ combinations. It admitted at most 5% for 10/10
quarter–⅝ combinations but only 5/10 quarter–⅞ combinations.
The 8 at position 23 looked like 4 at all 25 placements. The top
check had already blocked it. The ½ at 17 never cleared the bottom
check, and the one at 5 cleared it 20/25 times. Together those two
marks explain all 10,800 lost swaps.

**For Alice.** The [one-digit question](first172.py) is exploratory.
Given exact context, ask only about the first denominator. The
page 35 examples gave a unanimous 2 in 120/150 presentations of
six halves and 0/300 presentations of twelve other eligible marks.
The reader passed on the remaining 30 presentations. Try an
independent example of 2 on those misses while retaining the 8 at
23 as a control. With
noisy context first check whether any surviving pair even starts
with ½. Keep [H113's doubt marks](../../../notes/NOTEBOOK.md#L22601).

## Reproduce

Based on `a654114c`, worker through `f99f1a49`. [Plan](plan.md)
at `a3eedc66`, hidden search `920d3f18`, denominator check `02747bdf`.
Use [171's environment](../171-numerators/README.md#reproduce) with
the original development photographs. Run from this directory.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B hidden172.py
python -B bottom172.py
python -B reopen172.py
python -B first172.py
python -B test172.py -v
```

Printed pairs use units of ⅛. Tests check every completion by
forward chaining, erase the four hidden windows, compare the proof
search with direct evaluation of 1,854,720 placements of its relevant
factor, and replay the simulations and earlier controls. No images
or individual predictions are included.
