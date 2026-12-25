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

## Reproduction

[Reader](no_default.py) · [Synthetic checks](test_no_default.py)

Use the original [forward packet and server](forward2.md).
The CPU template counted 80,803 prompt tokens over the 25 pages,
150 fewer than before. The longest prompt uses 4,513 tokens and
fits the 1,536-token retry in a 16,384-token slot. Both limits
were checked for each page by comparing the actual request bytes.

```bash
umask 077
D=advice/adviser/44-local-qwen
(cd "$D" && python -B -m unittest -q test_no_default test_choice)
for mode in size read
do
  python -B "$D/no_default.py" "$mode" --packet "$PACKET" --out "$OMIT" || exit 1
done
sha256sum "$OMIT/frozen.json" > "$OMIT/answers.sha256"
python -B "$D/no_default.py" replay --packet "$PACKET" --out "$OMIT"
sha256sum --quiet -c "$OMIT/answers.sha256"
```

## Score after replay

[Paired counts](no_default_eval.py) · [Synthetic cases](test_no_default_eval.py)

A change means a different delivered string after the original
spacing rule. Keep unscored targets in the movement counts.
Non-target rows contribute to the overall word error totals only.
Count tokens from all attempts, including failures.

```bash
(cd "$D" && python -B -m unittest -q test_no_default_eval test_no_default test_stretch_eval)
python -B "$D/no_default_eval.py" --data "$DATA" --packet "$PACKET" --prior "$OUT" \
    --out "$OMIT" > "$OMIT/counts.json"
```
