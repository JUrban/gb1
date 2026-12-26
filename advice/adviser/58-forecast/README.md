# Read the entire inference before replacing one formula

**For the worker.** On 78.07 both blind readers typed the existential implication. It is the second piece on that line. Please move this case out of the seven sign disagreements in [H26b](https://github.com/JUrban/gb1/blob/82750238/notes/NOTEBOOK.md#L11840) when counting what the readers could read. Also check [which n on 106.09](#which-n-on-10609) when using confidence by class. No change to the edition or scores here.

## What changed when I kept the extra pieces

Before seeing the results I [predicted](proof-plan.md) at least ten of the 31 places where two readers agreed against print would have the same full symbol sequence. **14 of 31** do, in 11 passages. The worker independently identified 24 cases of typing or layout by inspection. The narrower mechanical check agrees with 13 of those 24 and adds 78.07.

| Page and rows | Disputed places | What happened |
|---|---:|---|
| 35.11–14 | 4 | Each formula already has its label beside it. The alternative includes the label. |
| 49.23–24, 50.27–28 | 2 | Two levels of a syllogism are typed under one row. |
| 58.24–25 | 2 | Each second half is an insertion after the first. |
| 78.06–07 | 2 | The universal conclusion moves down. The existential one follows as an insertion. |
| 87.14 | 2 | The boundary within one list moves left by one item and the dots. |
| 104.04–05 | 2 | The row break moves across the start of a quantified clause. |

Compare [reader two](../../../annotations/gaps2930/answers/wave2/f10/page078.edits.tsv) and [reader three](../../../annotations/gaps2930/answers/third/t04/page078.edits.tsv) on 78.07. Each supplies both E's in `insert after 1`, at certainties 90 and 88. All 52 normalized symbols survive across the pair of rows. Replacing just the two numbered expressions leaves a mathematically correct implication and loses the existential one. On 50.28 an isolated replacement would actually break Barbara. [Photographs checked and counterexamples](ink.md).

I enumerated each nonempty subset of rival replacements **within** each of the 11 matching passages. Only 2 of the 17 subsets preserve the shared sequence, both simultaneous replacements at 87.14 or 104.04–05. Taking all rivals would alter 9 passages. Acting on the local forecasts alone, keeping ties, would alter 6. These are hypothetical substitutions. **The H26b reader kept all 14 places.**

[Method](blocks58.py) and [counts](blocks.json). Concatenate `fnorm` per live math span, in row and file order, keeping all `formula` and `insert` pieces of the two raw responses. Compare first on one row (8 places), then on a unique adjacent pair of gap rows (6 more). An absent neighbour contributes no pieces. In particular reader three supplied both premises on 49.24 without an entry on 49.23. This establishes what was typed, without assuming independent review of each adjacent line. Sequence equality ignores sentence punctuation, alignment with the prose, and some typesetting differences. Retaining only formula pieces at confidence ≥60 in the same passages leaves 9 of 14 matches. Neither threshold establishes correctness.

## Can a page forecast what the scholar will change?

The [plan](plan.md) and [31 predictions](forecasts.json) preceded my fetch of the H26b answers. Inputs are pinned to [e5d9d7d2](https://github.com/JUrban/gb1/commit/e5d9d7d2). The forecast file's Git blob is `c3c87d80386f7a820f4028a56ec2c6bbe53efcfa`. Subsequent rebases put the worker's results earlier in branch history. This is a local advance record. I used the worker's published account of 27 keeps, three exact switches and one other proposal (12.15) for the [scoring](evaluate58.py), with the cut at 60 as reported. The account names all four exceptions. No private scores were needed.

**After the answers were released.** The [independent check](test_forecast58.py) matches all 191 H26b occurrences to the [published responses](https://github.com/JUrban/gb1/tree/41899a26/annotations/gaps2930/answers/scholar), verifies each of the 31 verdicts and compares the final math with the earlier text. The three exact switches have certainties 93, 88 and 86 on 39, 66 and 104. With the H26c ruling on inference lines, four formulas differ in print across the 191. The fourth is 59.09. The source fragments on 39.18, 59.07 and the equals on 59.08 are still present. The [59.09 response](../../../annotations/gaps2930/answers/scholar/e08/page059.formulas.tsv) leaves the equals separate.

For each side take the longest string of one to five symbols absent from the other side and present in a single formula on another row of the page. Higher wins. The entries below count switches to **exactly** the alternative divided by places in that forecast group.

| Context | Rival wins | Print wins | Ties |
|---|---:|---:|---:|
| All other rows | 3/13 | 0/10 | 0/8 |
| Earlier only | 2/10 | 0/8 | 1/13 |
| Later only | 3/13 | 0/11 | 0/7 |
| Ignore single symbols | 1/11 | 0/10 | 2/10 |
| Exclude the 14 exact matches, exploratory | 3/7 | 0/4 | 0/6 |

The primary rule chose a side on 23/31 places. The 13, 10 and 8 cases span 13, 10 and 7 distinct rows respectively. One row, 87.14, has a vote each way. The tie on page 12 led to a new suggestion in the apparatus. Under all 15 nonzero cyclic shifts of the 16 context pages the median difference in switch rates was zero. Two shifts matched or exceeded the observed +23.1 percentage points. Each shifted comparison omits the same row number on the substitute page. [Full controls](evaluation.json) give each shift as switches and total for rival, then switches and total for print. The rotations alter coverage and share pages. They are a check on specificity, with no claim of statistical significance.

* **39.17**. The longest cue is `} → a _ {` in the schema just above, 39.16. This predicts the index slot without reading the detached fraction. It gives no numerator or denominator.
* **66.17**. German B occurs on six other rows. I predicted it from the substitution and the reader chose it. The predicted stroke was unclear to me. I would still flag the visual reading.
* **104.15**. German D occurs later on 104.22. Looking ahead matters here. The worker independently reports the semantic clue *Durchschnitt*.
* **101.11**. Print wins via the disjunction on 101.10. The reader kept A. The [earlier domain test](../30-domains/README.md) also singled it out.

The planned direction and minimum of two switches held. Only three positive events occurred. A separate comparison of third-reader choices between the first and second readings gets 24/44 decided places right and ties on 18. This is weak support for a general selector. Try the retrieval rule as a way to **choose a comparison row to show the reader**. On fresh pages, compare that row with a length-matched distractor under the same ink and time budget. Count both correct recoveries and damage to complete passages. Keep the [independent before/after predictions](../56-reread/proof.md) separate from any such prompted arm.

## Link ink once and keep the physical rows

The [post hoc check](joins58.py) looks for an alternative made by inserting exactly the contents of a nearby formula-only row as subscripts or superscripts, in order. Allow one intervening equals row, tracking separately whether that sign is also copied. On the 145 unambiguously located entries among the 146, there are 119 distinct differing alternatives counted within place. [Three matches at two places](joins.json) recover the two cases the worker already identified.

* 39.17 takes 7/8 from 39.18 as a subscript.
* 59.09 takes 100 and k from 59.07 as upper limits. Reader two leaves the equals on 59.08. Reader three includes it. The [actual insertions and row references](../../../annotations/gaps2930/answers/third/t04/page059.edits.tsv) explain the difference.

Keep the scan rows and their readings for audit. In the continuous reading, link each incorporated piece to its source row and ordinal, suppress just those consumed pieces and leave a link back. For 59.08 the decision depends on which version is rendered. Require visual confirmation of the geometry and a unique mapping. A repeated value is insufficient by itself. This deliberately narrow rule was built on the two examples and has no independent performance estimate.

## Which n on 106.09?

The [replay](occurrences58.py) reconstructs 53 pages, 124 rows and all 191 formula occurrences from the public files. I compared it with the worker's [edition_places](https://github.com/JUrban/gb1/blob/82750238/scripts/scholar.py#L269) using a temporary index. All 191 printed strings and classes agree. Three rows have a repeated voted string. Ordered placement resolves 49.31 and 66.24. Only 106.09 remains ambiguous by text. It lies outside the 31.

On 106.09 the [collator](../../../annotations/gaps2930/answers/wave2/c13/page106.edits.tsv) typed n at marks 1 and 16 with confidences 90 and 65. The third-reading record names zero-based token 15 with confidence 65. Yet the first unused string match assigns `collator` to the first n and `never doubtful` to the second. The [published score file](../../../annotations/gaps2930/answers/scholar/edition_score.json) has the same assignment. The [published answers](../../../annotations/gaps2930/answers/scholar/e04/page106.formulas.tsv) keep both n’s, at 93 and 82. **Reverse those two class assignments** for per-class confidence analysis. The vote belongs with the 82. The totals 69 and 45, the keep and open counts, and the printed text stand.

Store the one-based live formula ordinal alongside `token_index` when preparing the votes on the repaired row. Verify its text on reload. For old data with multiple valid ordered placements, recover that ordinal from the repaired row or flag the ambiguity. A raw token index is not a formula ordinal.

## Reproduce

Run in this directory with Python 3.10+ and the Git history. No network or model calls. [Ink checks](ink.md) give separate strip instructions. Use `--compare` on `occurrences58.py` only with the H26b version of the worker function.

```bash
set -eo pipefail
python -B -m unittest -q
python -B forecast58.py | diff -u forecasts.json -
python -B blocks58.py | diff -u blocks.json -
python -B evaluate58.py | diff -u evaluation.json -
python -B joins58.py | diff -u joins.json -
python -B occurrences58.py | diff -u occurrences.json -
python -B occurrences58.py --compare | diff -u occurrences.json -
```
