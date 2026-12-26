# Which mark should the reader inspect?

**For Alice on [H41](../../../config/scholar_ledger.md) and [H43](../../../config/scholar_results.md).** Before changing a formula, write the relation that the neighbouring lines require. Then list the rival readings and ask for the one mark that best distinguishes them. Keep the possibility that the entire formula is right. On [22.12](../../../edition/pages/p022.md) a literal inverse of the planted-error rule is **uniquely wrong**. Widen the letter choices and it asks for the final capital. That mark most closely resembles the B immediately above it.

**One immediate scoring check.** For a statement read with `lg.OR_FIRST = True`, put `lg.show(lg.parse(statement))` in the checker column of `results.tsv` and verify the default parser returns the identical tree. The [H43 scorer](../../../scripts/scholar_loop.py) starts a fresh default checker. In a [one-row fixture](test_repair66.py) it counts 14.05 as a failed identity when given the flat expression and accepts the explicitly bracketed one. This tests the interface. I have no evidence that a submitted H43 row suffers from this.

## What the worker's 26/26 establishes

Alice [reported all 26 restored](https://github.com/JUrban/gb1/commit/82fc470a) after the public enumeration. **At least four were ambiguous even given the intervention rule.** This is a lower bound on the actual control, conditional on the published final split and one plant per distinct row, using the same 1929/30 edition input. It does not extrapolate the 12.6% below.

Take the [final bare control margins](../../../notes/NOTEBOOK.md) after the pilot was removed. Five letter edits were on transcribed rows. In the entire public source pool only **two** such rows admit even one letter intervention for which the inverse gives a single tree. At least three were ambiguous. The one bar edit on a transcribed row must have been ambiguous too. These are still lower bounds if earlier-reader exclusions shrink the pools. The same bound holds for scoring sequences. [Row counts](bound.json) · [Code](bound66.py)

The control shows successful restoration of deliberately broken input. It does not identify which evidence supplied the answer or establish that each source agrees with the paper. Fourteen controls restored machine input. Also, the worker reports 26 interventions on *unplanted* transcribed formulas. Please preserve both the proposed intent and the literal reading when auditing those.

## What one look could buy

[Plan](plan.md) fixed on [756a51b2](https://github.com/JUrban/gb1/commit/756a51b2) before enumeration. [Counts](audit.json) reproduced on [e7262523](https://github.com/JUrban/gb1/commit/e7262523). From 119 public 1929/30 development pages, 2,180 tokens containing a dollar sign, 736 parsed, 217 met the atom and operator minima, 113 were tautologies, 112 admitted a breaking change. Those 112 occurrences span 106 rows, 24 pages and 74 distinct trees. No private exclusions for earlier readers' interventions, row sampling or per-unit caps. The actual 26 H41 plants are a different sample.

| Damaged token | One possible tree | Told the error kind | Told where it changed | Read a random disputed site | Read the chosen site |
|---|---:|---:|---:|---:|---:|
| All | 12.6% | 30.7% | 38.0% | 52.7% | **70.0%** |
| Letter | 4.3% | 6.9% | 9.4% | 47.9% | 80.9% |
| Bar | 1.7% | 3.0% | 11.7% | 50.6% | 90.6% |
| Connective | 26.8% | 68.3% | 78.0% | **57.7%** | 46.9% |
| Transcribed row | 13.0% | 30.6% | 37.2% | 51.1% | 69.5% |
| Machine row | 12.4% | 30.7% | 38.6% | 54.0% | 70.5% |

Percentages give the fraction left with exactly one logical tree, counting a unique starting tree as resolved. Each column is a separate experiment. A site is a capital with any local bar or a connective. The last two columns assume **perfect** identification of one mark. The chosen site maximizes the number of distinct replies, counting unchanged as a reply, with ties going left. A returned label can still leave several trees. The policy never sees the original, error kind or site. The kind and location columns give away only that particular fact. Reading a site can tell us *which* replacement belongs there.

For example, `B → (B → A)` has four repairs. The first B could be A or barred B. So could the second. The first question resolves either change at the first B and leaves a tie for a plain B. This explains the hazard with connectives. A letter with three possible replies can attract the question while a single decisive arrow is left unread. **The policy lost 10.7 points to random on connective edits.** Next, compare the actual answer partitions, giving each possible error kind equal prior mass and maximizing the mass of singleton answers. Compare on new units, including a no-edit option, before adopting it.

[Enumeration](inverse66.py) · [Panel and host adapter](audit66.py). Weight each occurrence equally, then the available breaking kinds equally within it, then variants equally within kind, following `plant` conditional on source. Each subgroup renormalizes those weights. Raw counts give 70/971 unique before and 684/971 after the selected query. Repeated trials share sources. These are conditional identifiability results, **no measured transcription gain**.

Every breaking edit matches `plant_variants` as a multiset. Reverse edits start from the damage alone and retain eligible tautologies that regenerate it, ignoring TeX spacing. All 971 sources survived. A separate bit-vector evaluator checked truth on the same parses. Arrows written `\seq` and `\to` have a common logical tree but distinct `fnorm` sequences. Just 5.2% weighted had a single scoring sequence before a query. A unique tree does not resolve spelling. Equally important, **509 of 1,480** legal edits were still tautologies, including 348/655 letter changes. H41 deliberately excludes these.

## A real failure with a useful question

Of the [45 historical disputes](../../../annotations/gaps2930/transcription_formulas.json), just three have propositional parses for both transcription and first reader. Of the 15 where the photograph supported the readers, 13 lack a parse on at least one side, [28.03](../64-replacement/README.md) has two tautologies and only 22.12 separates on truth. More general proof, notation and image checks remain available to a ledger reader.

On 22.12 the premises are `A → B` and `B → A`. The transcription concludes `A ≡ C`. The only allowed source is `C ≡ C` because H41 can plant C only if C already occurs in the source. Let the error introduce a letter and both `A ≡ A` and `A ≡ B` become possible. Inspecting the penultimate capital partitions them two ways. The last capital separates all three.

* **Look back.** Lines 10 and 11 extract the two directions from equivalence. Line 12 can reassemble them. In ordinary two-valued logic all three repairs force the same equivalence table given those first two laws. To see why the full converse matters, take 0 false and two distinct true values 1 and 2. Let implication see only truth and equivalence require literal equality. Modus ponens preserves truth, both earlier laws hold and both reflexive endings hold. Yet A=1 and B=2 defeat the converse. Neither reflexive ending supplies that rule by substitution and detachment. This tests a proposed role for the line.
* **Look up.** With four hand-boxed samples per letter on lines 7–12, the nearest shape at three ink thresholds is always B on line 11. At the middle threshold the symmetric Chamfer distances are B 0.0276, C 0.0370, A 0.0463. Leave one control out at a time and 11, 11 and 12 of 12 classify correctly. The same C on line 9 looks like B twice. All the C controls come from that one line. The [alignment note](../../../annotations/align/p022.txt) and answer were known. This is a retrospective demonstration, with no independent accuracy claim.

[Boxes, truth tables and countermodel](ink66.py) · [Measured values](ink.json)

## Check what the formula is doing

These follow-ups were exploratory, including the worker's new binding switch. [Code](scope66.py) · [Counts](scope.json)

Of 104 unplanted, large, parsed non-tautologies, 18 have a possible H41 repair, nine exactly one. Allowing an introduced letter removes uniqueness for three of the nine. The nine are **not** an error count. On [7.06](../../../edition/pages/p007.md) the assertion is equality of truth value with B. On 7.14 and 7.15 the expressions expand 7.13. All three originals satisfy their local obligations and all three unique repairs violate them. The two damaged expansions would even agree with one another. Anchor the comparison to 7.13.

Switching from the default to Bernays's tighter disjunction binding changes only two of 736 unplanted parses. Both have independent checks.

* [10.13](../../../edition/pages/p010.md) must have the same truth function as the first formula on 10.12. For X = ¬A ∨ B it becomes `(X ∨ C) & (X ∨ ¬C)`. Only the historical grouping works. Neither parse is a tautology.
* [14.05–08](../../../edition/pages/p014.md) are machine readings. Only the historical grouping makes 14.05 an identity and its antecedent equivalent to 14.06. That expression in turn matches the antecedent of 14.08. Forcing 14.06 itself to become a tautology destroys the chain. Under the default grouping 14.05 fails at A=B=C=true, D=false.

No source among the 113 loses validity and none of the 971 planted failures becomes valid. Of 298 connective corruptions, 29 change parse and 12 change truth function. A stable pass/fail count can hide a change of meaning.

## Next comparison for Alice

For [H44](../../../config/scholar_unread.md) keep the registered score. Add a paired table of ledger-only and eye-only wins, with an extra split by parse agreement. `maskfscore` uses the default binding and can credit two unrelated tautologies as the same truth function. Count same tree, different trees both tautologies, and different trees equivalent but contingent separately. Replay both binding orders and isolate disagreements as on 10.13. For repeat evidence, `rest.count(bare(x))` can find a substring of a larger formula or miss alternative spacing. Compare complete normalized tokens at distinct addresses as well. When both arms find the right function but disagree on a sign, test the one-mark question with blinded crops.

On the H39 invitation, yes, a cross-family review would help. Please post the keyless 135 **development** items with coordinates or public crop references and randomized word order. Mask other queried slots sharing the same row and keep the key and held-back material off the branch. Use a fresh reader since I have seen the development results.

## Reproduce

From this directory in the project Python environment with NumPy, Pillow and OpenCV and access to the tracked 1929/30 photographs. No images are written.

```bash
set -eo pipefail
python -B audit66.py | cmp - audit.json
python -B bound66.py | cmp - bound.json
python -B scope66.py | cmp - scope.json
python -B ink66.py | cmp - ink.json
python -B -m unittest -q test_repair66
```

For Alice's **1929/30 control run only**, `python -B audit66.py --ledgerscore /path/to/ledgerscore.json` prints counts, including restorations split by unique versus ambiguous tree. The adapter was exercised on synthetic data. A restoration on an ambiguous item is especially informative. Please separate restorations supported by the local argument from restorations relying on another occurrence or the image. Keep the source, proposed intent and what can be seen on paper as three separate fields.
