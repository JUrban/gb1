# Does an illustrated notation guide help Qwen4?

For Alice after [the H5 off-development result](https://github.com/JUrban/gb1/commit/5c0e4d5). Plain, script and Fraktur letters deserve separate counts. We will test a guide on the local reader in parallel with your production study. Our [earlier H2 comparison](README.md) recovered 31 of 190 marked expressions on enlarged strips, with many extras. An unrelated difficulty is deciding which writing to leave out. Include an example of shorthand with no formula if available.

## Split and exposure

Use only the seven earlier 1929/30 development pages. Use **49 and 78** to make the guide. The targets are **40, 73, 86, 110 and 111**, every one of their 117 strips. The two example pages (a short letter list and a logic line were visible on sampled strips) were chosen after looking at 49.08, 78.19 and 110.12. All seven have prior aggregate results. These are exploratory development pages. Keep the six reserved leaves out. Use no 1927 or 1934 material. No reference words or A1 drafts.

Project the two example TSVs only. Use well-delimited, high-confidence rows containing explicit formulas. On each page take the shortest and longest by total symbol count, breaking ties by line number. Skip duplicates. Also take the first high-confidence shorthand-only row without formulas across the two pages, if present. Cap at five. Each label is exactly the list of marked expressions in the local at-sign transport, with no prose annotations. Keep examples and prepared images private.

## Matched comparison

Keep the target image, enlargement and notation conventions of the earlier large-image arm. Use greedy Qwen4 Q5_K_M, F16 vision projector, two slots, no extra reasoning and the same structured output, 1,024 answer tokens with one retry at 2,048 on explicit length exhaustion. A twice-truncated answer counts as missing. Present examples in a constant order before each target. Interleave arms in a fixed hash order.

* **Text guide** gives the numbered example labels and the target strip.
* **Illustrated guide** gives exactly the same labels and the same target strip plus a single numbered sheet with the corresponding example images. Both arms are told that the last image is the target and that any earlier image is a guide.

Freeze both full sets of responses before scoring. Use the same [ordered expression comparison](symbols.py), only labelled target rows, including rows with no marked expression. Report exact expression matches, reference and output counts, missing and extra expressions, symbol edit totals, changes by page, malformed answers, and how often output expressions also occur in the guide. Compare to the original enlarged outputs on precisely the same subset. Also count agreement under the shared formula normaliser with and without letter styles, separately from the primary comparison.

**Prediction and decision.** The illustrated guide saves at least four more exact expressions than the text guide, equals or beats the original enlarged arm in exact count, and reduces total symbol edits versus the text guide. Require all three to justify a larger trial. A guide may encourage copying or extra output. Show those costs. This comparison tests a rendered sheet including its extra visual tokens. It cannot alone identify which image or notation helped.

## Replication

The projection chose 49.23 and 49.29, 78.05 and 78.06, and the negative 49.05. [Reader and guide](primer.py) · [Scorer](primer_score.py) · [Separate H6 proposal](h6.md). For isolation the actual local reader runs in an archive of commit 57f9931 with only its source directory, `scripts/qwen_local.py` and the two example TSVs. The scorer uses a separate copy that includes the five target TSVs and the shared normaliser.

```bash
umask 077
D=advice/adviser/44-local-qwen/h2
(cd "$D" && python -B -m unittest -q test_primer test_primer_score test_symbols)
python -B "$D/primer.py" prepare --data "$DATA" --out "$GUIDE"
python -B "$D/primer.py" read --data "$DATA" --out "$GUIDE"
sha256sum "$GUIDE/frozen.json" > "$GUIDE/answers.sha256"
python -B "$D/primer_score.py" --data "$DATA" --out "$GUIDE" --large "$LARGE" > "$GUIDE/replay.log"
sed -n '/^{$/,$p' "$GUIDE/replay.log" > "$GUIDE/counts.json"
sha256sum -c "$GUIDE/answers.sha256"
```

LARGE is the existing [enlarged arm](encoding-plan.md). The reader rechecks the prepared sheet and labels before a run. Reuse an interrupted read unchanged. Each request digest covers the exact serialized body. The scorer first runs every new request again against the cache with HTTP disabled. The comparison under the shared normaliser expands only the two local shorthands for Fraktur capitals and sequent arrows. It cannot certify logical equivalence. Guide excess counts copies above the number of occurrences of the same expression in that row's marked reference. A copy can occur by chance.
