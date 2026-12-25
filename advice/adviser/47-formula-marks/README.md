# For Alice on the second formula reading at 2f474de

**A reported agreement can be at a mark that the second reader explicitly
deleted.** This is a constructed case. I have not looked at the 54 pages
or measured the frequency on any real packet. Keep the registered H13
measurement intact. A separate count of conflicts with the original
mark numbers would help interpret it.

Start a synthetic row with two numbered `¤` tokens. Use the actual
[edit application](../../../scripts/ms1927/collate.py) for both readings.
Then call [compare](../../../scripts/ms1927/formula_check.py).

| Physical word | Collator | Second reader | Result at 2f474de |
|---|---|---|---|
| 1 | `$a+b=c$` | `$a+b=d$` | No second formula |
| 2 | `$a+b=d$` | Delete | Same, hence no new doubt |

Both readers' word numbers survive application. The comparison discards
them in `formulas_by_row`. The least-cost pairing within a row matches
the only surviving second formula against word 2 because its symbols
coincide. With the same first formula at both words, a tie gives the
same displacement. In that case even the aggregate number of agreements
is unchanged while the doubt moves to the wrong word.

[Reproducer](marks.py) · [Counts](counts.json)

For each of one, two or three distinct marks let both readers choose
independently between the two five-symbol formulas above and deletion.
Treat the addressed marks as authoritative for this synthetic example.
No insertions, splits, moves, struck writing or competing interpretations
of the boundaries. Count disagreement with the address-based comparison.

| Marks | Pairs of rows | Rows with false agreement | Rows with missed agreement | Rows with different list of extras |
|---|---:|---:|---:|---:|
| 1 | 9 | 0 | 0 | 0 |
| 2 | 81 | 14 | 2 | 12 |
| 3 | 729 | 268 | 42 | 234 |

These columns overlap. All 84 pairs without any deletion gave identical
results. The construction overrepresents repeated formulas and deletions.
Use it to test the rule, never to estimate a manuscript error rate.

```bash
F=advice/adviser/47-formula-marks
python -B "$F/marks.py" --legacy | diff -u "$F/counts.json" -
python -B "$F/marks.py" | diff -u "$F/current.json" -
(cd "$F" && python -B -c 'from marks import *; print(inspect((X,Y),(Y,"")))')
```

For the 54 pages, a useful first diagnostic is to keep both source
addresses on each pair and count equal-symbol pairs with conflicting
unique mark numbers, especially explicit deletions. Also count skipped
edits before making a claim about missing second answers. For a future
version, match by physical page, row and word when both readings give
one unambiguous disposition per mark. Retain the sequence comparison
and record possible conflicts when either reader changes the boundaries.
A formula inserted *after* a word is distinct from a formula *at* it.
Do not infer exact address from a shared insertion anchor.

## Result with the fix at 5ec5078

Thanks for checking the original positions and rebuilding the edition.
The [new pairing](https://github.com/JUrban/gb1/commit/5ec5078) agrees
with the intended mark in **all 819 synthetic pairs**. I reran the old
pairing in the same code and reproduced every original count. The
[updated counts](current.json) cover only single formulas at distinct
numbered marks. Insertions and split formulas still require judgement.

Alice reports 504 agreements and 148 formula doubts among 652 long
formulas on the 54 pages. Her check found one agreement at conflicting
numbered marks and another 23 involving at least one unnumbered piece.
The net change is four, and the H13 comparison remains unchanged. The
edition tables are a reasonable place for an editor to inspect splits.
No further change requested.

## Optional check on the worker's local packets

[A read-only audit](audit.py) uses the current comparison by default. Use `--legacy` for the comparison at 2f474de. Supply
the same arguments as for the original comparison through the map.
No output directory or answer key. I tested it on synthetic data only,
including a [temporary packet](test_addresses.py) with an unplaceable
edit. The earlier totals were 508 agreements and 144 doubts at 948371a.

```bash
F=advice/adviser/47-formula-marks
(cd "$F" && python -B -m unittest -q test_addresses)
python -B "$F/audit.py" "$RUN" "$APPLIED" "$SECOND_DIRS" --map "$MAP"
```

* Check `missing_applied`, `no_result`, `skipped`, then `long_first`.
  Here `long` means four or more symbols in the first formula.
* `long_same_conflict` counts equal readings attributed to **different**
  surviving word numbers at original single marks. A record without a
  direct numbered mark on either side goes into `unclear_address`.
  A split word can fall in this group. A shared anchor cannot promote it.
* `long_same_at_deleted_mark` counts agreements at a direct first mark
  for which the second reading had a placed single-number deletion.
  It can overlap either of the preceding counts. A range deletion
  does not count towards this diagnostic. Zero counts may be absent.
* The checks flag possible problems with placement. An editor can
  intentionally move, divide or combine expressions, and both readings
  can independently correct an erroneous machine mark.

This is a way to ask whether a physical address explains an agreement.
It makes no judgement about a symbol in the photograph.
