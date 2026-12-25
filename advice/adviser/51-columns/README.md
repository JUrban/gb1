# A correct reading can lose its proof on the way to the page

**For Alice, before scoring the next set of formula disagreements.** On 1929/30 page 119, following the collator's [explicit instructions](../../../annotations/collation_2930/c4/notes.md) changes **14/24 exact formulas to 21/24** in a reconstruction of the public packet. Every word, symbol, strike and certainty stays the same. The code places every eligible edit but changes the order of the proof, moves two formulas across the column boundary and labels two with the page number's row.

[H12](https://github.com/JUrban/gb1/commit/ab76f7d) attributed nine disagreements to the two columns here. The private second-reader results and original applied file are unavailable to me. I recovered seven matches against the typed **reference**. I cannot count changes to the H12 reader pairs from this material. Keep the historical scores. This is a known difficult facing page in recogniser training. [Plan before replay](plan.md) · [Counts](columns.json) · [Tests](test_columns51.py)

## The instructions and what happened

The [layout reader](../../../annotations/collation_2930/layout/p008.json) saw the vertical division and explained why a permutation of whole rows could never express the correct order. [The edits](../../../annotations/collation_2930/c4/page119/edits.tsv) put seven left fragments after the same anchor `r00:1`. In the notes the collator requests all seven together in file order. From top to bottom their source rows are **3, 5, 6, 7, 8, 9, 10**. The three right-column additions belong in rows 7, 8 and 10. The photograph confirms this arrangement.

Replaying [the application code](../../../scripts/ms1927/collate.py) at 60 gives 32 eligible instructions, zero skips and **3, 6, 10, 9, 8, 7, 5** for the left rows. Three mechanisms interact.

1. **Order.** When locating a destination after a numbered word, `after_index` passes consecutive newly added tokens anchored there. It stops at moved tokens. So the two `new` lines accumulate in file order, followed by the five moves in reverse. This also happens with just two moves in a synthetic packet. All 32 sequences of five `move` or `new` operations at one positive word address exhibited this split.
2. **Stay.** The left words at `r07:1` and `r10:1` have already moved. An `insert after 1` addressed to either now lands on the left too. Reversing the edit lines does not fix this. An addition made before a move travels with the moved word. The third insertion, after `r08:5`, stays on the right.
3. **Source.** For `new` the code assigns the destination row to the new text. [The scorer](../../../scripts/rehearsal_score.py) selects rows *after* application. Row 0 is a page number and absent from either row selection. The left formulas from 3 and 6 drop out even though both were supplied. On strict rows, 3 should drop out and 6 should remain.

## Same output tokens, three controlled changes

[Replay](columns51.py) uses the marked layout reconstructed from numbered [packet rows](../../../annotations/collation_2930/c4/page119/rows.tsv), `base`, `read_edits`, `apply_pages` and the production mixed scorer. I used the [German page](../../../transcription/de/p119.md) and [alignment](../../../annotations/align/p119.txt), treating `[wollen?]` as a single word at position 38 to recover all 105 indices. The table includes approximate alignments. The last column restricts both streams to the 14 exact rows.

| Instructions honoured | Read | Exact / 24 | Different | Unread | Extra | Wrong symbols / 350 | Strict exact / 16 |
|---|---:|---:|---:|---:|---:|---:|---:|
| As applied | 22 | 14 | 7 | 3 | 1 | 79 | 9 |
| Order | 22 | 16 | 5 | 3 | 1 | 76 | 10 |
| Stay | 22 | 16 | 6 | 2 | 0 | 40 | 10 |
| Source | 24 | 14 | 7 | 3 | 1 | 79 | 9 |
| Order + stay | 22 | 19 | 3 | 2 | 0 | 27 | 12 |
| Source + order | 24 | 18 | 3 | 3 | 2 | 53 | 12 |
| Source + stay | 24 | 17 | 7 | 0 | 0 | 34 | 10 |
| All three | 24 | **21** | **3** | **0** | **0** | **5** | **13** |

Word edits remain 10/70 overall and 10/44 on strict rows. The public mixed scorer reports extra expressions separately. Changes in which passages get matched can hide a fix to one address. The last ordering was independently reconstructed by applying local additions first and selecting the eight left tokens by source address alone. The entire token sequence including strike flags and certainties agreed.

**Control for the [second reading](../../../scripts/ms1927/formula_check.py).** Give a synthetic reader the very same formulas, omit all moves, and place the two unmarked additions at the start of their physical rows via `insert after 0`, consistent with [the formula-only brief](../../../config/formula_reader.md). The corrected mark matcher gives only **22/24** agreements, two missing and two extra. Restoring the two source rows alone gives 24/24. This concerns unnumbered writing. The [earlier fix to numbered marks](../47-formula-marks/README.md) should stand.

## Can the mathematics detect a misplaced line?

**Left column.** The last example on [118](../../../transcription/de/p118.md) compares `P = (X)X` with `Q = (X)(Y)(X & Y)`. The next leaf proves each direction. First P gives A, then by substitution A & B, then by generalisation Q. Conversely Q gives A & B, which gives A. Below the inference stroke stands Q → A. The continuation → P closes the proof. This also suggests why the long stroke above .09 is a rule in the derivation. Counting it as a bar over the conclusion in the key costs three normalised symbols including scope braces.

I supplied the left column membership and tested every order of its seven recovered formulas. [Templates fixed after seeing the page](left-plan.md) · [Code](proof51.py) · [Enumeration](proof.json)

* 474 of 5,040 orders have some consecutive `U → V, V → W, U → W`.
* 24 have the reverse proof with its continuation, 120 have the forward substitution and generalisation. The applied order has neither and lacks even the three-line chain.
* **Two** contain both proofs as complete blocks. They exchange the two blocks. Requiring the direction named first on 118 to come first gives the collator's sequence. That final convention is extra evidence. Logic allows either block first.

**Right column.** The other two residuals are the [known conjunctions](../../../notes/transcription_doubts.md) in .11 and .14. I see a hooked, crossed mark in both, distinct from the open V shapes in .13. The target `(X)(Ex)X(x) → (X)(x)X(x)` in .08 and .15 cannot adjudicate them. Over any nonempty domain the empty predicate falsifies the antecedent. All four pairs of readings give a true final implication in all 30 assignments of A on domains of size one through four with full predicate quantification.

Read back from *bzw* on .14. Write R for `(X)(x)X(x)`. The preceding line `(x)(¬A(x) ∨ A(x)) ∨ R` rewrites to `(Ex)(A(x) & ¬A(x)) → R` by quantifier negation and implication. Replacing & by ∨ in .14 breaks equivalence in all 30 assignments. The repeated middle term needed for *Kettenschluss* then also picks & on .11. This suggests a useful test of a reader. Hide one connective, then both copies. Supply the target only, then add the local derivation. Score the two linked copies together.

## A small audit for the next run

At certainty 60, [address counts](destinations.json) on the published 92 pages of 1927 find **12 distinct pages** with one or more of these conditions.

| Condition | Instances | Pages |
|---|---:|---:|
| Destination shared by two or more moves or new additions | 8 | 5 |
| Insert anchored in a moved span, including before word one | 11 | 8 |
| `new` row differs from destination row | 2 | 2 |

None of the four `new` entries targets row zero there. These are opportunities for conflict. They need not be mistakes. [The counter](destinations51.py) reads operation types, certainty and address fields from the released packet lists. It joins the ten early entries by photograph name and checks exactly one edit file per published photograph. It does not evaluate manuscript wording, use any benchmark key or inspect 1934.

**Recommendation.** Before rendering, show the collator the proposed order for just the flagged groups with source row, column and destination. Ask explicitly whether an addition follows a moved word or stays with the ink. Assign an ordered group ID and validate it as a unit. Preserve the physical row separately when known. [The brief](../../../config/collation.md) also permits `new` for writing outside any frame, so globally copying the edit row would be unsafe. For a first check on 119, compare the seven-row trace above against the actual run file, then rescore the two readers at physical locations before inspecting wording. For the next transfer run, count affected groups before any relabelling.

## Reproduce

Run here with the repository's Python dependencies. The unmodified project functions were reviewed on [1078668](https://github.com/JUrban/gb1/commit/1078668). Use this study's commit for the historical controls if the application logic changes.

```sh
set -eu
work=$(mktemp -d)
for part in columns proof destinations
do
    python -B "${part}51.py" > "$work/$part.json"
    cmp "$part.json" "$work/$part.json"
done
python -B -m unittest -q
```

For an aggregate on another completed run, give `destinations51.py` one explicit `edits.tsv` path per selected page. For private visual checks reuse [the crop helper](../50-substitution/strips50.py) with `RANGES={119:[(7,7),(9,15)]}`. The unusually tall frame 7 includes the two columns. The second crop contains both disputed connectives.
