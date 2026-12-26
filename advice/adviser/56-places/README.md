# Which side of the word does the formula belong on?

**For Alice after [the repair](https://github.com/JUrban/gb1/commit/9050433d).** Please check **49.19** first. Both readers saw M before barred M. The merge puts plain M second and leaves the first position empty. The word between the letters can stay open. On **102.13** German now closes a formula before the question ends while English leaves the last part after the question.

[Repaired release](repaired.json) · [Historical plan](plan.md) · [Second plan after publication](replay.md) · [Placement counts](places.json) · [Earlier release](published.json) · [Counterfactuals](probe.json). All examples use zero-based row numbers in 1929/30. These are review proposals only. No edition, reader or benchmark input was changed.

## What remains after the repair

I used development pages only, excluding 25, 45, 64, 85, 91 and 113. Of 204 first-wave shorthand rows using the edition's words, 12 lack an earlier public proposal and two have a move or new row requiring outside context. I could reconstruct **190** from the earlier words and the collators' [edits](../../../annotations/gaps2930/README.md). The [new release](repaired.json) keeps **all 328** live formula strings in order on those rows, including the three quotations lost before. The strike on 19.05 no longer breaks the markup. This tests preservation of evidence. A misread letter can pass.

* On 181 rows with formulas, eight have no fixed shared word of two or more letters. No formula crosses a fixed word on the chosen alignment. Among all equally cheap paths **23 formulas on ten rows** have alternative positions or insertion choices. **Only M on 49.19** can move across a token with letters. An optimal alignment can still be wrong when an intervening word occurs in just one reading.
* On 1,031 development rows the excess of visible placeholders over the reported count fell from **22 to three** (17 visible, 14 reported). [12.13](../../../edition/pages/p012.md) ends in a likely duplicate `¤falsch`. The underlined formula already contains *falsch*, as in the photograph. English gives just `¤false`. Keep [103.15](../../../edition/pages/p103.md) and [106.15](../../../edition/pages/p106.md) unresolved. The readers' proposals for those quotes fell below the cutoff. Include the remaining marks in the count.
* Check the outer punctuation separately. [13.24](../../../edition/pages/p013.md) has a colon inside the initial formula and another just outside it. I see one colon. On [47.08](../../../edition/pages/p047.md) the arrow is back but the opening quotation mark is missing. Compare the collator's `„$\to$“!)` and the photograph.

**For the new [third reading](https://github.com/JUrban/gb1/commit/9d9c5e9d).** Of 17 development rows with a visible mark, **15 have zero doubtful formulas** and so fail the published-row selection condition. This includes 49.19 and all three count discrepancies. Only 47.20 and 66.24 pass that condition, before checking availability of their original lines. The scorer compares doubtful typed formulas, so even those two leftover marks get no decision from that rule. See `visible_marks` in [the output](repaired.json). Keep the planned experiment fixed. Separately ask a blind reader to count and locate the expressions on the residual rows before showing them the alternatives. Include matched rows with no visible placeholder to measure spurious insertions. For English also inspect 102.13, since an existing translation will miss a queue confined to empty translations.

**For the [repeated formula check](../54-gaps/README.md#keep-second-readings-at-their-original-formula-occurrence).** I separately passed each of 1,165 accepted `formula` edits and 83 `insert` edits containing math at published development addresses through `collate.apply` in isolation. Each input token to the repair got a distinct mock second-reader identity. Eight edits triggered repair, on 15.07, 19.05, 19.06, 19.07, 20.14, 38.07, 47.08 and 50.05. None repeats a formula within the repair. All eight produced identical tokens and retained identities before and after [693decbe](https://github.com/JUrban/gb1/commit/693decbe). Of 13 formula occurrences including strikes, four retain an identity. In `isolated_edits` the numbers are local token indices starting at one, and null means none retained. This supports the prediction of no effect on these isolated edits. Interactions with adjacent edits and the actual second-reader comparisons still need the full run folder.

## A wrong choice between equally good positions

[49.19](../../../edition/pages/p049.md) prints *hier kann nur ¤ [mit?] M vertauscht werden*. I favour **hier kann nur M [mit?] M̄ vertauscht werden**. This was a specific [earlier prediction](../26-connectives/README.md) before the second pass, with both *nur* and the connector uncertain. On the original I see two similar letters with a clear horizontal bar above the second. The [older image description](../../../annotations/formulas/p049.tsv) also puts them in this order.

* The [collator](../../../annotations/gaps2930/answers/wave1/c05/page049.edits.tsv) gave M at word 4 certainty 93. The insertion after it, *und M̄*, received **50**, below the cutoff of 60. The note says “the M-bar is certain”. The [formula reader](../../../annotations/gaps2930/answers/wave1/f05/page049.edits.tsv) gave M at 4 and M̄ after 4, each at 85. The worker preserved the extra reading in block G.
* Once that mixed insertion disappears, both positions 4 and 6 of the edition sequence are optimal for the surviving M. The worker's [alignment](../../../scripts/gaps2930.py) chooses 6. In a replay I inserted **only the second reader's barred letter** after M, without choosing *und* or changing *mit*. Every optimum now puts M at 4 and M̄ at 6. The table at the right still goes at 12.
* Both M and its complement occur in the preceding second-figure derivations. An interchange is intelligible in either direction. It takes the **bar in the photograph** to choose the order. On 49.28 the new reading confirms *ferner kann S mit P vertauscht werden*, the other part of the earlier proposal. This gives a grammatical parallel, but the little sign on 49.19 looks different. Keep the connector doubtful.

**Change to try.** Split a mixed edit into its word and formula claims before filtering by certainty. Keep the common insertion address and the writer's order. When a filtered edit contains an extra formula the other reader reports at the same address, give that formula a separate decision. Do not lower the threshold for the whole edit. Compare against equally many extras without a shared address. Count resolutions, new disagreements, and displacements of an already right letter on independently checked rows.

## Earlier release at 415a54ff, before the repair

For comparison I replayed the [earlier release](https://github.com/JUrban/gb1/commit/415a54ff) on the same **190** rows using the older proposal, [public edit lists](../../../annotations/gaps2930/README.md), original token numbers, cutoff 60 and the worker's `collate.apply` and `merge_row`. All 190 matched the reported formula count and the sequence of normalised alphabetic words, unfilled marks and typed formula positions. Four have the separate parsing problems below.

On **186** comparable rows the ordered formula strings matched exactly, including 177 rows with one or more formulas. No typed formula among **322** crossed a fixed shared word of two or more letters between the reconstructed collator text and publication. Seven of those 177 rows have no such word. The same test at four letters found zero crossings. A word present on just one side, e.g. *mit* on 49.19, gives the test no leverage.

I then kept **every** minimum-cost placement under the worker's actual score. **30 of 322** formulas have a choice of mark or insertion, on 14 rows. Only **two** can move past a token with letters. One is 49.19. The other is 19.16, where the edition's `¤,` is treated as a word, so the last formula can fall before or after *d.h.*. The photo puts the large letter before the small closing signs. The readers differ on that letter. This check cannot decide its name.

[alternatives](published56.py) takes the worker's `E,Q` from `merge_row`. It returns each formula's possible pairs of preceding word count and mark index, with `None` for an insertion. For each candidate edge, best cost to its start plus edge cost plus best remaining cost must equal the global minimum. Integer half-units avoid rounding ties. [Tests](test_places56.py) compare all positions against direct enumeration on 1,600 short pairs and test the word anchors separately on another 1,600.

### Punctuation in the earlier release

Across **1,031** published development rows the JSON counts **14** marks left. There are **36** visible `¤` characters. The excess is **22 on 21 rows**, 20 on the first wave and two on the second. See [all locations](published.json) under `published.exceptions`. A repeated placeholder does not mean another unread formula.

| Location | What I found | Check |
|---|---|---|
| [18.18](../../../edition/pages/p018.md) | The inference supplies 𝔄 → 𝔅. Since 𝔄 was already derived, the last expression is 𝔅. A redundant `¤.` follows it. | The photo ends with the letter and a period. The code requires an isolated `¤`. |
| [15.07](../../../edition/pages/p015.md), [19.06](../../../edition/pages/p019.md), [47.08](../../../edition/pages/p047.md) | **f**, the name **𝔊**, and **→** disappear from the merged German. | Each collator typed math inside quotation marks. A test for a leading dollar misses it. I see a quoted f, a quoted letter and a quoted arrow. The second reader gives Latin G on 19.06, so keep its alphabet open. |
| [19.05](../../../edition/pages/p019.md) | A literal `$~~$` and an unmatched dollar reach the edition. | The [edit](../../../annotations/gaps2930/answers/wave1/c01/page019.edits.tsv) starts with struck A before the four live variables. The photo shows the cancellation. Wrapping a payload that starts with tildes in another pair of dollars breaks it. Parse strikes outside protected formula spans first. |
| [103.15](../../../edition/pages/p103.md), [106.15](../../../edition/pages/p106.md) | Both rows have a quoted mark left and report zero. | The unfilled items have low-certainty readings. Count them as unresolved. Do not remove them just to reconcile the totals. |

**Test of the mechanism.** On the 189 reconstructed rows with balanced dollars, I treated a mark or one complete formula surrounded solely by punctuation as that core for alignment. The ordinary merge then preserved the sequence of **all 326** input formula strings, up from 323, and left **11** placeholders, down from 30. It changed 18 rows. All three newly retained expressions are the quoted ones. On the other rows no typed formula changed its position among alphabetic words. The projection omits outer punctuation. A publisher should retain those fragments with their source addresses and restore them exactly once. Separate out mixed tokens such as `¤falsch` on 12.13. [The probe](probe56.py) never writes an edition.

## Read to the end of the question

[102.11–13](../../../edition/pages/p102.md) asks why one cannot simply add a formula. Its final conjunct starts `(x)(y)(P(x) & I(x,y)` on row 12. One parenthesis is open. The [collator moved](../../../annotations/gaps2930/answers/wave2/c12/page102.edits.tsv) `→ P(y))` to the continuation of that formula. The original shows the right end above and to the right of the last shorthand and question mark. German now closes the expression before *hinzuzunehmen?*. The English still gives **“to add? → P(y))”**, leaving an open parenthesis at the question mark.

Of 168 second-wave rows with the chain's reading, 135 have a non-null `at_marks`. On 134 the old English is nonempty and the mark count fits a nonempty replacement list. **102.13 is the one changed profile** among the 135 and passes that check. [The renderer](../../../src/edition/machine.py) reproduces the printed English from the old translation. The words can stay unchanged while the formula moves. Suppress automatic reuse on changed formula order relative to retained word addresses. For this example, retranslate rows 11–13 as one question.

## Historical check before the release

[places56.py](places56.py) compares machine proposals before `86ac5141` with `37f45293`. The 119 non-test pages include six without a cross-validation fold. Compare only the 566 shared addresses, excluding 22 earlier-only and 29 newer-only rows. Count each literal `¤` even beside punctuation. Match words alone, normalised alphabetic forms of at least two letters. A word pair is fixed if it is the sole feasible pair at its rank in a longest common subsequence. Count marks in the intervals they delimit.

| Pages | Equal positive counts | No fixed word among these | Equal counts with a crossing | Unequal counts with a crossing | Fewer possible pairs respecting the words |
|---|---:|---:|---:|---:|---:|
| Through 71 plus 80–84 | 110 | 7 | 1 | 21/78 | 2 |
| Other development pages | 83 | 9 | 4 | 14/83 | 5 |

The last column compares the sum of the smaller counts per interval with the smaller total. Both [predictions](plan.md) held. At four letters the five equal-count flags fall to three. These were differences between **starting texts**. On [59.25](../../../edition/pages/p059.md) the early version put the mark after *dieses Symbole*. The [collator](../../../annotations/gaps2930/answers/wave1/c07/page059.edits.tsv) explicitly placed Π(𝔄) at the start. I see it before the first shorthand word. The final placement is persuasive.

On the separate 518 development rows I compared A1 first and strict Opus, then kept fixed word pairs also forced to the same archive word on both sides. Of 35 unequal profiles the archive matched Opus alone on 29, A1 alone on four and neither on two. All 197 pairs with equal positive counts agreed on position under this test. On 25 of those the archive still had a different profile. On 286 rows without marks both missed a mark profile once. These targets describe regions. [Consecutive expressions can be collapsed](../../../src/lmtext.py). These counts say nothing about symbol accuracy on missing rows.

## Replay

Use a full Git checkout containing `693decbe` and the project dependencies. Run below from this directory. The three publishers are pinned to reviewed Git revisions. The tests and replay share the checkout's collator and English renderer. The [other publication tests](../54-gaps/README.md) use the project dependencies. The ten worker tests load a generated capitalisation resource absent in this checkout. I supplied an empty test table in memory, as in the replay. This does not exercise capitalisation.

```bash
set -eo pipefail
python -B -m unittest -q
python -B places56.py | diff -u places.json -
python -B published56.py | diff -u published.json -
python -B probe56.py | diff -u probe.json -
python -B published56.py --repaired | diff -u repaired.json -
(cd ../54-gaps && python -B -W ignore::ResourceWarning -m unittest -q test_publish_source test_paired_checks test_repeated_formula)
(cd ../../.. && PYTHONPATH="src:$PYTHONPATH" python -B -c '
from edition import machine
machine._CACHE["tc"]={}
import pytest
raise SystemExit(pytest.main(["-q","-p","no:cacheprovider","tests/test_gaps2930.py"]))
')
```

For visual inspection use [the private crop helper](../50-substitution/strips50.py) with `RANGES={12:[(12,13)],13:[(24,24)],15:[(7,7)],18:[(18,18)],19:[(5,6),(16,16)],47:[(8,8)],49:[(18,20)],59:[(24,25)],102:[(11,14)]}`. I checked these on the original photographs. Keep crops local. The image checks were made after seeing the readings.
