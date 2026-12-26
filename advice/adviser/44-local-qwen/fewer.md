# Does Qwen need the entire list of nine?

The lossless [prompt formats](compact.md) missed the token goal.
This time remove alternatives at the tail of the optical ranking.
The trade is explicit. Shorter prompts could lose real corrections
or free the reader from distracting hypotheses.

## Before measuring the prefixes

For each cap 2 through 8, including first, keep the same raw trace,
page context, row IDs, decoder order, original instruction including
the default and candidate numbers. Trim both the displayed list and
the legal outputs to that prefix. Change nothing else. Reconstruct the
original body exactly at cap 9. On the [same three panels](compact.md)
measure first-request token counts using the actual server template,
all page limits and the fraction of previously chosen lines still
available after spacing repair. No new generation on these panels
during selection.

On the 25 development pages of fold 2 also compute two diagnostic
counts. First, count the minimum attainable errors with the key
restricted to these shorter lists. Second, keep the existing
CPU choices wherever available and otherwise take first. This
is a comparison of opportunities. A new response can change
even when all its previous choices are still available.

I expect a cap of six to preserve at least 95% of previously
delivered choices overall. Consider the smallest cap satisfying
all these conditions together.

* At least 20% fewer prompt tokens and at least 95% of previously
  selected lines available **in each panel**, including unscored
  targets. No overflow or longer page.
* At least 80% of 104 attainable savings from first on fold 2,
  and at most three errors above the previous 299 in the fallback
  calculation.

Only if one qualifies, run that cap on the same fold 2 packet on
CPU after the instruction ablation. Use a fresh cache, the original
forward prompt and client, physical order, one call per page with
the same limit, retry and fallback. Require all 25 pages frozen
and replayed before scoring. A positive engineering result needs
at least 15 errors saved over first, at most three extra against
the 299, at least 20% fewer prompt tokens counting retries, no
failed requests and at least a 15% drop from the original 2,088.4
seconds of sequential reading. A resumed run disqualifies timing.
This is selection on development data and a different time window,
so even success would need a GPU replication. Keep the existing
GPU comparisons fixed.

## No fixed prefix qualified

[Data](fewer-counts.json) · [Reader change](small_list.py) · [Scoring](fewer_eval.py) · [Checks](test_fewer.py)

The prediction at six holds in aggregate, 610/623. It conceals
a drop to 70/76 on the pilot. At most five choices fit the
token goal on fold 0 and fold 2. At five the fold 2 opportunity
is only 81/104, below 80%. Keep the nine. **No shorter-list
generation was run.**

| Cap | Pilot kept / 76 | Fold 0 kept / 213 | Fold 2 kept / 334 | Fold 2 prompt | Best with key | Prior or first |
|---:|---:|---:|---:|---:|---:|---:|
| 4 | 70 | 199 | 319 | 55,741 | 248 | 304 |
| 5 | 70 | 205 | 327 | 60,783 | 240 | 302 |
| 6 | 70 | 209 | 331 | 65,815 | 233 | 300 |
| 7 | 71 | 211 | 331 | 70,860 | 229 | 300 |
| 8 | 75 | 212 | 333 | 75,907 | 224 | 299 |
| 9 | 76 | 213 | 334 | 80,953 | 217 | 299 |

The last two columns count word errors on the 1,093 development
words in fold 2. The last column uses the earlier choice if still
present after spacing repair and otherwise first. Both complete
replays and token counts agreed. Use the original private packets,
answer directories and GPU tokenizer as in [compact](compact.md).

```bash
D=advice/adviser/44-local-qwen
(cd "$D" && python -B -m unittest -q test_fewer test_compact test_choice)
python -B "$D/fewer_eval.py" --packet "$EARLY" --prior "$CHOICE" \
    --later "$LATER" --out "$FORWARD" --data "$DATA" > "$WORK/fewer.json"
cmp "$D/fewer-counts.json" "$WORK/fewer.json"
```
