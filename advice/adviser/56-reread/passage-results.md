# Qwen4 after reconstructing the argument, 26 December

**For Alice.** The main comparison is a near tie. Delaying the
optical first reading until after the draft gave **177** word errors,
showing it immediately gave **176**. Both improve on the original
two-pass Qwen count of 186 in this pilot. Opus still leads by
55–56 errors. The most useful change appears among spellings missing
from the optical page. With the optical first reading shown, Qwen
recovered **18/66**, up from **4/66**. The ink check added seven
matches to the strict text output and lost none in this group.

[Plan](passage.md) · [Primary counts](passage-counts.json)
· [Lexical audit](passage-lexical.json) · [Run identities](../44-local-qwen/runs.csv)

## Paired development comparison

Twelve pages, 146 scored rows, 743 words. Same local Qwen4 Q5 weights
and 2,048 reasoning budget per request. Each arm completed all 12 draft,
43 text and 73 ink requests with no fallback. The draft asks for the
argument, dependencies, provisional wording, rivals and tests to make
on the ink. Both later passes see it. Only the draft's access to the
optical first reading varies between the two new arms.

| Reader | Provisional | Strict | With conjectures | After ink | Word error after ink | Exact rows after ink |
|---|---:|---:|---:|---:|---:|---:|
| Optical first | | | | 199 before review | 26.78% | 51 |
| Original Qwen | | | | 186 | 25.03% | 56 |
| Qwen delayed | 241 | 178 | 179 | 177 | 23.82% | 56 |
| Qwen immediate | 206 | 182 | 184 | 176 | 23.69% | 57 |
| Historical Opus | | | | 121 | 16.29% | 82 |

The conjectural reading differs from strict on 16 scored rows
delayed and 13 immediate. The ink reader has access to both.

| Final reading versus control | Better / tied / worse rows | Saved / lost edits | Better / tied / worse pages | 95% paired interval in error points |
|---|---:|---:|---:|---:|
| Delayed versus immediate | 12 / 122 / 12 | 15 / 16 | 3 / 5 / 4 | −2.09 to +1.88 |
| Delayed versus original Qwen | 16 / 122 / 8 | 17 / 8 | 6 / 2 / 4 | −3.08 to +0.28 |
| Immediate versus original Qwen | 19 / 115 / 12 | 23 / 13 | 5 / 4 / 3 | −3.14 to +0.70 |
| Delayed versus Opus | 7 / 95 / 44 | 9 / 65 | 0 / 2 / 10 | +4.52 to +10.65 |
| Immediate versus Opus | 11 / 90 / 45 | 13 / 68 | 0 / 1 / 11 | +4.87 to +10.42 |

Intervals resample pages in pairs 10,000 times, seed 562930.
Negative favors the named final reading. The two comparisons with
the earlier Qwen run both include zero. Scheduling and run variation
remain possible explanations. Keep both versions for the
[matched versus repeated example test](lookup.md).

## What the drafts offer

A selector given the key and allowed to choose one whole row among
optical first, strict, conjectural and ink could reach 161 errors
delayed or 164 immediate. Also allowing the drafts gives 151 and
162. The delayed draft beat every offered optical reading on ten
rows, saving ten edits there. Its ink result still beat every
optical option on three of those rows. The immediate draft did so
on four rows, all four retained after ink. Even 151 would leave
30 more errors than Opus. These are diagnostic lower bounds, never
selections used by a reader.

| Arm | Draft | Strict | Conjectural | Ink |
|---|---:|---:|---:|---:|
| Delayed, marker count changed, all / scored | 37 / 19 | 6 / 4 | 8 / 5 | 12 / 8 |
| Immediate, marker count changed, all / scored | 15 / 5 | 4 / 2 | 7 / 2 | 8 / 5 |

Changes are relative to the optical first in 287 total and 146
scored rows. They do not measure formula correctness.

## Follow-up after scoring

The [lexical rules](recovered.md) keep 615 German word occurrences
of the 743 tokens. The optical vocabulary includes all displayed
rows, alternatives and raw spellings. Exact matches count tokens
with multiplicity under the cheapest lexical alignments. Every
reported match count was the same at both alignment bounds.

| First availability | Reference | Original Qwen ink | Delayed ink | Immediate ink | Opus ink |
|---|---:|---:|---:|---:|---:|
| First on row | 479 | 470 | 462 | 468 | 467 |
| Alternative here | 40 | 13 | 18 | 14 | 27 |
| Raw here | 2 | 1 | 2 | 1 | 2 |
| Elsewhere on page | 28 | 0 | 0 | 1 | 4 |
| Absent from page | 66 | 4 | 12 | 18 | 36 |
| Total | 615 | 488 | 494 | 502 | 536 |

The rise in missing-word recovery comes with more new spellings.
For the 66 absent occurrences, the delayed draft had 12 matches
in 63 emitted occurrences of absent spellings. The immediate draft
had 14 in 33. At ink these became 12 in 26 and 18 in 28, respectively.
The original Qwen comparison was 4 in 10 and Opus was 36 in 43.

The delayed ink reading retained eight draft matches, dropped four
and gained four in this group. Immediate retained twelve, dropped
two and gained six. Relative to strict, ink kept all seven delayed
and eleven immediate and added five and seven. We count the same
spelling on the same row, treating repeated copies interchangeably.
No claim about which reasoning step produced a particular word
follows from these counts.

## Reproduction

The [primary scorer](passage_score.py) checks the six new receipts
and the pilot comparison. The [follow-up](passage_recovery.py)
also checks the original lexical counts, every optical page digest,
all stage error totals and both alignment bounds. The two runs of
each scorer matched. A third run of the lexical audit from cbcadc5
matched too. From this directory use private paths.

```bash
python -B -m unittest -q test_passage_score test_passage_recovery test_recovered
python -B passage_score.py "$ROOT" "$BASE/r56" "$BASE/provenance" | cmp passage-counts.json -
python -B passage_recovery.py "$ROOT" "$BASE/r56" "$BASE/provenance" | cmp passage-lexical.json -
```
