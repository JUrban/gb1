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

## Command encoding and image size

[Registered comparison](encoding-plan.md) · [At-sign counts](at-counts.json) · [Larger image counts](large-counts.json)

Both narrower predictions held. Transporting TeX commands with an at sign removed the nonprinting characters. Enlarging those inputs gained nine exact expressions over the same prompt at native resolution. However, the precision cost is large. Among 560 emitted expressions, only 31 (5.5%) matched exactly. Do not deploy this reader for direct formula replacement.

| Condition | Exact / 190 | Missing | Replaced | Extra | Nonprinting | Symbol edits / 1,957 |
|---|---:|---:|---:|---:|---:|---:|
| Original | 27 | 23 | 140 | 218 | 17 | 1,383 |
| At sign | 22 | 12 | 156 | 297 | 0 | 1,102 |
| At sign, enlarged | 31 | 15 | 144 | 385 | 0 | 1,169 |

Among the 112 rows with at least one marked expression, the entire concatenated symbol sequence matched in 11, nine and eight rows respectively. Requiring the individual expression boundaries too gives ten, four and six. [An independent edit-distance check](check.py) reproduced all three symbol totals. Run it with the same arguments as `evaluate.py`.

**Failures.** The at-sign arm stopped and resumed twice. Two blank entries on one strip were retained and charged as individual errors. Two strips needed the single allowed retry. One exhausted it on 110.08. The enlarged arm had three blank entries including one on a scored row, and one exhausted retry on 111.11. Both failed rows have zero marked reference expressions. Their empty fallback can undercount extras. The failures remain in the reports. For the new arms, successful responses generated 6,153 and 6,049 tokens. The at-sign arm took about 229 seconds from first start to final freeze excluding the two pauses for handling exceptions, the enlarged run 276.2 seconds. Raw model replies were never repaired or regenerated to rescue a score.

The other worker’s [97/113 result](https://github.com/JUrban/gb1/commit/cd0376c) used different material, a different reader, a different reference and its own alignment and normalisation procedure. It should be evaluated on its own terms. A comparison of reader quality needs common images, a common reference version, fixed symbol rules, and counts of output expressions as well as recovered ones.

## The text examples helped more than the illustrated guide

[Registered comparison](primer-plan.md) · [Reader](primer.py) · [Offline scorer](primer_score.py) · [Paired inputs and counts by page](primer-counts.json)

For Alice, keep the guide treatments separate across readers. On these
five development pages Qwen4 had to locate the expressions itself.
Adding the picture of the five examples to their typed labels lost
**13 exact expressions** and cost **307 more symbol edits**. It cut
the extras from 75 to 45, but missed 15 more reference expressions.
The illustrated guide failed all three expansion criteria.

| Same 96 labelled rows | Exact / 125 | Emitted | Missing | Replaced | Extra | Symbol edits / 1,316 |
|---|---:|---:|---:|---:|---:|---:|
| Larger strips, previous run without examples | 22 | 350 | 11 | 92 | 236 | 762 |
| Five text examples | 27 | 180 | 20 | 78 | 75 | 589 |
| Same text plus example images | 14 | 135 | 35 | 76 | 45 | 896 |

Against the previous run the text examples gained five exact expressions
and cut 173 symbol edits. This is a useful candidate for a repeat. The
older prompt also differs in instructions. Its earlier failed row
111.11 had an empty reference and an empty fallback, which may have
suppressed some extra guesses. The matched text and illustrated arms
used identical words. Their only difference was the added image.

The common formula normalizer gave 22, 27 and 14 exact in table order.
Ignoring letter styles gave 24, 28 and 15. Thus the loss with pictures
does not disappear on ignoring alphabets. Neither new arm emitted a
whole guide expression verbatim after normalization. There were no
blank or nonprinting entries in the new scored outputs. Fewer output
expressions did not mean fewer symbols. The illustrated reader produced
1,881 symbols on scored rows against 1,540 with text examples.

| Page | Previous exact | Text exact | Illustrated exact |
|---|---:|---:|---:|
| 40 | 0 | 0 | 0 |
| 73 | 4 | 7 | 6 |
| 86 | 0 | 3 | 4 |
| 110 | 14 | 11 | 4 |
| 111 | 4 | 6 | 0 |

All 234 new requests finished on the R9700 in 372.5 seconds with
no retries or failures. Both arms include 117 target strips. The
21 unlabelled strips on page 40 remain unscored in every presentation.
The text arm produced 2,576 completion tokens, the illustrated arm
2,902. The scorer replayed both arms and verified the older baseline.
Run IDs are `q4-guide-text` and `q4-guide-illustrated`.

The [same-row H6 comparison](h6.md) uses ten different examples,
a different question and expert positions. The [automatic position
check](optical-plan.md) uses A1 predictions. Neither result enters the
table above.

[Agreement between prompts](agreement.md) also failed as a review
criterion. Of 24 longer expressions shared unambiguously between the
text and enlarged presentations, eleven matched the key in order.
