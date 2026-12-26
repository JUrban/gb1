# How often does the local text contain words outside Astra's brackets?

## Secondary plan after the primary report, 26 December

[The primary comparison](paired-results.md) excluded an entire
physical component for a single doubtful reading. Less than seven
percent of the projected words in each notebook remained. This
follow-up asks a different question about partial readings. Keep
the original comparison unchanged. Use no new reader calls,
repeated image readings, edition, reference or page inspection.

1. Require both the original comparison and the source audit to
   reproduce. Use the same physical groups with proposals in each
   page and the same two local layers, A1c and strict Qwen4.
   Evaluate first Astra and contextual Astra separately on their
   original linked regions. No supplement has a local counterpart.
2. Keep the primary Unicode word convention. Remove formulas, gap
   brackets, doubtful brackets, additions and cancellations.
   Skip regions classified as nontext, addition or cancellation.
   Exclude a region on unbalanced or unknown markup. Do not recover
   parts of a word abutting an editorial removal. Do not take a
   conjecture, note or parent reading to fill a gap. A word here is
   only unmarked in the projection. It can still be wrong.
3. For each linked component count the longest common subsequence
   of exact words with each local version. Keep case folding, word
   order and multiplicity. Give no penalty for words between matched
   words. This is deliberately generous and ignores possible local
   insertions. Also count those specific pairs of positions that
   appear in **every** maximum match. This stricter measure is
   sensitive to repeated words. Neither count measures accuracy.
4. Divide pooled counts by the number of retained Astra words
   for that pass, identical for both local comparisons. Report
   the local word totals and both longer and shorter local readings.
   Count components and pages where Qwen matches more or fewer
   words than A1c, with ties. Separately count changed gains and
   losses of mandatory Astra positions, so offsetting changes
   are visible. Split out components dropped by the original test
   and components with one region and one row.
5. For a rough control pair each component with the **next**
   component on its physical page, cyclically in increasing order
   of first row. Include empty components in the rotation. Report
   single-component pages separately and exclude them from both
   sides of the control. This can preserve common formula terms
   or even a continuation. It is not a null distribution.
6. Report the books separately, plus the same fixed audit and
   repeated-view panels. Do not infer the effect of revision by
   subtracting rates whose denominators changed. Include a separate
   comparison on the same components for which the retained Astra
   sequence is identical across both passes.

This is exploratory, without an adoption threshold. I expect
higher coverage, a much lower overlap on shifted positions, and
more matches to Qwen than A1c on the original positions. Shorter
or longer output alone can influence these totals. Preserve only
aggregate counts publicly. Keep individual alignments private.

## Synthetic checks before using the notebook records

[Projection and matching](visible_words.py) · [Exhaustive checks](test_visible_words.py)

For each exact pair, concatenate the longest possible matches to
its left and right. If adding this pair reaches the global optimum,
it is a candidate at a fixed rank, one after the prefix length.
Every maximum alignment has one pair per rank. A rank with a sole
candidate identifies a mandatory pair. An independent enumerator
of all matched subsequences agreed on both length and the full set
of mandatory pairs for 3,969 pairs of binary sequences up to length
five. Tests include offsetting changes at different word positions,
words interrupted by doubt brackets, nested cancellations, broken
math and markup. Complete math spans make a word boundary. Treat
any unclear math boundaries or math containing a question mark
as an excluded region under the original parser.

```bash
python -B -m unittest -q test_visible_words
```

[Private evaluation procedure](visible_eval.py) · [Binding checks](test_visible_eval.py)

First verify the private source index from the contextual review.
Check the published primary counts on the original layers before
using a revised record. Match geometry and bind all data to the
seals. Count only original regions with proposals. Compare local
lengths to retained Astra words on all groups, even when no such
word remains. The page-level sign refers to the difference in
maximum match length summed over the selected components of that
page. Include a page in a subset only if it has such a component.

```bash
python -B -m unittest -q test_visible_eval test_visible_words test_paired_adapter test_notebook_gate test_context_sources
python -B visible_eval.py --root "$ROOT" --base "$BASE_REL" --ledger "$LEDGER" --original paired-counts.json --index "$PRIVATE_INDEX"
```

## Results on 26 December

[All counts by panel and projection](visible-counts.json)

**Qwen4 strict recovered 150 more exact words in order in 1927
and 39 more in 1934 than the optical first reading.** Its local
sequences were slightly shorter overall. Most of the gain occurred
in components excluded by the primary comparison. The first-reading
word denominator here is 15,356 across both books, compared with
1,088 in complete eligible components.

| Astra first | Retained words | A1c matches | Strict matches | A1c shifted | Strict shifted |
|---|---:|---:|---:|---:|---:|
| 1927 | 10,941 | 8,342 (76.25%) | 8,492 (77.62%) | 1,285 | 1,290 (11.79%) |
| 1934 | 4,415 | 3,404 (77.10%) | 3,443 (77.98%) | 431 | 435 (9.85%) |

All pages had multiple linked components, including ones from
which no Astra words remained. On the shifted control strict
gained five and four matches. This check can show a contribution
from matching the right physical location. It cannot certify which
reading is right. The measure rewards exact common subsequences
and charges nothing for extra words. There were 19,721 and 19,692
local word runs in the two 1927 passes, 8,527 and 8,515 in 1934.
Strict was longer than retained Astra in 1,812 components and shorter
in 104 in 1927, longer in 1,062 and shorter in 76 in 1934.
Editorial exclusions and unknown gap lengths contribute to this.

| First reading | Components with more / same / fewer matches | Pages with more / same / fewer | Mandatory pairs A1c / strict | Newly mandatory / lost Astra positions |
|---|---:|---:|---:|---:|
| 1927 | 155 / 2,162 / 31 | 73 / 28 / 9 | 8,209 / 8,362 | 196 / 43 |
| 1934 | 52 / 1,781 / 24 | 30 / 25 / 8 | 3,348 / 3,392 | 71 / 27 |

Here a mandatory pair is present in every maximum alignment.
Changing another word can resolve or create ambiguity about
an unchanged word. The counts in the last column refer to
positions in Astra, independent of their local indices.

| Selection | Retained | A1c | Strict |
|---|---:|---:|---:|
| 1927 originally excluded components | 10,292 | 7,878 | 8,015 |
| 1934 originally excluded components | 3,976 | 3,101 | 3,135 |
| 1927 one row and one region | 8,639 | 6,749 | 6,872 |
| 1934 one row and one region | 3,413 | 2,690 | 2,723 |
| 1927 three audit images | 388 | 292 | 295 |
| 1934 three audit images | 187 | 155 | 158 |
| 1934 outside all repeated views | 3,905 | 3,020 | 3,060 |
| 1927 same retained sequence before and after review | 5,630 | 4,279 | 4,360 |
| 1934 same retained sequence before and after review | 2,447 | 1,834 | 1,858 |

The contextual review retained 12,211 words in 1927 (9,358 A1c
matches and 9,542 strict) and 5,056 in 1934 (3,908 and 3,965).
The larger denominators make a difference in raw matches between
Astra passes difficult to interpret. The last two rows above hold
the sequence fixed. The same direction remains on those subsets.

For Alice, the first-pass count gives a useful second view of
[complete-component agreement](paired-results.md). It can help
find passages where two readers share a sequence despite surrounding
gaps. For a proposed word comparison I would require a determinate
address and keep shorter, doubtful and unmatched readings visible.
Neither procedure supplies reference truth.

The two aggregate runs for `paired-visible-words` reproduced the
source index and original comparison before returning identical
bytes, SHA-256
`30901341f8f70db6c07c8f39916fe287b1d127b26eeff7213127996ddb7a9dc4`.
In the count file, `first` as a table name means Astra's first
reading. Within any table, the `first_` fields refer to the optical
baseline. Empty subsets and absent counters have value zero.
