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

## Result on 26 December

**List order had the larger effect on both panels.** My prediction
about the preference for label 1 failed. Reversing the physical
order while leaving each number attached to its original spelling
raised the switch rate by an average of 34.87 points on the pilot
and 22.77 on fold 0. Changing numbers alone moved it by −0.66 and
5.87 points respectively.

[Full counts and paired changes](position-counts.json)

| Panel | Fixed number 1, B−F | Fixed number K, R−T | Fixed top, T−F | Fixed bottom, R−B | Interaction |
|---|---:|---:|---:|---:|---:|
| Pilot, 76 decisions | +22.37 | +47.37 | −13.16 | +11.84 | +25.00 |
| Fold 0, 213 decisions | +17.84 | +27.70 | +0.94 | +10.80 | +9.86 |

These are percentage points. At fixed label 1, 29 and 99 actual
strings changed, including eight and 23 moves between non-first
choices. At fixed label K, 39 and 113 strings changed. The large
interaction on the pilot cautions against interpreting the main
effect as a universal preference for the top option.

| Panel | Arm | Left first | Gross saved / added | Errors | Prompt | Generated |
|---|---|---:|---:|---:|---:|---:|
| Pilot | F | 23 | 12 / 4 | 68 | 17,113 | 499 |
| Pilot | T | 13 | 7 / 1 | 70 | 17,113 | 388 |
| Pilot | B | 40 | 9 / 11 | 78 | 17,113 | 499 |
| Pilot | R | 49 | 11 / 13 | 78 | 17,113 | 462 |
| Fold 0 | F | 69 | 12 / 2 | 191 | 58,695 | 1,205 |
| Fold 0 | T | 71 | 11 / 5 | 195 | 58,695 | 1,130 |
| Fold 0 | B | 107 | 16 / 9 | 194 | 58,695 | 1,143 |
| Fold 0 | R | 130 | 20 / 14 | 195 | 58,695 | 1,239 |

Against 76 errors on 420 pilot words and 201 on 545 fold 0 words,
F gave the fewest errors on both panels. All 80 calls succeeded
without retries or fallback. Both offline evaluations agreed.
The sessions ran at different times.

### Next offline check

As registered, use F versus B, holding the original spelling numbers
fixed. Replace only the reversal signal of the [earlier selection
test](selective-choice.md). Keep F as the default output and compare
against the existing full calls and the same three controls on the
same 20 pages. Charge both short orders. Use the same quota, tie
rule and decision thresholds. Predict fewer gains than the previous
F versus R signal. This is diagnostic only. The [22-page follow-up](selective1.md)
has already rejected F versus R. Do not select either by pooling
the familiar panels or launch a new GPU pass based on this check.

### Selection by changes at fixed numbers

[Replay and comparison](position_route.py) · [Counts](position-route-counts.json)

Holding each number fixed changed which groups got the full GPU pass.
Six of the nine pilot groups and 14 of the 24 fold 0 groups overlapped
the original selection. The new rule saved fewer errors on both panels,
as predicted. It failed the selection criteria on both.

| Panel | F alone | Full | F vs R ranking | F vs B ranking | Saved / added vs F | Uniform mean | Uniform ties or wins |
|---|---:|---:|---:|---:|---:|---:|---:|
| Pilot | 68 | 66 | 65 | 66 | 3 / 1 | 66.94 | 39.37% |
| Fold 0 | 191 | 188 | 187 | 190 | 3 / 2 | 189.50 | 71.88% |

The new ranking gave 256 errors overall. The three unchanged controls
gave 257 for disagreement, 255 for length and 259 for switches.
Pilot usage was 76,629 prompt and 17,951 generated tokens, saving 35.0%
of full generation. Fold 0 used 220,206 and 51,021, saving 44.7%.
These are sums from cached calls. Reversing the list detects sensitivity
to the display, with little evidence here that those calls deserve
priority for review. Keep the existing default.

Two offline replays matched byte for byte. Use the same private
directories as above and in [the earlier test](selective-choice.md).

```bash
(cd "$D" && python -B -m unittest -q test_position_route test_selective_eval test_position_eval)
python -B "$D/position_route.py" --packet "$PACKET" --choice "$CHOICE" \
    --grouping "$TRIAGE" --selection "$SELECTION" --data "$DATA" \
    --pilot "$PILOT" --later "$LATER" --position "$OUT" >"$OUT/route.json"
cmp "$OUT/route.json" "$D/position-route-counts.json"
```
