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
