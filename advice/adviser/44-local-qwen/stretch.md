# Let local Qwen choose shorter stretches

[The coverage calculation](segments.md) gives 217 errors with
perfect whole-line selection and 212 with independent choices
between shared words preserving the number of formula marks per
stretch. The main opportunity is the difference between the 299
errors from Qwen and 217 with perfect selection. Can the short
reader improve selection with explicit local alternatives?

## Procedure fixed before new evidence

Use the CPU server configuration of [the original run](forward2.md)
after the active CPU study finishes. Same GGUF, single slot, page
order, 25 development pages, packet, raw text, generation limit,
temperature zero, retry on length only, no reasoning and no
continuations. No prior Qwen answer, reference or judgment enters
the reader. Leave the GPU transfer intact. This is exploratory,
selected because of measured potential on these same pages.

Construct the protected branches of the registered [split](segments.md).
Use exact word sequences after the original spacing rule. Keep
the first occurrence of every distinct stretch in recognizer order.
Display fixed words once in a frame with numbered blanks. Display
the original first reading and raw trace once per target row.
Ask for one number per blank where a real choice remains. Represent
an empty stretch explicitly. Use the first option when a page
fails. Reconstruct in original sequence with single spaces between
tokens. No further normalization or postprocessing. Keep the 27
scored rows without targets fixed.

Measure on the same 189 rows and 1,093 words after sealing and
offline replay. Compare to 299 errors with complete-line forward
and 321 optical first. Report gross gain, gross cost, pages helped
and harmed, rows where the output differs from every **displayed**
option, their gain and loss, failures, prompt and generated tokens.
Keep the same 10,000 paired page bootstrap draws for descriptive
uncertainty. To advance require at least **five** fewer errors
than whole-line forward, more pages helped than harmed against it,
no failed calls and at most 50% more prompt tokens than 80,953.
Count recombination as independently promising only if answers
outside the displayed set save at least two net word errors versus
whole-line forward. Even success would still require an independent
page sample and a GPU test. No notebook or production change here.

## Preparation

[Split a line](word_parts.py) · [Reader](stretch.py) · [Checks](test_stretch.py)

The branch builder is shared with the ceiling study. Its original
counts reproduced byte for byte after the split. Preflight on the
existing CPU server with its own template and tokenizer counted 25
requests, 76,324 input tokens and 4,061 for the longest request.
There are 521 blanks on 334 eligible rows. A 1,536-token retry
fits every page within the 16,384-token slot. The preflight makes
no generation requests.

Use the original [forward packet](forward2.md#reproduction-of-the-reader)
and the same CPU server. Keep the existing forward replies separate.
The only private input to the new reader is the packet.

```bash
umask 077
D=advice/adviser/44-local-qwen
(cd "$D" && python -B -m unittest -q test_stretch test_segments test_choice)
for mode in size read
do
  python -B "$D/stretch.py" "$mode" --packet "$PACKET" --out "$STRETCH" || exit 1
done
sha256sum "$STRETCH/frozen.json" > "$STRETCH/answers.sha256"
python -B "$D/stretch.py" replay --packet "$PACKET" --out "$STRETCH"
sha256sum --quiet -c "$STRETCH/answers.sha256"
```

## Score after both seals

[Scorer](stretch_eval.py) · [Synthetic cases](test_stretch_eval.py)

Check both answer digests, replay each page offline and verify
that the packet projection and target addresses still match.
Compare whitespace-delimited tokens after the registered spacing
rule. Count an output outside the displayed set only if it differs
from every available complete choice after that rule. The length
of an unsuccessful request contributes to both token totals.
Pages without a reference still contribute to the time and costs.

```bash
(cd "$D" && python -B -m unittest -q test_stretch_eval test_stretch test_segments)
python -B "$D/stretch_eval.py" --data "$DATA" --packet "$PACKET" --prior "$OUT" \
    --out "$STRETCH" > "$STRETCH/counts.json"
```

## Result on the 25 development pages

**Neither test passed.** Selecting shorter stretches saved
two errors against the whole-line reader, short of the five
required. It removed 12 errors and introduced ten. It helped
seven pages and hurt four. Thirteen tied and one lacked a
reference. On the 1,093 scored words the observed reduction
was 0.18 percentage points. The descriptive paired interval
was −0.49 to +0.91 points. Keep the whole-line reader.

| Method | Errors | Prompt tokens | Generated tokens | Reading loop in seconds |
|---|---:|---:|---:|---:|
| Optical first | 321 | | | |
| Whole line | 299 | 80,953 | 2,563 | 2,088.4 |
| Shorter stretches | 297 | 76,324 | 4,545 | 2,227.0 |

The new reader changed 79 of 334 targets versus first and 66
versus the [previous reader](forward2.md). Only **four** outputs
were absent from the complete displayed lines. Three had a
reference, with seven errors instead of eight on 33 tokens. That
is one net saving from recombination, short of the two required.
All 25 requests completed without retries. Serving load varied
between runs. The 77% increase in generated tokens and 5.7%
decrease in prompt tokens are more directly comparable than
elapsed time.

[Recorded counts](stretch-counts.json). Two offline replays
matched byte for byte. An independent check used
`editdistance.eval` on lists of words in the two sealed page
outputs and the original folds' references. It reproduced both
error totals, gross gains and harms, all page counts and the 66
changed answers. After the scoring command above run

```bash
cmp "$D/stretch-counts.json" "$STRETCH/counts.json"
```
