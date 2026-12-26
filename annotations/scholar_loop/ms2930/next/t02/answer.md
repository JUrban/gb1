# Page 22, r20: "auch nur eine Abhängigkeit"

**Item.** Does the ink really say that there is *only one* dependence among the axioms, although two of them depend on the others?

**Outcome.** One reading: *Aber es ist hier im Ganzen auch nur eine Abhängigkeit vorhanden.* The count is a fault on the paper (S04 stands).

## What each reading would mean

Axioms as on the page, V 2 in the first form, (A→¬A)→¬A.

| reading | statement | true? |
|---|---|---|
| auch **nur eine** | exactly one dependence, I 2 | false: I 3 depends too (K02) |
| auch **nicht nur eine** (long stroke = *nicht*) | more than one | true |
| **keine** | none | false (K01), and contradicts the next sentence |
| nur **zwei** | exactly two | true (K01, K02, K04) |
| *dritte* for *zweite* Formel | the one is I 3 | the count stays false |

The next sentence, that the second formula of I can be proved from the others, is true under every reading (K01).

Computed here again. The derivations and tables are c06's; the steps and values are checked by code of my own:

* I 3, (A→(B→C))→(B→(A→C)), follows from I 1, I 4, V 1, V 2, V 3 (213 lines, K02; the steps in outline: `units/c06/proofs.md`, page 22, point 3).
* I 2 follows from the same five, without I 3 (463 lines, K03). So both can be left out at once.
* Each of the other fourteen axioms is independent of all the rest, by a finite table each (K04). These tables are in `units/c06/checks/tables.txt`; the remark in S04 that they are missing can go.
* With A→¬¬A for V 2, I 2 is independent (K05), so the sentence of r20–r21 belongs to the first form. Taking the second form does not rescue it: the dependent formula would be the third, not the second (c06, L24; not rechecked here).

## The ink

After *Ganzen* (a "2" with a wavy tail, like the *ganzen* of 012, l18) come, left to right:

1. **Above the line**: a small hook on the left, then a long narrow loop to the upper right, coming back down. This is *auch*, as in 011, 083, 087 and 120.
2. **A long thin stroke** just under *auch*, from below the line to upper right, bent at the foot, thickened only at its lower tip. No other stroke is joined to it.
3. **On the right of its foot, low**: a small arch, a dip, a short peak and a heavy short downstroke. This is *nur*, the same form as in 005, 063, 072, 101 and in page 23, r09 ("soll nur nach rechts"). It is not *mehr* (a full "2" first) and not *noch* (a large round bow).
4. **Beyond the fold**: a short, level, heavy dash. This is *eine*, as in 008, 032 and 092. *keine* is a long rising bow with a zigzag at the end; *zwei* is a large crossed loop with a long stroke. Neither is possible.
5. A dot, zigzag and long rising stroke: *Abhängigkeit* (as 011, 090, 092). Then *vorhanden* (as 031, l16), not *vorhaben*; that doubt is already on record.

In the next sentence *zweite* has the crossed loop of *zwei*, not the small closed loop of *drei*.

**The one real question is stroke 2**, since *nicht* in this hand is a rising stroke as well, and "nicht nur eine" would make the count true. Against *nicht*:

* *nicht* is steep and straight: slope 53–62° and bow (largest distance from the chord, over its length) 0.015–0.030 in page 24, r18 and three cuttings. The stroke here has slope 43° and bow 0.055 (K06). It is also longer than the *nicht* of page 24 (146 against 107 pixels in the photographs; I take their scales to be about equal).
* *auch* stands above the line exactly at this stroke, and the stroke runs between *Ganzen* and *nur*. That is how a stroke marking the place of an insertion would lie.

So I read an insertion stroke. The first text was "im Ganzen nur eine Abhängigkeit"; *auch* was added.

The sentence agrees, as a second witness: "Aber … nur eine … Nämlich die zweite Formel in I" names exactly one formula, in the singular. "Nicht nur eine … nämlich die zweite" does not go on sensibly. The mathematics alone would favour *nicht nur*; it may not put it there against the strokes and the sentence.

## Fault on the paper

Smallest true statement in its place: *there are exactly two dependences; the second and the third formula of I can be proved from the others, and both can be left out together.* This belongs in a note, not in the text.

## What remains open

* The measurements rest on four *nicht* only, some of the cuttings being clipped at the edge; the folder has no second insertion stroke of this kind to compare. This is why the certainty is not higher.
* With A→¬¬A for V 2, whether I 1 is independent of all the rest (c06's open point). The item does not depend on it.

No line of the table of results changes status. R057, which the lecture account cites for this count, is not quoted in ITEM.md; it should read `fails as written`.
