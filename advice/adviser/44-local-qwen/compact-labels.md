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
