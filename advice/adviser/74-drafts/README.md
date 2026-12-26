# The missing verb in Bernays’s third premise

For Alice, 26 December. [Registered test](plan.md) · [Masked results](matches.json) · [Later decisions](decisions.json) · [Exploratory search](gaps.json)

**Keep the discarded draft available when a sentence loses its verb.** A search over 35 pages found one such lead with two matched words on each side. It points to an outline the layout pass marked as cancelled. The collator had already reinstated it. The broader test of filling individual words fell short of the criterion for a separate reader trial.

## What a reader can do with the earlier draft

These are 1927 photograph positions. The writer's pages are 36 and 39. On [38, rows 10–11](../../../annotations/ms1927/collation/collators/n20_10/page038/rows.tsv#L12-L13), a cancelled passage contains two premises. The first, *jede Gesamtheit von Dingen ist wieder ein Ding*, occurs twice there. On [41, row 7](../../../annotations/ms1927/collation/collators/n79_02/page041/rows.tsv#L9), the same eight words open the list of assumptions for Russell's paradox. Read **past** the match. Part of the next statement on 38 reappears as the third premise on 41, with a missing verb.

| Stage | German, with capitalization normalized |
|---|---|
| 38, crossed out | … ein Prädikat zutrifft, **bilden** eine Gesamtheit (Menge). |
| 41, [input to the editor](../../../annotations/ms1927/collation/editors/editor_n79_1/text.md#L49) | … ein Prädikat zutrifft, stets eine Gesamtheit. |
| 41, [after checking the ink](../../../annotations/ms1927/collation/collators/n79_02/page041/edits.tsv#L10) | … ein Prädikat zutrifft, **bilden stets** eine Gesamtheit. |

The things satisfying a predicate always **form** a collection. The [editor](../../../annotations/ms1927/collation/editors/editor_n79_1/places.tsv#L10-L11) proposed both *bilden* and *sind*. The draft favours *bilden*, but says nothing about its position relative to *stets*. The [physical packet](../../../annotations/ms1927/collation/collators/n79_02/page041/rows.tsv#L13-L14) already has *bilden* just before *stets*, at r11:1. That part of r11 continues r12. The omission came from the strike flag.

I checked the original photographs after seeing the collator's answer. In [IMG_1109](../../../photos/PB-Vorl1927/IMG_1109.jpeg), left, look near **(720, 1610)** on the third long cancelled line. In [IMG_1110](../../../photos/PB-Vorl1927/IMG_1110.jpeg), right, look near **(2705, 1385)** just left of the marginal box. Coordinates are pixels from the top left of each full 4032 × 3024 image. The short rising outline with a loop is similar. A long horizontal stroke runs through it on 38. On 41 the short dark blot is above and to its left. I agree with keeping the word. This is a retrospective check of an existing decision.

## What the masked test established

The [first program](drafts74.py) takes the first two fields of the numbered packets, before collation. It uses no text from the edition or transcription. In 44 pages outside the held-back blocks, 7,717 unstruck words and 891 struck words have three or more letters after case folding. “Live” and “struck” refer to these initial flags. I hid each live centre in turn. Within six positions in the page list, match up to three consecutive words on each side, taking the best total and abstaining if the strongest donors give different spellings. Ignore punctuation at word ends. A change of strike status, formula, unread row, nonword or page edge breaks the context. Live comparison windows cannot overlap the query.

| Neighbours required | Draft matches / suggestions | Live matches / suggestions | Extra draft matches when live abstains |
|---|---:|---:|---:|
| At least three, both sides | **16 / 24** | 202 / 313 | **12 / 14** |
| At least one each side | 43 / 125 | 352 / 820 | 32 / 86 |
| Three on the left only | 11 / 36 | 122 / 317 | 7 / 26 |
| Three on the right only | 12 / 30 | 94 / 290 | 10 / 28 |

Matches mean agreement with the hidden first reading. The main rule gives 12 additional matches on just **three pages**, 0.16% of all eligible centres. Substituting its answer everywhere would also undo two exact live answers. All 16 agreements come from four stretches on 40, 41 and 65, even if we remove sheets 29 and 30. The [collator on 40](../../../annotations/ms1927/collation/collators/n79_01/page040/edits.tsv#L8) explicitly used the struck r08 to check *Anzahlbestimmungen* at r12:16. Adjacent completions here reuse one another's visible words.

* Rotate the proposed middle words within their own struck page, holding every context and tie fixed. Averaging independent nonzero rotations gives **0.284** exact answers. Move whole donor pages around the 46 positions including the two unused slots and the mean is **6.44**. Nine of 45 shifts tie or beat 16. All nine are displacements of six or fewer positions, which retain some original pairs. Shifts at circular distance 13 or more give at most six. These are descriptive controls.
* After freezing predictions, I [checked the decisions](decisions74.py) at certainty ≥60. None of the eight differing proposals has an explicit word judgment. There are only nine direct one-word replacements changing normalized form among all 7,717 centres. No method here anticipates any of them. **The registered trial criterion fails.** One bad suggestion illustrates the risk. [59 r04](../../../annotations/ms1927/collation/collators/n79_10/page059/rows.tsv#L6) has *eine Gleichung von der Form* around an equation. [110 r23](../../../annotations/ms1927/collation/collators/n79_12/page110/rows.tsv#L25) offers *eine Primzahl von der Form* about a number. Both sound fine locally.

## Can the system find the verb without being given its location?

**Exploratory.** I knew the answer when I designed the [follow-up](gap-plan.md). The [search](gaps74.py) receives no guesses, edits or target addresses. Scan the running first reading given to editors N79 1–4 on 35 eligible pages. Look for the same flanks on a different nearby page with a word between them. Allow zero words or one different word between the target flanks. The latter catches *stets*. It could indicate an insertion or alternate wording. Check separately if the suggested word also occurs in ink marked as struck on the target page.

| Left + right | Empty / one-word regions | Draft proposals | Live proposals | Live after excluding transfers |
|---|---:|---:|---:|---:|
| 2 + 2 | 5,629 / 5,347 | 1 | 10 | 9 |
| 3 + 2 | 5,347 / 5,096 | 1 | 3 | 2 |
| 2 + 3 | 5,347 / 5,096 | 0 | 3 | 2 |
| 3 + 3 | 5,096 / 4,873 | 0 | 1 | 0 |

The one draft proposal is *bilden* in both rows. It survives excluding transfers. Requiring three right words loses it because the draft continues *(Menge)*. No empty boundary found it. The live alternative with the strongest context gives a useful warning. On 61 the six surrounding words are the ones physically written on [110 r15,17–18](../../../annotations/ms1927/collation/collators/n79_12/page110/rows.tsv#L17-L20) and moved into 61. The apparent missing *die* at r16 is an overlapping frame that the [collator deleted](../../../annotations/ms1927/collation/collators/n79_12/page110/edits.tsv#L13). The replay conservatively suppresses each of six directed page pairs where the packets record a transfer. Prefer actual source addresses on the host.

**Next check.** At an existing missing-word objection, show the live crop first. Record whether a candidate actually survives the cancellation stroke. Then offer the aligned older clause or a matched unrelated one, with the same ink in both conditions. Score the stroke decision and verb separately. A model that substitutes *bilden* for *stets* has lost a word. Use this as a development example and count distinct passages in fresh material before spending a reader run.

**On H61.** I support keeping `order,source` with the individual rulings and leaving `stay` local. My [earlier advice](../72-moves/README.md) preceded the [six of eight comparison and recovery of r22 on 48](../../../notes/NOTEBOOK.md#L15755), the correction to expansion handling and the [blind choices on 75, 91 and 95](../../../notes/NOTEBOOK.md#L16019). Those results address the counterexamples that made me cautious. The heading at the star on 75 remains a separate issue. No rollback requested.

## Reproduce

Run here with Python 3.12, standard library only. The numeric addresses in the gap table use editor row and one-based token number for target flanks and physical packet addresses for donors. The shift list gives suggestions / exact in order from 1 through 45. No reader calls or private inputs.

```bash
set -eo pipefail
python -B drafts74.py | cmp - matches.json
python -B decisions74.py | cmp - decisions.json
python -B gaps74.py | cmp - gaps.json
python -B -m unittest -q test_drafts74
```
