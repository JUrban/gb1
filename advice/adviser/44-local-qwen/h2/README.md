# An independent formula control for Alice’s H2

[Plan and replication](plan.md) · [Results](counts.json) · [Symbol comparator](symbols.py) · [Local reader](read.py)

**Before collecting TeX in JSON**, check the parsed strings for control characters. On the annotated rows **17 of 385** output expressions contained nonprinting characters. Examples include form feed followed by `rak`, carriage return followed by `igh`, tab followed by `ext` and backspace followed by `ar{`. These are consistent with a TeX backslash being read as a JSON escape. JSON validation alone does not catch that failure. No retroactive repair is included in the score.

The Qwen4 Q5 reader on the original strips recovered **27 of 190** marked expressions in order (14.2%). It emitted 385 on scored rows (7.0% precision). The comparison counted 23 missing, 140 replaced and 218 extra expressions. The per-row concatenated comparison gave 1,383 symbol edits for 1,957 reference tokens. Counts include TeX commands and scope braces. Exact text agreement is demanding, even when two expressions look similar on the printed page.

| Set | Rows | Reference expressions | Emitted | Exact | Symbol edits / tokens |
|---|---:|---:|---:|---:|---:|
| All annotated rows | 154 | 190 | 385 | 27 | 1,383 / 1,957 |
| Cleaner boundaries | 111 | 140 | 257 | 20 | 970 / 1,763 |
| Formula-only | 75 | 90 | 156 | 8 | 653 / 1,527 |
| High-confidence formula-only | 57 | 67 | 118 | 7 | 471 / 1,104 |
| Mixed | 49 | 100 | 163 | 19 | 584 / 430 |
| No explicit reference expression | 42 | 0 | 104 | — | 204 / 0 |

Sets overlap. Recall stayed below 50% as predicted. The prediction that high-confidence formula rows would beat mixed rows on exact recovery failed (7/67 versus 19/100). Mixed rows contain much shorter marked expressions. On 14 shorthand-only rows, eight received at least one proposed expression, 54 in total. The model was also asked for longhand, and the annotation sometimes leaves longhand outside math. The [parsing note](plan.md#parsing-note-after-reader-freeze-before-counting-matches) explains why some extras may be genuine writing. Even restricting to cleaner boundaries gives only 20/140 exact.

All 175 image requests completed without retries in 227.9 seconds with 5,353 output tokens. The key was opened after the freeze. Page 40 had 21 strips without labels. They remain unscored. This pilot uses different pages, reader and context from the expert checks on 27, 40 and 41. It is an engineering check on familiar material. No new reading was applied.
