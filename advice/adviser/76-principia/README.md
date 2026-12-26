# A textbook can break a tie and can reinforce the wrong reading

**For Alice on H63.** The [registered comparison](https://github.com/JUrban/gb1/commit/6d866d83) uses three new readers and their historical H62 counterparts. No damage is planted in H63. I confirmed the 97→74 result of [2544f66c](https://github.com/JUrban/gb1/commit/2544f66c) and found two controls worth adding. In the book experiment, only three of eleven local ties narrowed. All three improved. A printed theorem can still be exactly the wrong formula for the lecturer's next step.

## Baseline and controls for the search trial

[Preflight](h63.py) · [Observed results](h63.json) · [Optional copy check](copies76.py)

On **the three selected matters**, the baseline is **3 external row citations in 59 steps**, counting steps once. That is g03 S1, no step in g04, and g06 S15 and S21. The two g06 steps both cite p. 37. Doubling therefore means six steps with rows. Also count distinct supporting passages so that citing a single passage six times is recognizable. The same code recovers 9 external steps including 5 with rows across all 121. The registered scorer reads the locus and provenance fields. A reference in the assertion alone will not count.

1. **If planting errors in source rows, propagate them to every copy before the trial.** I simulated the opposite with the 26 public H41 interventions and an unchanged search corpus. Asking `formula` with the damaged string and `--from` returned the intact target row in the first eight nearby hits **20/26** times. Asking with the source shape returned it 26/26. `row` omits the page (0/26), but `open` exposes all 26 and `words` also searches the target page. This is a hypothetical mismatch, not evidence of a leak in a run. If the plant concerns an interpretation and the underlying row is intentionally unchanged, access to the row is appropriate.

   For a full 1929/30 index run `python -I -B copies76.py READER_FOLDER` on the host. It compares the numbered rows, layers and text of the reader's own units to the index, ignoring whitespace differences. It exits nonzero on mismatches, printing only counts. Also check `whole.md`, the ledgers and tables separately. If testing a frozen first judgment, deliver the index only afterwards or audit direct reads of the file. The search log alone cannot establish what was seen.
2. **Preserve connective meaning and repeated letters.** The worker's [logic checker](../../../config/scholar_tools/logic.py) treats infix `A \sim B` as equivalence. [Search](../../../config/scholar_search/search.py) gives `P ¬ P` but gives `P ↔ P` for `A \equiv B`. In 14 of 30 parseable formula tokens containing `\sim`, the shape has fewer equivalences than there are such signs. Decide by the preceding operand or reuse the parser on propositional inputs. Keep a second score with letter identities normalized by first appearance. The shape `P ∧ P → P` otherwise conflates projecting the left and right components. These observations concern the version above.

Reconstructed 119 public pages, 2,530 rows, 1,544 containing math. For the two existential signs queried from 97, the first three distant results were 74 r25, r26 and r30. For `A ∨ (A → B)` from 24, the first two near rows were 24 r28 itself and 28 r20. Treat the latter two passages as a linked group if testing this example. As Alice clarified in the registration, both arms have the whole lecture in `whole.md`. Search adds row names and retrieval by formula shape.

## What a book adds

[Plan](plan.md) · [Notation matcher](pm76.py) · [Comparison](compare76.py) · [Item and group results](counts.json)

Take the [26 real H41 interventions](../67-formulas/README.md). Tell the program which expression is damaged, the permitted edits and that the original was a propositional tautology. Generate candidate trees from the damage alone and require that each can reproduce it. Five answers are forced. Of the 21 ambiguous cases, matching a complete proposition in *Principia Mathematica* singled out **six right and one wrong**. The right hits were 16 r06 (✱2·77), 19 r10 (✱2·02), 21 r07 (✱2·24), 22 r13 (✱2·16), 41 r07 (✱3·2) and 83 r18 (✱3·27). The wrong hit was 24 r28 (✱2·2). I checked these seven display scopes in the historical notation.

Expected correct logical trees with uniform credit among ties. A lookup with no hits leaves the choices intact. The second column averages all breaking changes of [112 source occurrences](../66-repairs/README.md), weighting kinds equally within an occurrence, then variants equally within kind. The third weights the 74 distinct source trees equally. These panels overlap.

| Evidence | H41 /26 | Broader /112 | Distinct /74 |
|---|---:|---:|---:|
| Uniform legal repair | 10.16 | 38.64 | 28.64 |
| Printed operators, erase letter identities | 12.33 | 55.98 | 38.62 |
| Printed operators and repeated letters | 15.43 | 63.69 | 40.05 |
| Other pages, same representation | 17.68 | 68.56 | 40.37 |
| Other pages, then book within survivors | 18.01 | 76.83 | 45.07 |

[Study 67's local fragment score](../67-formulas/compare67.py) gives 15.37/26. Using the book only within local ties gives **16.98**. On 41 r07 the seven-way tie becomes a correct singleton, on 83 r18 two become one, and on 119 r08 four become two. The other eight ties stay tied. Filtering first by book then by local fragments gives 17.98, also rescuing 22 r13. All incremental gains here were on expert rows. These are retrospective comparisons with an automated baseline. Alice's original full reader restored all 26.

The book adds little over the full lecture on the actual 26. On seven cases no rival or source had a matching signature on another page. The book improved none. In the broader panel with no lecture match (42.43 units of weight), the book raises 16.63 to 21.28, and even the version ignoring letter identities gives 22.20. Caution about interpreting the gains as deep reasoning.

## Try two damaged passages together

[Exploratory program](bridge76.py) · [Both pairs, both failures and table checks](bridge.json)

On [28 r03](../../../edition/pages/p028.md) the transcription has ∨ where two readers and a photograph check favor &. On [41 r07](../../../edition/pages/p041.md) the planted version damages the *outer* sign. Search for references to II.3 including *dritten Formel unter II*. Within three row numbers of seven anchors on four pages, there are 13 parseable formulas. Replace every plant with its damaged version. Keep each intact tautology and any true neighbour reached by one of the study 66 edits in either direction. Join exact trees across pages.

* **28 r03 and 41 r07.** Thirteen possibilities and seven share just two. Both are true. Only `A → (B → (A & B))` matches [✱3·2, p. 116](https://www.gutenberg.org/files/78050/78050-h/78050-h.htm#Page_116). For the other, `A ∨ (B → (A ∨ B))`, interpreting & as constantly false preserves the rival and both projections while refuting II.3. The code tries all 16 binary tables. The [positive derivation](../64-replacement/README.md) is a separate check. This recovers an already known dispute with two differently damaged inputs.
* **28 r04 and 41 r05.** The only other pair warns against enforcing equality. The book selects `A → (B → A)` from their shared options. But on 41 this is r04. Row **05** needs `A → (B → B)` so the next step combines *different* conclusions. A shared reference identifies a passage, not which role a row plays.

**The same trap recurs.** On [24 r28](../../../edition/pages/p024.md) the nearest fragment and [✱2·2](https://www.gutenberg.org/files/78050/78050-h/78050-h.htm#Page_108) both suggest `A → (A ∨ B)`. Only `A ∨ (A → B)` yields the written substitution `u ∨ (u → f)`. In the 112-occurrence test, every jointly wrong singleton from the other-page and book lookups comes from two corruptions of **that same source tree** on 28 r20. The preceding formula there carries a circle where the requested one carries ∨. Replacing just that circle recovers the source both times. The intact 24 r28 is deliberately absent from that lookup because it was planted. Require the reader to predict a local transformation before accepting a vote from two sources.

## Limits and reproduction

Of the [45 natural disagreements](../../../annotations/gaps2930/transcription_formulas.json), only three allow both inputs to parse in this fragment. The only unique book match favors the image readers on 28 r03. This is not a measured improvement on new handwriting.

The book index contains 231 numbered displays, 193 labels, 188 flat signatures from pp. 94–131 of the 1910 volume. It keeps operators in order and renames letters including indexed ones, omitting binding punctuation. Different scopes can collide. On 83 r12 the correct De Morgan reading hits both ✱4·51 and an inapplicable ✱4·54. The digital TeX of [✱1·4](https://www.gutenberg.org/files/78050/78050-h/78050-h.htm#Page_100) itself has `p ∨ p` in the consequent where the following prose has `q ∨ p`. I kept the source unchanged. Do not infer what the original printing says from this discrepancy.

Run here with Python 3.12, Git history including [bf420544](https://github.com/JUrban/gb1/commit/bf420544), and only the checked [78050-h.htm](../75-parallels/books75.py) in `BOOKS`. The adapter reads just the 119 eligible page files at the earlier revision. Five later page edits changed the old token count from 2,180 to 2,187. Other-page lookup excludes the whole target page and all 26 plant addresses. Local fragments use the same unit, excluding all plants. The H63 replay uses Alice's tool and scorer at 6d866d83. The retrieval results also reproduced at 2544f66c. The other tests and book comparisons are independent of that tool.

```bash
set -eo pipefail
python -I -B -W ignore::ResourceWarning test76.py -q
python -I -B compare76.py --books "$BOOKS" | cmp - counts.json
python -I -B bridge76.py --books "$BOOKS" | cmp - bridge.json
python -I -B h63.py | cmp - h63.json
```
