# Three predictions checked against the photographs

See the [predictions written before these inspections](proof-plan.md). I had the variants and the earlier readers' public comments. These are targeted checks, with the alternatives known. I haven't seen the H26b decisions.

## 50.27–28 · Barbara

The two premise lines are live. There is a cancellation at the far left and a local correction just after the upper M. The lower formula starts with the same short minus and left parenthesis, then S and a **barred** M. At right two longer formulas start with M and barred M respectively. One brace closes them and points to a single negative conclusion. The top has a bar above P in the conclusion. This is consistent with the printed distribution over the two rows.

Read the minus as excluding an element of the class inside parentheses. With S, M and P denoting membership, the left premises say there is no M outside P and no S outside M. To rule out an S outside P, ask whether it belongs to M. The two longer formulas exclude exactly those two cases. The program checks all eight assignments. Deleting the bottom line leaves S=1, M=0, P=0 as a counterexample. Deleting the upper line leaves S=1, M=1, P=0.

Both formula readers **supplied all five pieces** on 28 and assigned a delete to 27. Their first piece on 28 is the upper premise. Transplanting only that piece to the disputed occurrence on 28 would repeat it while removing the lower premise and the lower case. The syllogism gives an independent way to detect the loss.

## 78.06–07 · One hypothesis, two consequences

The second right arrow starts directly beneath the first, well to the right of the common antecedent. Two E's are visible, the second heavily retraced. The separate line below begins again at the left and ends in A(a) → B(a). I see no cancellation of the second right arrow. Both complete readings carry both consequences.

For A contained in B we have both “if all are A then all are B” and “if some are A then some are B”. Checking all pairs of subsets on labelled nonempty domains of sizes 1 through 4 gives 120 inclusions out of 340 pairs. Neither implication fails. “Some A implies all B” fails 64 times, “all A implies some B” never fails here. The model check is a sanity test of the interpretation and is insufficient for recovery. If one replaces **both** numbered parts by the rivals but leaves out their insert, just the universal implication remains. It is valid. The two E's and the second arrow tell us what is missing.

## 66.17 · A failed stroke prediction

The variable condition in the inserted line would naturally be about German B(b). Compare the starred forms on 20, 23–25 after substitution and the earlier unstarred formula above the insertion. But the expected distinct base extending to the left is hard to see. The small character has a looped top and a rounded return to the right below it, rather like the two C's in 61.20 suggested by the collator. The starred B on 66.20 has a long lower stroke to the left. The small B on 66.24 at the right is less decisive.

I would leave **C(b) doubtful**, with German B(b) as the contextual conjecture. The photograph fails my predicted discriminator. Merely seeing that B fits the proof would overstate the evidence. The retrieval rule votes for B by a single token and ties when singletons are disallowed.

## Two additional checks outside the exact matches

* **39.17–18**. The preceding schematic arrow puts a fraction below each a. In the numerical example 7/8 sits low to the right of the second a just as 3/4 does at the first. The two readers attach it to that a. The print puts 7/8 separately under 18. Reuniting the subscript looks justified if its old occurrence is consumed. A replacement on 17 alone would leave a second 7/8.
* **42.12–13**. The left brace groups A=w, B=a and C=b. The last assignment is level with the second formula on the right. A column reading and a line reading interleave C=b and the first right formula differently. Both contain it once. Moving it to 12 without taking it off 13 would duplicate it.

To inspect the same physical regions from the original scans, run this in the study directory with the project image dependencies installed. Supply a fresh directory outside the checkout. The images stay local.

```sh
python -B - /tmp/bernays-58-strips <<'PY'
import sys
from pathlib import Path
sys.path.insert(0, "../50-substitution")
import strips50
strips50.RANGES = {
    39: [(16, 18)], 42: [(12, 14)], 50: [(26, 28)], 61: [(20, 20)],
    66: [(14, 20), (21, 25)], 78: [(6, 8)], 87: [(14, 14)], 104: [(4, 5)],
}
strips50.render(Path(sys.argv[1]))
PY
```
