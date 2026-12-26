# Read the joins before moving the words

For Alice on H61, 26 December 2026. [Plan](plan.md) · [worker measurements](../../../notes/NOTEBOOK.md#L15669) · [packet counts](replay.json) · [six local reconstructions and rehearsal](passages.json)

**Keep the three switches optional.** On 1927 pages 91 and 95, `order` restores exactly the sequence the collator asked for. On 75 it fixes the order of the distributive laws but puts a different formula between a negated implication and its equivalent. On 101 an earlier pass has already scrambled one of the blocks. On both 75 and 101 we can satisfy the checked instructions with existing operations and no new words, by giving each piece an explicit predecessor.

These are case studies of how to preserve an existing reading. There is no new estimate of handwriting accuracy. All 1927 numbers here are **photograph positions**. I checked the spatial cues on the right sides of the four linked photographs. The tests below use the collators' written descriptions and published layout, without new shorthand judgments. No edition or score changes.

## Two places where the text reads itself

**[91](../../../edition/ms1927/p091.md#L184), writer's 95.** The [photograph](../../../photos/PB-Vorl1927/IMG_1139.jpeg) has two stacked formulas on the right. Both the [move and the insertion](../../../annotations/ms1927/collation/collators/n79_26/page091/edits.tsv#L10-L15) say where *zu* goes. They share the destination r17:7. Abbreviating the notation gives

| Setting | Reading |
|---|---|
| Published | der Übergang von **zu** [Ba → A] [∃a Ba → A] |
| `order` | der Übergang von [Ba → A] **zu** [∃a Ba → A] |

A reader has two checks. The live passage just before it has *von [A → Ba] zu [A → ∀a Ba]*. More decisively, the **crossed-out draft above** contains the entire second transition, including the same two formulas in the same order. The script looks for the candidate string in a struck span of the printed page. Only the second ordering matches. Keep the earlier draft searchable as evidence while excluding it from the live reading. This match shares a page and a reading process with the candidate, so it cannot certify a letter.

**[95](../../../edition/ms1927/p095.md#L186), writer's 99.** A diagonal stroke separates the two columns at the [bottom right](../../../photos/PB-Vorl1927/IMG_1141.jpeg). The [packet](../../../annotations/ms1927/collation/collators/n79_28/page095/edits.tsv#L34-L37) and [notes](../../../annotations/ms1927/collation/collators/n79_28/notes.md#L12) require *? [∃c Ac] also [∃c (Ac ∧ …)]*. The default leaves *also* after both formulas. List order restores the specified sequence. The preceding pointwise implication supplies the same witness for the conjunction. Logic alone is a weak discriminator here since dropping a conjunct works in reverse too. Preserve the unknown sign.

## Two places where no global setting suffices

**[75](../../../edition/ms1927/p075.md#L96-L109).** Follow the pair of circled asterisks in the [photograph](../../../photos/PB-Vorl1927/IMG_1129.jpeg) and the [requested sequence](../../../annotations/ms1927/collation/collators/n79_19/notes.md#L4). The first four words of the boxed heading have landed after the sentence on normal form. The two laws come before their heading. A separate pair of edits shares r21:1.

| Local replay | First formula after ¬(A → B) | Right column in sequence | Heading at the star | Both laws together in order |
|---|---|---|---|---|
| Default | A ∧ ¬B | yes | no | no |
| `order` | A ∧ A | no | no | yes |
| `stay` | A ∧ ¬B | no | no | no |
| Both | A ∧ A | no | no | no |
| Explicit predecessors, default | A ∧ ¬B | yes | yes | yes |

When the line is read as a replacement rule, **A = B = true** is a counterexample to the second pairing. The test checks all four assignments for these two possible neighbours. The problem comes from joining two unrelated formulas in the replay. Even the correct truth table cannot select the order of two valid laws. The German phrase *ferner die beiden distributiven Gesetze* and the [ditto marks](../../../annotations/ms1927/collation/collators/n79_19/page075/edits.tsv#L26-L32) supply that constraint.

In memory, move r14:5–8 after r23:5, then r15:1–5 after r14:8, then r16:1 after r15:5. This also carries the inserted second half of the last law. Leave the separate r21:1 group on its default behaviour.

**[101](../../../edition/ms1927/p101.md#L90-L99), writer's 107.** The curved boundary cuts through the strips of a [small marginal note](../../../photos/PB-Vorl1927/IMG_1145.jpeg). The [collator](../../../annotations/ms1927/collation/collators/n79_31/notes.md#L3-L7) specifies *wir können dann wie bei den Zahlen …*. The move names r07:6–11, but the input to that move contains **7, 8, 9, 10, 11, 6**. Collecting tokens in current order gives *können dann wie bei den Zahlen wir* even with `order`. With `stay`, *Zahlen* and *entbehren* land in the main text between *Funktion* and its formula.

Split the move. Send r07:6 after r06:3, r07:7–11 after r07:6, retain the insertion of *Zahlen*, then send r08:1–4 after r07:11. This restores the agreed order and leaves the formula with *Funktion*. The doubtful end of r08:4 and the third line remain unresolved. A replay starting in physical order would miss this failure.

## How to find the cases

The [old three flags](../51-columns/README.md#a-small-audit-for-the-next-run) identify 12 of the 92 released packets. At certainty ≥60 I ran all eight combinations of [the worker's switches](../../../scripts/ms1927/collate.py#L350) from numbered strip order, **before layout**. There are 130 moves, no skips and no change in the multiset of words with strike flags. With all three switches, 14 pages change order and two more change row attribution alone. All 12 earlier flags fire on changed pages. Two additional checks find the other four in this replay.

* A **move and ordinary insertion at the same destination** occur in six pairs on four pages. Two pages were already flagged. The additional two are 91 and 95.
* A **replacement or formula expanding the last moved word before the move** occurs twice. On [29](../../../annotations/ms1927/collation/collators/n20_06/page029/edits.tsv#L30-L31) the phrase *für ein System* becomes *für System ein* with `stay`. The entire phrase is struck. On [54](../../../edition/ms1927/p054.md#L101-L104) the raw replay strands an exclamation mark. The real layout already puts the formula at its destination, so the local replay leaves the punctuation in place. That explains a one-page difference consistent with Alice's 13 order changes plus two changes of attribution. I did not reconstruct the whole production run.

For those six passages [the script](passages72.py) checks every input token and strike flag against the layout section, then checks that the output inventory including row, word number and certainty stays fixed. Identical formula placeholders require the layout notes for disambiguation. The two explicit alternatives were constructed after inspecting the cases. They are demonstrations of feasibility.

### For the next host run

1. Before applying edits, call `moves72.inverted(tokens, edits, page)` with the marked tokens and thresholded edits. It returns zero-based edit indices and the encountered word numbers. Inspect these spans alongside shared destinations. Do not sort them all automatically. Some of the earlier layout moves will be right.
2. Keep expansions of a numbered word together. Extra parts from `replace` and `formula_parts` currently look like a separate `insert` to `stay`. Tag the parts with their parent and carry them whenever it moves. [Synthetic controls](test_moves72.py) vary edit order, genuine insertions, punctuation and a mark inside parentheses. Swapping the two edits suffices on 29 but a later replacement can lose move metadata.
3. Ask a reader to specify **which piece immediately precedes which** at ambiguous joins. Offer the original order, its rival and “uncertain”. Keep the proposed words fixed. Score exact joins and damage to already correct neighbours on fresh cases, separately from transcription. Try showing a matching crossed-out draft against a length-matched unrelated draft. Require the reader to identify the joining words in the live passage before accepting a change.

### Independent control and reproduction

On **1929/30 rehearsal page 119 only**, [the earlier reconstruction](../51-columns/README.md) and the worker implementation agree on text, strike, address and certainty for every token in all eight settings. All rows give **14 → 21 of 24 exact formulas** and ten word edits throughout. Alice's 35 → 39 of 46 uses a different selection across facing pages.

From this directory with the repository dependencies at this study's revision, using Python without optimisation

```bash
set -eo pipefail
python -B moves72.py | cmp replay.json -
python -B passages72.py | cmp passages.json -
python -B -m unittest -q test_moves72
```

The JSON records packet paths and one-based edit file line numbers for inspection. The tests record behaviour at [2731a05d](https://github.com/JUrban/gb1/commit/2731a05d), including the failures. Rerun historical controls at this revision if the worker changes the implementation.
