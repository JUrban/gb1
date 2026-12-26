# How often two Astra readings agree

26 December, after the [fixed plan](astra-repeat.md). Repeat
readings stopped before 06:10 UTC. No model calls for this
comparison. The two replays of the original comparison and
the aggregate repeat report agreed. [All panel counts](repeat-counts.json)
include both the common components and single-row subset, exclusions,
supplements, literal agreement and formula counts. The ledger run
is `paired-image-repeats-v2`. The first adapter withheld results
on unrecognised region labels. Its replacement keeps the primary
adapter intact and documents the additional labels in the plan.

**The two Astra sessions often agree in what survives the filter.
Very little prose survives.** On the 52 additional pages of 1927
only 92 of 8,136 projected words of the initial reading qualify
(1.13%). On 28 pages of 1934 it is 145 of 2,850 (5.09%).
These are the initial reading's word counts on regions linked
to a detector proposal. Any uncertainty in either reading can
exclude a whole connected passage. Formula regions can qualify
without adding words. Gaps have no known word count.

## Word differences on eligible components

A and B are the original and the separate repeat Astra readings.
Q is the fixed Qwen4 strict text pass over A1c. Each entry is
the sum of word edit distances over the sum of the longer of
the two lengths in each compared component. The three pairs use
the same physical components but can have different denominators.
These are disagreements. No reader is a reference.

| Notebook and panel | Pages | Eligible / linked | A and B | A and Q | B and Q |
|---|---:|---:|---:|---:|---:|
| 1927 audit 1 | 3 | 3 / 57 | 1/26 | 5/27 | 4/27 |
| 1927 audit 2 | 3 | 2 / 58 | 0/12 | 3/12 | 3/12 |
| 1934 audit 1 | 3 | 24 / 86 | 0/13 | 9/14 | 9/14 |
| 1934 audit 2 | 3 | 22 / 86 | 0/10 | 7/10 | 7/10 |
| 1927 expansion | 52 | 105 / 1,044 | 1/92 | 51/106 | 51/106 |
| 1934 expansion | 28 | 198 / 813 | 13/145 | 64/154 | 66/152 |

The audit rows use the same three pages twice per volume with
different repeat sessions. The expansion uses the first four
complete groups of 20. The 37 other completed readings remain
separate. No page was substituted.

## Nonempty agreement in the expansion

| Notebook | All three | A and B only | A and Q only | B and Q only | No nonempty pair | All empty |
|---|---:|---:|---:|---:|---:|---:|
| 1927 | 13 | 34 | 0 | 0 | 6 | 52 |
| 1934 | 11 | 30 | 4 | 1 | 10 | 142 |

Counting three empty word sequences as an agreement would
dominate these totals. Both Astra sessions share a model,
training examples and transcription conventions. Their agreement
can locate stable differences from the optical pipeline. It
does not establish which reading is right or predict the error
rate on the notebooks as a whole.
