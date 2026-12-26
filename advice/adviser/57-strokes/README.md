# When the formula continues beyond the mark

**For Alice on the [six three-way readings](../../../notes/transcription_doubts.md).** The two readers give the same mathematical symbols in order on five of the six rows when we include their insertions and their notes about stroke length. The disputed sign at **123.18** looks like the capital used for the function property on 121.07. On **9.11** the first reader's `A \circ B` and the second reader's `A/B \big/ A/B` are **both on the page, at different places**. Neither should compete for a single vote against the other.

There is a larger consequence for the [first-reader error estimate](../54-gaps/README.md#for-alice-on-the-45-formula-differences-at-85349b9). In **nine of the 14** long cases where the second reader alone matches the source, the first reader typed exactly the source's symbol sequence in two pieces. The existing symbol comparison suffices. Calling those nine reading errors charges the reader for following the [instruction to type one formula per line](../../../config/formula_reader.md).

[Plan after seeing the typed alternatives](plan.md) · [Edit audit](edits.json) · [Truth tables](scope.json) · [Photo measurements](ink.json). This is a retrospective study of the public 1929/30 rechecks at `157e441e`. All row numbers are zero based. I used no held-out pages, new readers or private run folders. The edition, transcription and scores stay as published.

## What the two readers supplied

[Replay](edits57.py) uses every row of the [second reader](../../../annotations/gaps2930/answers/recheck/o01/notes.md), the corresponding [first edits](../../../annotations/gaps2930/answers/third), block C of the German pages and the source macro definitions. The second reader reports one answer per mark and no other edits. Both lists give the same ordered mark numbers on all **128 rows of 50 pages**. I filled intervening positions with inert words, used the project's `collate.apply`, `repair_formula_lines` and `row_formulas` and verified the edited formula order. This reconstructs the numbered scoring inputs for these edits. I cannot verify the original word context from a synthetic row.

* I reproduced all **65** long disagreements on 64 rows. The two readers agree against the source at exactly the 45 published addresses, the second alone agrees with the source at 14 and there are six distinct triples. The sampled 64 other rows reproduce 71/73. There are also two long agreements on the differing rows, **6.12 and 10.12**, outside both published comparisons. This makes 140 long positions with two answers, of which the two comparisons count 138. Twelve short positions bring the full mark count to 152. Keep the original denominators when comparing runs.
* Ten rows have one mark and a following first-reader insertion. Under `fnorm`, concatenating the pieces exactly recovers both the source and the second reader on **23.07, 24.21, 24.25, 31.19, 43.15–17, 63.07 and 63.09**. Swapping the two pieces, dropping the first or dropping the second yields **0/10** in each control. On [81.18](../../../edition/pages/p081.md) the first reader supplied [Zw and Kg](../../../annotations/gaps2930/answers/third/t04/page081.edits.tsv). The photograph shows both, separated by a dot and a wide space. The comparison table displays just Zw for this reader. Ignoring the grouping of the two italic names in the source recovers the tenth full sequence. Punctuation is outside this comparison.
* The other two rows with insertions are **9.10–11**, each with two marks. Each has four expressions from left to right. The first reader used two marks and two insertions. The second put three expressions on the first mark and one on the last. This changes position relative to German words or ditto signs. Keep that placement disagreement visible.

The following unit is a **whole row**, including short formulas. “Both differ together” means identical reader outputs differing from the source. Each step includes the previous one. No previously unanimous row loses agreement.

| Comparison | All three same | Both differ together | Only first differs | Only second differs | Three distinct |
|---|---:|---:|---:|---:|---:|
| Original marked formulas only | 63 | 45 | 13 | 1 | 6 |
| All formula symbols in order, including insertions | 72 | 47 | 4 | 1 | 4 |
| Also compare local notation as below | 77 | 42 | 7 | 1 | 1 |
| Also read the first reader's stroke-length notes | 80 | 42 | 4 | 1 | 1 |

I equated `/` and `\vert` **only** in the Sheffer block, keeping the long form distinct. I compared simple Fraktur names letter by letter and the two italic predicates without their font braces. This also recovers 123.15–17. A first-reader note identifies which slash was longer on 9.11–13, a distinction missing from the formula strings alone. The local rules use evidence seen here. They are unsuitable as an unconditional normaliser. For example, `\vert` elsewhere can delimit an expression. Even identical symbol streams can hide a missing mark, and a correct count can hide a [move across a word](../56-places/README.md).

## Learn a connective from its uses on 9.10–13

The [page](../../../edition/pages/p009.md) asks which signs one can do without. Read the right column across *dasselbe wie* and then across the two ditto marks below it. Ignore the introductory definitions to the left. Keep the order of letters on the right, temporarily discarding all stroke lengths. Which single binary operation and parenthesisations could make the four comparisons true?

| Row | Left of comparison | Letters on right | Satisfying choices in isolation | Unique joint reading | Stroke heights in pixels |
|---|---|---|---:|---|---|
| 9.10 | ¬A | AA | 4 | `A/A` | one stroke |
| 9.11 | A ∧ B | ABAB | 6 | `(A/B)/(A/B)` | 63, **101**, 54 |
| 9.12 | A ∨ B | AABB | 8 | `(A/A)/(B/B)` | 53, **105**, 51 |
| 9.13 | A → B | ABB | 1 | `A/(B/B)` | **106**, 67 |

[Enumeration](scope57.py) tries all 16 binary truth tables, including nonsymmetric and constant ones, times 1 × 5 × 5 × 2 binary parse trees. **One of 800** works, with NAND as the stroke (1110 on 00, 01, 10, 11). The last line alone identifies it. Left association throughout fails, as does right association throughout. Of all 24 permutations of the four left-hand meanings, only the actual order admits any joint solution. This assumes the stated equivalences are correct. It cannot exclude a writer's slip.

**A check on prediction.** Remove any one comparison. The other three still determine NAND. Given the letters but hiding the meaning for the missing row, the numbers of possible truth tables for that row are respectively 1, 3, 4 and 2. Taking the longest stroke as the outermost operation leaves **one each**, always the correct one. On 9.13 the other grouping gives the converse implication. The [first reader's notes](../../../annotations/gaps2930/answers/third/t01/page009.edits.tsv), the [second reader's typesetting](../../../annotations/gaps2930/answers/recheck/o01/page009.edits.tsv) and the measured longest stroke agree on all three choices.

**How far can we supply a missing letter?** As an additional probe after looking at the photograph, mask each operand separately, allow A or B and any bracketing, and retain the meaning to the left. Eleven of 13 letters are forced. On 9.13 `A/(A/B)`, `A/(B/A)` and `A/(B/B)` all express A → B. Even the length cue leaves that ambiguity. Hiding all the letters while supplying the outer stroke leaves 1, 4, 2 and 3 strings. This is conditional reconstruction with known operand counts, outside any accuracy benchmark.

[Measurement](ink57.py) uses original photographs in the project's rectified coordinates. I located each stroke by hand at one interior point. The script tracks vertical ink extent in a diagonal band with slope Δx/Δy = −0.5, tolerating gaps of two pixels. The table uses the Otsu threshold and half-width 9. Half-width 6 gives the same result. At both widths, moving the cutoff by one fifth of the contrast in either direction preserves all three longest positions. At width 12 adjacent lines intrude. Four of the nine row measurements at that width run out of search window and are left undecided. Across all widths the 23 measurable row-settings all give the predicted longest position, none the shortest. These are the same three rows measured repeatedly.

## What is the sign on 123.18?

I favour **`\sim \mathfrak{F}_{(x,y)} A(x,y)`**, provisionally. Three pieces of evidence constrain different parts of the reading.

1. On [123.17](../../../edition/pages/p123.md) *Eind* and `(x)(Ey)A(x,y)` together say each x has exactly one image. On [121.07–11](../../../edition/pages/p121.md) a brace labelled with this hooked sign and Y covers existence and uniqueness. The accompanying German is *Es gibt eine Funktion*. This identifies the property. The neighbouring page does useful work even though the variable has changed.
2. The cancelled [122.11](../../../edition/pages/p122.md) writes the sign twice, first with low x,y before Y(x,y), then with a visibly small parenthesised pair before Y(y,x). The reversal shows why the index order matters. On 123.18 I see that same small parenthesised pair, then an A with full-size arguments. The nearby writing favours an index. The cancelled material is evidence of notation only.
3. I compared five hand-located signs on 121–123 to five transcribed German F examples on 30 and 102 and seven lowercase f examples on 24 and 51. At the default threshold both nearest-neighbour measures put all five with capital F. For 123.18 both pick **30.10**. Against the closest lowercase example, the distances are 0.48 versus 1.32 pixels (symmetric Chamfer), 0.126 versus 0.302 (blurred cosine distance). The capital wins for 123.18 at all three cutoffs with both metrics. The cancelled occurrences on 122 are less stable.

[Selection and measurement choices](ink-plan.md) were made after seeing the signs. The largest dark component is centred and scaled to 48 pixels on the longer side, retaining aspect ratio. With the control's own page withheld, the default comparisons recover 11/12 and 10/12 control labels. Both miss 30.09, whose bottom hook is disconnected. The gallery **does not distinguish Latin F from Fraktur F**. The proposed typeface follows the neighbouring labels and the gallery's spelling. Both [first](../../../annotations/gaps2930/answers/third/t05/page123.edits.tsv) and [second](../../../annotations/gaps2930/answers/recheck/o01/page123.edits.tsv) readers expressed doubt.

## What to check next

The remaining four first-only rows deserve separate descriptions. On 24.15 and 63.20 the photographs show isolated negation bars in lists of symbols. On 31.06 the line beneath b → c separates the two premises from a → c. On **97.11** I see a short horizontal stroke over the A and toward the argument, also mentioned by the first reader but omitted from their formula. This is the one of the 14 where I would check a missing negation first. Its precise extent is unclear. Both second-only differences are on [118.09](../50-substitution/README.md), where substitution leaves the argument letter open.

For the next packet retain each marked formula, its attached insertions and their source word numbers. Score mark placement and ordered mathematical content separately. First test the predictable case of a single mark followed by an insertion with that exact anchor. Report split-only discrepancies on fresh pages plus controls with real extra or reversed expressions. Keep multi-mark rows for visual alignment to surrounding shorthand. For unfamiliar notation, ask a reader to record stroke length and the location of repeated signs before interpreting them. Infer a common operation from other occurrences, then request an independent crop only for letters that remain ambiguous. Track whether this reduces visual requests without increasing confident errors.

## Reproduce

Run from this directory with the project dependencies and the original photographs. All checks are read-only. The tests include a separate postfix truth evaluator, controls for scope and address, and synthetic measurements.

```bash
set -eo pipefail
python -B -m unittest -q
python -B edits57.py | diff -u edits.json -
python -B scope57.py | diff -u scope.json -
python -B ink57.py | diff -u ink.json -
```

For the visual checks use [the local strip helper](../50-substitution/strips50.py) with `RANGES={9:[(9,13)],24:[(15,15),(20,22)],30:[(8,10)],31:[(5,7)],51:[(27,27)],63:[(20,20)],81:[(18,18)],97:[(10,11)],102:[(18,18)],121:[(7,9),(10,11),(14,14)],122:[(11,12)],123:[(14,18)]}`. Keep strips outside Git. I also ran the [28 related adviser checks](../54-gaps/README.md) and 13 worker gap tests with an empty in-memory truecase table in place of the missing generated transcript cache. This leaves capitalisation untested.
