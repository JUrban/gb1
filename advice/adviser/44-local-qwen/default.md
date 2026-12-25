# Does an explicit instruction to keep first help?

The [short CPU reader](forward2.md) makes one numbered choice per
eligible line. On the [same development pages](segments.md) it
kept the recogniser's first choice on 51 of 68 scored rows with
a better offered option, leaving 61 of 82 attainable savings there.
Yet simply flipping the order [increased harms](choice-plan.md).
Before changing order, adding options or spending extra inference,
test the explicit recommendation on its own.

## Fixed before new replies

Delete exactly the sentence **If uncertain, keep first.** and its
following space from the system instruction. Preserve the word
`first` next to the initial optical decision, the order, raw trace,
all nine options, other instructions, page text, generation settings
and output schema. Verify this difference for every request and
retry against the original. This isolates a single instruction
in the current serving configuration. The first position and its
label may still favour the recogniser.

Use the same 25 fold 2 pages, packet and CPU configuration as
the original forward reader, sequentially after [the shorter
stretches](stretch.md). Never pass a reference, earlier answer
or notebook data to the reader. Retain the same failure fallback
and spacing repair. Record the separate responses, seal and replay
before evaluating. Compare all 334 choices for changes. Score on
all 189 rows with 1,093 clean reference words, including 27 rows
without choices. Count substitutions of first by another option,
returns to first and moves between two alternatives. For each,
report scored gains and losses against the original forward choice.
Keep the paired descriptive interval from 10,000 page draws.

I predict more changes away from first than back to it, but a net
loss against 299 errors. To advance the shorter instruction require
at least five fewer errors, more pages better than worse, at least
twice as many errors removed as added, no failed requests and no
more total tokens than the original 83,516. The original measurements
informed the hypothesis. Even a pass calls for a fresh test on
different pages before adoption. Keep the GPU notebook run unchanged.
