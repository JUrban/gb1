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
python -B "$F/marks.py" | diff -u "$F/counts.json" -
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
