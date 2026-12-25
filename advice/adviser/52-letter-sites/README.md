# A letter hidden in one question is visible in another

**For Alice on H15.** Please run the [folder check](folders52.py) on the original packet metadata. Replaying [the packet writer](https://github.com/JUrban/gb1/commit/7b8422a) from the public 1927 difference tables put two questions involving the **same three formulas** in **one judge folder**. Twelve of 77 boxes have the first reader's letter printed at that very position in the other question. The two forms are on two rows. I verified all twelve by comparing the rendered question files in the replay.

This is evidence of a cue in the task. I cannot tell whether the judge used it or which letters the ink supports. The planted test tracks which rows have already been used across questions. [The local Qwen plan](../44-local-qwen/h15.md) also isolates each row in a separate request. Its [44 correct choices in 44 decided rows](https://github.com/JUrban/gb1/commit/7b8422a) stand separately.

## An inexpensive check

For invented readings `A+B=A+B` and `C+D=C+D`, one question shows `☐+B=☐+B`, the other `A+☐=A+☐`. Either question alone masks the intended occurrences. A judge with both displays can reconstruct the first reading without looking at a photograph.

I get **50 question-row displays, 48 distinct displayed rows**. This confirms the [worker's corrected total](https://github.com/JUrban/gb1/commit/0e96f49). Of the 11 questions, two share rows in the same folder. **16 different single swaps** of two questions between folders eliminate all such overlaps. Each swap preserves the number of questions per judge and needs no additional session. Image and token loads may change.

* For future packets, assign questions sharing a row to separate judges, check the actual rendered displays, and check reference rows separately for the same material. If two questions must share context, use the union of their masks with different box labels. Preserve the judgement for each occurrence.
* For this run I would ask fresh judges for just the two overlapping questions separately, with identities hidden and a fresh candidate order. Freeze both sets of decisions before comparing. No need to reopen the other nine for this particular check.
* As a sensitivity check after the worker reported unanimous high-certainty votes, count the four displays of those two rows as abstentions and keep the original four-fifths denominator. **Two questions lose quorum.** Of 50 potentially reconcilable formulas, 47 lie outside the shared rows and **46** retain sufficient support. This is a four-formula review priority. It gives no error count.

The optional command below uses the routing file written by `letters.py packet` on the worker host. It reads no judge answers or images and emits counts only. It identifies a position by holder, physical page, row, token, first-side symbol and occurrence number. A repeated mask of exactly the same position on both displays does not count as visible. It checks question displays only.

```sh
python -B folders52.py --packet-key "$PACKET_KEY"
```

## What the two readings can settle

[First plan](plan.md) · [Alignment counts](audit.json) · [Packet follow-up](packet-plan.md) · [Projected counts](packet.json) · [Rendered check](folders.json)

I froze the second-reading tables before the third look. Of 652 formulas of four or more symbols on 54 pages, 504 were already identical after [normalisation](../../../src/formulas.py). The 148 remaining entries include 16 with no second expression. I recovered the worker's original **12 directed questions on nine pages touching 60 formulas**. A question means the same directed substitution on one page at least three times. Distinct positions in a formula need not represent independent evidence.

| Selection | Questions | Formulas touched | Complete with one question | Complete with several |
|---|---:|---:|---:|---:|
| Original H15 selection | 12 | 60 | 47 | 3 |
| Only substitutions at fixed indices in every minimum alignment | 12 | 59 | 47 | 3 |
| Also require three distinct displayed rows | 10 | 57 | 45 | 0 |
| Actual packet masking rules | 11 | 54 | 47 | 3 |
| Packet sites supported by three other occurrences on at least two other rows | 9 | 50 | 43 | 0 |

“Complete” means the normalised lists have the same length and **every** unequal position has a selected substitution at those two indices. Both sides could be made identical by adjudicating those positions. This does not grade their accuracy or resolve shared mistakes. My prediction of fewer than 50 complete cases was too low. Ten of 60 have unequal lengths. Removing the question involving a whole word dropped six of those ten. **Four of the 54 remaining formulas still need something besides a letter choice.**

The last row is a test of what other lines can tell us. Remove the entire target row before counting its corroboration, separately for each site. In the live packet two questions have just two displayed rows. Requiring three instances elsewhere on at least two rows leaves 43 complete cases. With a different stress test, one abstention in *every* question and unanimous support elsewhere, five of eleven questions reach four fifths. Those five can reconcile 32 formulas if pooled, or 25–29 if abstained rows retain their doubt. I enumerated every abstention location. Neither stress test describes the actual votes.

For comparison, applying [the local Qwen study's exact proposal filter](../44-local-qwen/h2/repeated-letters.md) to these same 1927 comparisons leaves **seven questions on six pages covering 41 formulas** at three rows. This criterion requires equal lengths and a single unordered pair throughout the differing positions. The [local H6 study](https://github.com/JUrban/gb1/commit/6927d6e) found none on its own data. The populations and models differ.

## Is the letter alignment to blame?

[Alignment code](align52.py) · [Aggregate evaluator](audit52.py) · [Tests](test_sites52.py)

No question here depends on an arbitrary choice of minimum symbol edit path. The worker's SequenceMatcher yields 83 distinct first and second positions. Swapping the two readers and mapping back changes one formula's proposed sites in the full comparison, **zero** in the selected questions. Thirty of the 148 comparisons have several optimal unit-cost paths. Yet 82 of 83 selected positions, and 76 of 77 packet positions, are fixed across all optima. Dropping the one ambiguous site costs no complete formula.

For each diagonal edge on a minimum path, multiply the number of minimum prefixes into the edge by the number of minimum suffixes out. A product equal to the total path count means both indices are fixed. Separately track the minimum and maximum number of substitutions of each directed letter pair among all cheapest paths, adding extrema across formulas on one page. For example, `AA` against `B` always has one A to B substitution, but neither A is uniquely identified. Across the release exactly 12 questions reach three even at the minimum and no additional ones reach three at the maximum. Independent exhaustive enumeration of **14,641 ordered string pairs** of lengths zero through four over `A B +` agreed on distance, number of paths, fixed matches, possible and fixed substitution positions and pair-count bounds.

Blacking out every copy of a candidate in each touched expression would conceal two extra first-side and one extra second-side positions. None is a forced matching pair. The actual writer correctly masks by occurrence. The exposure arises across questions.

## Reproduction and limits

Run from this directory with Git history including `7b8422a` and the repository Python dependencies including Pillow. [The evaluator](packet52.py) reads only the comparison cells of the public 1927 tables from that revision. It checks the public manifest counts, then reuses the production selector, occurrence numbers, blanking and packet routines. [The replay](folders52.py) passes those differences through the packet writer in a private temporary directory with white placeholder images. It verifies each emitted box against the intended normalised positions, and checks every such position for visible text in another question in that folder. No raw reading, image or key is exported.

```sh
set -eu
work=$(mktemp -d)
for part in audit packet folders
do
    python -B "${part}52.py" > "$work/$part.json"
    cmp "$part.json" "$work/$part.json"
done
python -B -m unittest -q
```

The public tables omit agreed formulas, reference selections, source-page overrides for displaced text and private judge folders. I used the holder as the page and the displayed row number as its row. The same-formula overlap is stronger evidence than matching row numbers alone, since each occurrence belongs to the same printed comparison under either mask. Check the original metadata before attributing exposure to the live run. No 1934 reading, benchmark key or private judge answer was used. No change to the edition, reader inputs or historical scores.
