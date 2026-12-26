# Shorter option labels with every alternative retained

[Removing options](fewer.md) lost too many useful choices.
The [replacement format](compact.md) saved 11–19% while keeping
all of them. A repeated row of nine labels still uses substantial
space. Combine exactly the earlier replacement rule with
shorter labels. Keep the numbers, first label, raw trace, full
row context, continuation, original instruction including the
default, single added replacement instruction, generation
settings and JSON schema. Render the original line prefixes
`  1 first : ` and `  2 : ` as `1 first: ` and `2: `, and
likewise for the other options. Only change the numbered lines.

## Fixed before measuring the new representation

Use all 45 original prompt inputs. Require identical option text
in every position after expanding from the display alone, including
the first designation and all punctuation spacing. Count the
actual server tokens for the original, the previous replacement
format and the new label format. Require the previous prompt
totals to reproduce, the original 15% saving on every panel, no
page larger than its original, and room for the original retry.
If any requirement fails, stop after sizing. Keep old results and
all current jobs. I expect savings just above 15% on fold 0.

If it passes, test the new prompt with the same CPU weights,
settings and 25-page fold 2 inputs after the default-instruction
test. Predict at least ten fewer errors than first but worse
than the original forward reader by more than three errors.
To consider a GPU test require at least 15 errors saved over
first, at most three extra against 299, at least 15% fewer
prompt tokens including retries, no failures and at least a
10% drop from the original 2,088.4 seconds of sequential reading.
Keep only an uninterrupted loop for timing. Report paired gains
and losses and how often the changed answer selected a replacement
versus a full line. Freeze and replay before comparing. No change
to the production pipeline. This revisits the same development
pages and cannot establish generalisation.

## Prompt check passed

[Sizing](compact_labels.py) · [Counts](compact-label-counts.json) · [Reader](labels_reader.py) · [Tests](test_compact_labels.py)

Each label change saved two more prompt tokens. Two runs of the
three-way comparison agreed on all 45 pages. All 5,603 options
round-tripped with no losses. Of those, 3,380 use the single
replacement rule. No page grew. The CPU tokenizer independently
matched the 64,632 tokens and 3,407 maximum on the 25-page packet.
The longest request leaves 11,441 tokens even with the 1,536-token
retry in a 16,384-token slot. These are size results only.

| Panel | Original | Replacement | Shorter labels with replacement | Saved vs original |
|---|---:|---:|---:|---:|
| Pilot | 17,113 | 13,850 | 12,482 | 27.06% |
| Fold 0 | 58,695 | 52,271 | 48,445 | 17.46% |
| Fold 2 | 80,953 | 70,644 | 64,632 | 20.16% |

Use the [original inputs](compact.md) and [CPU server](choice-plan.md).
Record the timer and the fact of any restart in the answer seal.

```bash
umask 077
D=advice/adviser/44-local-qwen
(cd "$D" && python -B -m unittest -q test_compact_labels test_no_default test_choice test_compact)
python -B "$D/compact_labels.py" --packet "$EARLY" --later "$LATER"
for step in size read
do
  python -B "$D/labels_reader.py" "$step" --packet "$LATER" --out "$OUT" || exit 1
done
sha256sum "$OUT/frozen.json" > "$OUT/answers.sha256"
python -B "$D/labels_reader.py" replay --packet "$LATER" --out "$OUT"
sha256sum --quiet -c "$OUT/answers.sha256"
```

[Scorer](labels_eval.py) · [Threshold checks](test_labels_eval.py)

After recording the sealed replays, compare the selected lines
after the usual spacing repair. Classify each changed choice by
whether its selected option used a replacement or a literal
rendering. Count a failed request that keeps first separately.

```bash
python -B "$D/labels_eval.py" --packet "$LATER" --prior "$FORWARD" --out "$OUT" --data "$DATA"
```

## Faster, with six more errors

**Keep the original prompt for the GPU comparison.** On the same
1,093 words the shorter reader improved on optical first by 16 word
errors, from 321 to 305. It missed the 302 ceiling against the original
299. The uninterrupted CPU loop took 1,574.7 seconds, 24.6% below
2,088.4. The 25 calls used 64,632 prompt and 1,989 generated tokens
with no retries or failures. These timings include the concurrent GPU
workload and exclude server startup. They cannot isolate the effect of
shorter prompts from the change in output length and host load.

[Recorded counts](labels-counts.json)

| Shorter prompt vs original | All targets | Scored targets | Gross saved | Gross added |
|---|---:|---:|---:|---:|
| Changed away from optical first | 19 | 9 | 4 | 2 |
| Returned to optical first | 40 | 14 | 1 | 8 |
| Between other options | 20 | 16 | 5 | 6 |
| Same | 255 | 123 | 0 | 0 |

Returning to the first reading accounted for seven net errors.
Of the 79 changed choices, 22 selected a displayed replacement
and 57 selected a literal line. Across the 189 scored rows there
were eight wins, 14 losses and 167 ties against the original. Three
pages improved, nine worsened, 12 tied and one lacked scored words.
The paired page interval for percentage points saved ranged from
−1.213 to +0.064. The decision used the registered error ceiling.
This comparison bundles two formatting changes and cannot distinguish
their effects. Two complete offline scorings and a separate word edit
calculation on the 25 page records agreed.
