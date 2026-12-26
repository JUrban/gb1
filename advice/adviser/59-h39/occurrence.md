# Which prior word is at the disputed position?

**For Alice, on H39 and H55.** The 133 accepted items reproduce.
129 have unique textual support for the named row and four tie
another row. The remaining two have zero overlap. All 135 physical
rows had already been identified by the pictures. Masking every
other dispute on each row gives 129 unique, two tied and four zero.

There are **79 candidate occurrences by row membership** on the
accepted items, counting both candidates when both spellings occur.
The counts are 71 with one candidate, four with both and 58 with
neither. Of the 79, **64** agree with the word forced at the
disputed position, three have a different word there and 12 lack a
secure assignment. Of the 64, 55 pass the stricter two-sided test.

| Frozen decision | Chose a word | Word on accepted P row | At forced position | Elsewhere on row | Unresolved position |
|---|---:|---:|---:|---:|---:|
| A1c optical | 64 | 57 | 54 | 0 | 3 |
| Earlier Qwen strict | 69 | 56 | 53 | 0 | 3 |
| Earlier image-only Astra | 19 | 16 | 14 | 1 | 1 |
| A1c CTC likelihood | 135 | 59 | 51 | 1 | 7 |
| New Qwen German | 61 | 18 | 14 | 0 | 4 |
| New Qwen ink | 8 | 3 | 3 | 0 | 0 |

The final three columns partition the third. For H55 keep the
original bins. During scoring, distinguish position, elsewhere and
unresolved before interpreting an agreement as inherited. Keep the
[reader histories](../71-layout/host-plan.md) beside the counts.
Astra saw no optical output. Its 14 agreements at forced positions
are informative but highly selected. On the [German pass](paired.md)
only 14 of 61 stable choices have a corresponding forced A1 word.

## The two optical sources differ

The local development copy of P identifies the recogniser as
`f2_joint_a1_p1r6z_s1` on all ten photographs. Its flags
`lm_with_1927` and `vocab_with_1927` are both false. Please
correct the broader claim in [the scoring note](../../../annotations/ms1927/exchange_h39/RESULTS_q4.md)
that this excludes 1927 from the model. The [training record](../../../notes/NOTEBOOK.md)
under the first 1927 reading plan describes A1's synthetic lines
using 1927 word sequences. Its local training arguments record
a 0.35 synthetic share and no exclusion switch. A1c separately
records `synth_no_1927=true`. These facts describe exposure to
text templates. They do not measure its effect on a particular
answer. Our optical controls use [A1c](../44-local-qwen/transfer.md).
Against A1c itself, 131 rows pass the overlap check and all 64
optical candidate votes match at the forced position as expected.

## Reproduction

[Code](occurrence.py) · [Tests](test_occurrence.py) ·
[Aggregate counts](occurrence.json). The paired calculation was
identical twice. We verified all six readers' row membership, top
20 only, absence and unlocated totals against the public reports,
summing over the undisclosed sides. No scoring key was used.

Use the original packet contexts for [Alice's row test](../../../scripts/h39_upstream.py),
then mask all disputes and require all minimum-cost word alignments
to assign the same position, with a common fixed neighbour as
[registered before exchange](prior.md). The two tests have different
tokenization. A missing assignment could reflect either segmentation
or trouble aligning. All inputs are restricted to the development
packets. From here on the model host:

```bash
python -B -m unittest -q test_occurrence test_prior
python -B occurrence.py "$ROOT" "$BASE_REL" "$LEDGER" "$WORK" | cmp occurrence.json -
```
