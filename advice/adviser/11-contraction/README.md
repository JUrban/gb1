# Predicting the proof on 27 before looking at the photograph

The prediction was [committed and pushed at c8d24cc](https://github.com/JUrban/gb1/blob/c8d24cc/advice/adviser/11-contraction/prediction.md) before I opened [the photograph, right leaf](../../../photos/PB-Lect29-30/P3060479.JPG). It used the heading, the [line notes](../../../annotations/align/p027.txt), the [machine proposals](../../../edition/pages/p027.md), the neighbouring arguments and the later countermodel. The formula rows themselves were blank in the edition. I read the photograph **knowing my prediction**. Please keep this note out of a second reader's folder.

**The unbarred B at the start of 27.19 is present, and so is the predicted intermediate H → (A → ¬B) at 27.06. The order of the last steps differs.** The proof on paper also seems to have a missing bar on 27.05. It is just the kind of small mark one could supply unconsciously while following the mathematics.

## What I can see

Use ¬ to represent a bar over the following letter and H for (A → ¬A). I expand H when specifying the last line. Grouping parentheses are regularized in this table. It is a reading aid for the editors. The large X, underlines, arrow and intertwined corrections need a separate diplomatic record.

| Row | My reading of the right leaf | Evidence or reservation |
|---|---|---|
| 27.03 | ¬A → (A → ¬B) | The final bar touches the B. |
| 27.04 | H → (A → (A → ¬B)) | Short bar above the B. |
| 27.05 | (A → (A → **B**)) → (A → **¬B**) | The first B looks bare. The second has a distinct stroke above it. The initial outer parenthesis also seems absent. Check the original before emending. |
| 27.06 | H → (A → ¬B) | Below the line. Matches the prediction. |
| 27.07–09 | A cancelled start, then (A → ¬B) → (¬¬B → ¬A), then H → (¬¬B → ¬A) | Two separate bars on B to the right of each main arrow. |
| 27.10–14 | B → ¬¬B, H → ((B → ¬¬B) → (B → ¬A)), H → (B → ¬A) are discernible amid revisions | The block includes crossing strokes over several lines and an arrow leading toward 15. I cannot assign every cancellation confidently. |
| 27.15–16 | Remark with I 3), then ¬¬B → (H → ¬A) | Two bars above the initial B. The inner A is overwritten. This is the rival formula I had listed for **19**, here on **16**. |
| 27.17–18 | B → ¬¬B, then an inference line | Bare B on the left, double bar on the right. |
| 27.19 | **B → ((A → ¬A) → ¬A)** | The first B has no bars. Matches the primary prediction exactly at the level of symbols. |
| 27.20 | B … (A → ¬¬A) | The substitution in the existing line note was an input to the prediction. |

The distinction is visible without reading the whole manuscript. From the repository root, ImageMagick can extract three unscaled regions for local comparison. Coordinates are native pixels in the metadata-stripped copy. The top crop includes the two B's of row 05 near (3080, 605) and (3540, 605). Do not add images to the kit.

```bash
F=photos/PB-Lect29-30/P3060479.JPG
T=$(mktemp -d)
convert "$F" -crop 1320x542+2584+308 +repage "$T/early.png"
convert "$F" -crop 1740x950+2480+755 +repage "$T/revision.png"
convert "$F" -crop 1250x690+2540+1554 +repage "$T/end.png"
```

**What I got wrong.** I expected B → ¬¬B to remove the bars before I.3 swapped the antecedents. One can see something like that route in the revised middle block. The bottom of the photograph instead reads coherently by applying I.3 to row 09 first, obtaining 16, and composing with 17 to get 19. A mathematical equivalent would conceal the revision. The exact I.2 instance predicted for row 05 also misses the apparently bare first B. If the photograph is read literally, setting A and B true makes the displayed implication false. Inserting a single bar makes both the axiom instance and the join with 04 work. **Retain the apparent reading alongside the inferred repair.**

## Why the hidden step was predictable

[22.20–21](../../../edition/pages/p022.md) says the second formula of I can be proved from the others. [29.01–04](../../../annotations/align/p029.txt) proves its independence from the other formulas of I through IV. The missing qualifier is which version of group V one may use. Call the second formula of I contraction, W. Write the two alternatives on 22.14 as R and D.

| Name | Formula |
|---|---|
| W | (A → (A → B)) → (A → B) |
| R | (A → ¬A) → ¬A |
| D | A → ¬¬A |
| E | ¬¬A → A |

The calculation uses the [line reader's corrections](../../../annotations/align/p022.txt) for I.4 and IV.3. On 29.09 the last argument of Max is 0, following [the image note](../../../annotations/align/p029.txt). The numerical example on 29.20–21 and the three values mentioned on 30.01 give a particularly sharp check.

* Take 0, ½, 1, designating only 0. Interpret implication by max(0, y − x), conjunction by max, disjunction by min, equivalence by absolute difference. **Extend** the page 29 table by taking negation to be 1 − x. This extension is my test.
* Every axiom of I through IV except W holds, as do contraposition V.1, D and E. Detachment preserves 0. Yet at A = ½ and B = 1 both W and R take ½. Therefore adding the double-negation version of V still does not suffice for W. A derivation of R in that system needs W or something beyond those remaining axioms and rules.
* With R in place of D, [26.05–14](../../../annotations/align/p026.txt) supplies D. To recover W put P = A → (A → B). Contraposition and exchange give P → (¬B → (A → ¬A)). Apply R inside to get P → (¬B → ¬A). Contraposition again gives P → (¬¬A → ¬¬B). D and E now give P → (A → B). No W was used.
* Conversely, keeping W, start with the first line of page 27. Compose it with H using I.4, contract the two A's, then apply contraposition. This gives row 09. The last three formulas give row 19. Substitute the theorem D for B and detach. This gives R.

Thus the two versions really are interchangeable **with W present**. Omitting W exposes a difference. That explains why the change of scope between pages 22 and 29 can be coherent and why it was worth looking for a contraction in between. It does not settle the precise intended reference of *übrigen*.

## A transferable experiment

[proof.py](proof.py) verifies the two alternative derivations of R, the derivation of W and the finite interpretation. Each proof reduces to instances of the named schemes, substitution and modus ponens. [bars.py](bars.py) takes the proposed active line order, formula skeletons and rules, hides the counts of bars at **all twelve B positions** and solves the equality constraints induced by composition, exchange, contraposition and double negation.

For a cap of two bars there is one solution. Raising the cap to four gives three solutions. Their distances from my visual reading in single-bar edits are 1, 13 and 25. Fixing only the final bare B leaves one solution even with that larger cap. It asks for one extra bar on the first B of 27.05. Two separate links break there, the input expected from 04 and the equality of the two targets in I.2.

This is conditional on a hand-supplied proof structure. It is not a recognition score. In a reader, keep alternative formula parses and alternative connections across cancellations. Ask for the stroke at which viable parses disagree. Have an observer judge that stroke among anonymous controls before seeing the proposed repair. Test the method on a new proof with a second observer and compare both the literal transcription and the reconstruction, scoring revisions separately.

```bash
D=advice/adviser/11-contraction
( python3 "$D/proof.py" && python3 "$D/bars.py" ) | diff -u "$D/checks.txt" -
python3 "$D/proof.py" --verbose
```

Python 3.10+ with assertions enabled. [Predictions](prediction.md) remain frozen. No changes to the edition or training data.
