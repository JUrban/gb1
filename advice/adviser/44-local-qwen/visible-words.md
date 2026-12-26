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
