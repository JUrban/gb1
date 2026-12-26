# Separating list order from the number on each reading

In the [CPU test](choice-plan.md) reversing the list nearly doubled
switches on both panels. It moved the optical favourite from the top to
the bottom **and** reassigned number 1 to the last alternative.
The effect could come from list position, associations with numbers,
or both. This matters when using order disagreements to send a group of
rows to the [slower GPU pass](selective1.md).

## Plan before the new calls

Keep the two original arms and add two using the same single-slot
CPU reader. Use exactly the 20 original page packets, including
the original continuations on fold 0, and all 289 targets. In each
list of length K change only the displayed digits from i to K+1−i.
Keep the first marker attached to its original spelling, JSON schema
including the ascending order of allowed numbers, raw trace, context,
instructions, output budget, retry and fallback. Decode by the new
numbers. No hints or answers from the original calls. Interleave
the two new arms by page, alternating which goes first as before.
Freeze both together and replay all four arms before evaluating.

| Arm | Physical order | Numbers down the list | Label of the optical favourite |
|---|---|---|---|
| F, previous forward | Original | Ascending | 1 |
| T, new top | Original | Descending | K |
| B, new bottom | Reversed | Descending | 1 |
| R, previous reverse | Reversed | Ascending | K |

Use the percentage of targets where the decoded string differs from
the optical favourite, after the original spacing repair. Compute
each contrast separately for the 76 pilot and 213 fold 0 rows.

* Effect of reversing the physical list at fixed labels, in percentage
  points, is ((B−F)+(R−T))/2.
* Effect of reversing the labels at fixed physical order is
  ((T−F)+(R−B))/2.
* Report both simple differences for each effect and R−B−T+F.
  Also report paired changes in the actual strings, not just net
  switching rates. A change between two other options is still a change.

I expect a greater preference for number 1 than for the top position.
Call the number effect larger only if it exceeds the list effect by at
least ten percentage points on **each** panel and both of its simple
differences are positive on each. Use the symmetric criterion for
list order. Otherwise treat the mechanism as unsettled. Reject both
interpretations if any page needs fallback. Interactions can also
reflect ascending versus descending numbering or the different
serving sessions. These tests are descriptive and use the same model.

Also count output and prompt tokens, retries, word costs, gross savings
and harms, relative to optical first across all 61 and 97 scored
rows. Use these as diagnostics only. If numbers dominate, test
disagreement under fixed physical order for routing on the existing
pilot and fold 0 data before proposing any GPU change. If list order
dominates, instead hold numbers fixed. Neither comparison is an
independent test on new pages. No changes to the queued fold 1 test
or sealed notebooks.

## Input check

[Reader](position.py) · [Synthetic checks](test_position.py)

The 40 new calls contain 578 decisions and 5,194 displayed choices.
Every list has exactly one first designation. Across all 80 bodies
including potential retries, every differing byte was an ASCII digit
and all lengths were unchanged. Each new number-to-line map matched
the old map for the opposite physical order. The CPU tokenizer counted
151,616 prompt tokens. The maximum was 4,769 of 16,384, leaving
10,079 spare even with the retry.

Use the original [packet and CPU server](choice-plan.md) with a
fresh private output directory.

```bash
umask 077
D=advice/adviser/44-local-qwen
(cd "$D" && python -B -m unittest -q test_position test_choice)
python -B "$D/position.py" size --packet "$PACKET" --out "$OUT"
python -B "$D/position.py" read --packet "$PACKET" --out "$OUT"
sha256sum "$OUT/frozen.json" >"$OUT/answers.sha256"
python -B "$D/position.py" replay --packet "$PACKET" --out "$OUT"
sha256sum --quiet -c "$OUT/answers.sha256"
```

## Comparison

[Scorer](position_eval.py) · [Contrast checks](test_position_eval.py)

The scorer replays all four arms from their separate caches, then
rebuilds the original reference panels and requires the entire
previous report to match. The synthetic checks cover all 81 combinations
of four decisions with three spellings. A separate local exercise
returning number 1 for every new choice retained the optical favourite
throughout B. Appending a newline to one simulated response caused
replay to reject it.

```bash
(cd "$D" && python -B -m unittest -q test_position_eval test_position test_choice test_choice_eval)
python -B "$D/position_eval.py" --packet "$PACKET" --original "$CHOICE" \
    --out "$OUT" --data "$DATA" --pilot "$RUN"
```
