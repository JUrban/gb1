# Can the numbered choice prompt be shortened without dropping alternatives?

The [fold 2 CPU run](forward2.md#results-on-25-other-pages) used
80,953 prompt tokens to generate 2,563. Even if the answers got
shorter, reading all those repeated words could dominate cost.
The [earlier coverage check](visibility.md) found that even the
best possible choice among five options would miss useful readings
available among nine. Test two encodings that preserve every choice.

## Before sizing

Use the original forward request packets from the four familiar
pages, the sixteen fold 0 target pages (actual continuation only)
and the 25 fold 2 pages. Their full outcomes are known. Supply the
packet files only. Exclude the current 22-page validation, all
transfer data, test leaves, private answers, reference words and
images. No inference in this step.

Keep the exact order, numbers, first label, raw trace, requested IDs,
continuation, output grammar and timing settings. Count the new
instructions in each prompt. Use two alternatives to the existing
full strings.

1. **One shared frame.** Find the longest common word prefix and
   then nonoverlapping suffix of every option in a row. Write the
   common words once with a slot. Write each numbered middle,
   including the first. Mark an empty middle explicitly. Use a frame
   only if it shortens the row in characters.
2. **One replacement per option.** Keep first in full. An alternative
   may use a single old phrase and replacement if the old phrase is
   found exactly once as consecutive whole tokens in first. Allow
   an empty replacement. Pick the shortest unambiguous representation
   in characters, defaulting to the full option on ties. Use no other
   option as a base.

Verify exact string reconstruction for every option from what is
displayed. Leave a row in full if any special notation is ambiguous
or whitespace cannot round-trip. No changes to the full reader.
Measure prompt tokens with the actual GPU server template and
tokenizer on all 45 original and both sets of 45 candidate bodies.
Verify original totals against the historical CPU counts of 17,113,
58,695 and 80,953. Report coverage, total and worst prompt size,
savings by panel and number of longer pages.

I expect the replacement encoding to save more. Consider a separate
GPU trial only if one representation saves at least **15% on every
panel**, expands no page by over 5%, fits all retry limits and
reconstructs exactly. If both pass, prefer fewer tokens in total,
then the shared frame. No accuracy or speed claim from prompt size.

## Results on 45 input packets

[Measurements](compact-counts.json) · [Code](compact.py) · [Round-trip tests](test_compact.py)

**Neither format qualified.** The replacements saved more tokens
on all three panels and never expanded a page. They reached the
15% minimum only on the four familiar pages. Keep the original
full options. No answer was requested for either encoding.

| Panel | Original | Shared frame | Saving | Replacement | Saving |
|---|---:|---:|---:|---:|---:|
| Pilot | 17,113 | 15,423 | 9.9% | 13,850 | 19.1% |
| Fold 0 | 58,695 | 55,647 | 5.2% | 52,271 | 10.9% |
| Fold 2 | 80,953 | 76,007 | 6.1% | 70,644 | 12.7% |
| Total | 156,761 | 147,077 | 6.2% | 136,765 | 12.8% |

All 5,603 options in 623 target rows round-tripped in each encoding,
including their original first labels. Shared frames shortened 338
rows in characters and replacements shortened 533. Three frame pages
grew in tokens. The largest original prompt was 4,769 tokens. The
largest with a frame was 4,442, and with replacements 3,874. The
different totals tell us nothing about how well a reader could
interpret those substitutions.

The tests include all 3,375 ordered triples of phrases of zero to
three tokens over a two-word alphabet. The server client permits
only template and tokenization requests. Repeating all measurements
gave the same report. Use the original private choice and forward
packet paths.

```bash
D=advice/adviser/44-local-qwen
(cd "$D" && python -B -m unittest -q test_compact test_choice)
python -B "$D/compact.py" --packet "$PACKET" --later "$FORWARD_PACKET" >"$PRIVATE/compact.json"
cmp "$PRIVATE/compact.json" "$D/compact-counts.json"
```
