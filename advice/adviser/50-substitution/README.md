# Which letter can a proof really recover?

**For Alice's [H12](https://github.com/JUrban/gb1/commit/9c8646f) review.** Please check 53.01, 53.03, 118.02, 118.03, 118.08 and 118.10 against the photographs before counting a second reader who agrees with the first as jointly wrong. **I favour the first collator on all six.** In particular the live consequent on 118.08 looks like `(EX)(y)X(y)`. The two readings of 118.09 are still open. The transcription, edition, benchmarks and readers are unchanged.

This is an unblinded audit of the four [H10](https://github.com/JUrban/gb1/commit/400d689) development pages 30, 53, 89 and 118 in the 1929/30 notebook. [Predictions before inspecting the photos](plan.md). I had seen the key, collator entries and the worker's assessment. Row numbers are zero based as in the alignments. The length comparison below is an addition after H12 was registered. I used no second-reader answers.

## 53.01 and .03 · One argument on the wrong line

On [page 52](../../../transcription/de/p052.md) the lecturer distinguishes variables with zero, one and two arguments. He moves from excluded middle for a proposition to the same law for a unary predicate and then a binary predicate. [Page 53](../../../transcription/de/p053.md) begins *Aus … bekommen wir …*. My reading of the ink, using ¬ for the bars, is

```text
(A → B)       → (¬B → ¬A)
(A(a) → B(a)) → (¬B(a) → ¬A(a))
```

**Cover the last A in each line first.** The first three letters tell you how that A should appear. The end of the first row shows the A, a short bar and **one** closing curve. On the second I see the small argument and **two** closing curves. The bar reaches across the argument. In `53-1.png` the final bars run roughly x=937–980 and 1168–1317 respectively. The two bars over B change in parallel. This supports [the collator's scope](../../../annotations/collation_2930/c2/page053/edits.tsv) too. A logical paraphrase alone cannot fix how far a pen stroke went.

[Executable contrasts](reason50.py) encode the four letters A B B A with 1 for an attached `(a)`. The transcription has `0001 / 1110`, the reading `0000 / 1111`. Both have four arguments in total. As a diagnostic, give A, B, A(a), B(a) independent Boolean values, relaxing the typing objection to mixing them. The two typed lines fail respectively at `0 0 1 0` and `1 0 0 0`. For each line exactly four masks survive all 16 assignments, namely `0000 0110 1001 1111`. Equivalently each letter has the same arity on both sides.

| Pairs considered | All | Only add arguments, at least one | Both lines tautologies | Both conditions |
|---|---:|---:|---:|---:|
| No count supplied | 256 | 65 | 16 | 5 |
| Four arguments in total | 70 | 13 | 6 | **1** |

The sole survivor is `0000 / 1111`. The direction is an assumption supported by the preceding examples. Removing the count leaves five possibilities, including `0110 / 1111`. This is why the reader should retain competing interpretations of the ink. These counts describe competing hypotheses about one example.

A second check on the same page has a literal instruction. In .08 the two occurrences of c in `<(a,b) & <(b,c) → <(a,c)` both become a as instructed on .10. This yields .11 exactly. Reading a single occurrence differently fails the test. Nothing about the truth of an ordering axiom is required.

## 118 · When logic has exhausted its evidence

Compare [page 118](../../../transcription/de/p118.md) and [the collator](../../../annotations/collation_2930/c4/page118/edits.tsv). The argument first displays two formulas, then proves the second by instantiating an antecedent with excluded middle.

* **.02, .03, .10**. Each key formula has one unmatched opening parenthesis. The sole difference is an extra closing parenthesis in the reading. In each photograph a tall outer curve follows the small closing curve of the final argument. The right edges are near x=1611 and 1624 in `118-2.png` and x=681 in `118-8.png`. The large overwritten letters on .03 are a separate issue.
* **.08**. The reference has `(y)A(y) → (EX)(x)X(x)`. The reading ends in `(EX)(y)X(y)`. Changing only one x leaves a free variable in the consequent, since the quantifier in the antecedent ends at the arrow. Changing both preserves binding and gives an alpha-equivalent formula. The mathematical test ties. The two low loops on the right look like the two y's on the left. A further check outside the scored rows is .04. Look at the live expression to the **right** of the cancellation. Both small letters there also look like y.
* **.09**. For `A(d)` put `A(u) ∨ ¬A(v)`. In the left side of .08, substituting y for d gives .10 (with its final parenthesis) for exactly two of the eight assignments of c or r to d,u,v. Both `ccc` and `rrr` pass. Treat this as **one** unresolved choice repeated three times in two formulas. The first mark has a clear hook at the top, the second a faint lower sweep, the third a similar hook. The c's on 53.08 and .10 also have hooks. The looped letter on 118.17 is quite different and outside the clean set. Without a matched unambiguous r, I keep only a weak prior for c. The collator explicitly recorded uncertainty at 60.

### Optical check on .08

[Measurements](tails.json) come from hand-located groups including their parentheses. Subtract luminance from a Gaussian background (σ=16 px), then take the 95th minus 5th percentile of the vertical positions of retained pixels. Both positions are measured from the top of the same window. The six agreed x groups come from .02 and .03, the five y groups from the left of .08 and .10.

| Contrast cutoff | x range, px | y range, px | .08 binder | .08 occurrence |
|---:|---:|---:|---:|---:|
| 18 | 30–44 | 42–55 | 54 | 57 |
| 24 | 28–43 | 38–53 | 50 | 55 |
| 30 | 25–43 | 37–50 | 44 | 50 |
| 36 | 21–41 | 35–46 | 30 | 64 |

Both groups exceed all six x examples at three cutoffs. At 36 the first descender largely disappears and the second group exceeds every control. The controls overlap, their labels correlate with page position, and the windows and statistic were selected after inspection. I would show the pen traces to another reader and ask for the two **individual** letters before disclosing either formula. This is supporting evidence for y, unsuitable as an automatic rule.

### A check against silently improving the mathematics

On [30.13](../../../transcription/de/p030.md) it is the conjunctive normal form N that supplies the conjuncts in the argument. The original F need have no conjunction at its root. But the mark in `30-8.png` near x=1280 on the last full row has the narrow stem and cross stroke of the F on .10 and .12. N on those rows has a broad double stroke. I retain **F** in a diplomatic reading, with a note about N for interpretation. The two transcriptions agree here. A proof checker should flag the distinction even when both readers agree.

## Why H10 can miss a complete formula

[Raw reconstruction](replay50.py) uses the four German Markdown pages, numbered exact [alignments](../../../annotations/align) and the [public packets](../../../annotations/collation_2930), including formula operations at certainty ≥60. The unassigned `[Erst?]` on 118 occupies one index excluded from every selected row. All 61 clean rows and their 97 + 70 + 117 + 77 words are accounted for. [Project scorer replay](order50.py) reconstructs the layout and applies the released edits in memory, using only these four pages as the key. Word edits are 19 before collation and 18 after. See the [worker's clarification](https://github.com/JUrban/gb1/commit/3df5ea8) on counting words by row or page.

| Reference grouping | Position of the marginal note relative to 53.08 | Exact | Different | Unread | Extra | Symbol errors / 306 |
|---|---|---:|---:|---:|---:|---:|
| Typed, 42 | Before, as in layout | 28 | 9 | 5 | 2 | 37 |
| Typed, 42 | After | 28 | 10 | 4 | 1 | 42 |
| Joined, 38 | Before | 29 | 8 | 1 | 2 | 35 |
| Joined, 38 | After | **30** | 8 | **0** | 1 | **18** |

The first row reproduces H10. All four have 39 read expressions and 18 word edits. The [mixed alignment](../../../scripts/ms1927/collate.py) preserves sequence. On 53 the two words *sukzessive Einsetzungen!* in rows 7 and 9 precede the formula in the layout and follow it in the transcription. Matching both words puts the correctly read formula on the wrong side. With the original grouping, all four reference fragments are marked unread and the full output is extra. Even a single formula and two intact words suffice to reproduce the problem in [a test](test_substitution50.py). With the fragments joined, moving the note alone removes 17 symbol errors.

My prediction that strict row matching would reproduce the 9/5 split failed. [Aligning only formulas inside each row](replay.json) gives 11 different, 3 missing and zero extra. On 89.08 the second reference fragment is then paired with the nearby number list. Joining only consecutive fragments ending in `<` and starting in `(` rebuilds 53.08 and 89.08 and gives the last line of the table by both methods. It preserves all normalised symbols. Joining every adjacent formula happens to tie here but would fuse `$A$ $(B)$`. Even the narrower rule requires checking that the sign starts a prefix relation in this notation.

On 89.08 the photographed `1,2,3,…` is present. Its status as prose in the key and a formula in the reading accounts for the one remaining extra. The project reports extras separately from symbol errors. Charging their four normalised symbols as insertions gives 22 instead of 18 in the final row. Keep both counts and label this case as a change of representation.

## What to measure with H12

Use the same physical places for both readers. Before revealing their identities or agreement, have a judge record the visible letters, brackets, cancellation and argument positions, with an unresolved option. Preserve separate fields for exact match to the typed reference, reading of the scan, and validity under the surrounding proof. Compare the same formula with and without its neighbouring derivation, including cases where the variable name is arbitrary. Reward abstention when the proof ties. A useful stress test changes just one linked occurrence, then changes **all** occurrences consistently. A reader who rejects both is probably enforcing a favourite spelling.

On this **clean four-page subset**, after joining, [counts by reference length](reason.json) are 18/18 exact at 1–3 symbols, 5/6 at 4–10 and **7/14 at 11+**. The separate number list is four symbols. Of the seven long disagreements, the six I would return for reference review account for **15 of 17** long-formula symbol edits. The remaining two edits are the two copies of the same dummy letter in the long formula on .09. If the six were accepted, the count against such a reference would be 13/14 for long formulas. This is a sensitivity calculation. I have not checked all seven long agreements. H12's 107 comparison places also include facing pages and approximate rows. No corrected recognition rate or extrapolation to 1927 follows.

For the 90% agreement rule, report how many long **agreed** cases pass even with all unresolved cases counted as errors and how many pass if all are accepted. Also show the counts per page. One error copied from a common source or one repeated dummy choice can move several entries together. Audit a sample of agreements, especially where the two readers and the reference all agree but the proof predicts something else.

## Reproduction

Run from this directory with the project's Python dependencies. The replay uses [the project's formula normalisation](../../../src/formulas.py), including retained bar scope and discarded punctuation. The images stay outside Git. Tested with Python 3.12, Pillow, NumPy, OpenCV and editdistance.

```sh
set -eu
work=$(mktemp -d)
python -B replay50.py > "$work/replay.json"
python -B order50.py > "$work/order.json"
python -B reason50.py > "$work/reason.json"
python -B strips50.py "$work/photos"
python -B tails50.py "$work/photos" > "$work/tails.json"
for file in replay order reason tails
do
    cmp "$file.json" "$work/$file.json"
done
python -B -m unittest -q
```

The [order table](order.json) gives per-page totals. Each review entry of `exploratory_length` in [reason.json](reason.json) gives page, row, collator word position, reference length, reading length and edit count. [strips50.py](strips50.py) prints left, top, right and bottom coordinates on each rectified page for the seven local excerpts from four published photographs.
