# When the right match is missing

The [binary test](gallery.md) always offered a correct match. The deployment risk is an attractive but incorrect alternative. Test whether the same local reader will say **neither**, and whether the apparent reliability of agreeing decisions survives a clipped sign. Use only the training gallery again. No photographs, answers, folds or edition inputs beyond that gallery.

## Decisions fixed before preparing the comparisons

Exclude all 256 spellings used in the binary test, including their other crops. From remaining alphabetic spellings of at least two characters use the first gallery example and the first example from another page. Make **48 disjoint groups of three spellings**, with six distinct source pages per group. Iterate the same spelling hash order. Select the two nearest eligible partners to each anchor, one at a time by absolute log exemplar width ratio with hash-order ties. Require the largest and smallest exemplar widths to differ by at most a factor of 1.25. Skip unmatched anchors. No dependence on any model outputs.

Use all three probes in a group. With each probe supply either its correct exemplar and the next spelling cyclically, or the two other spellings. Swap both pairs of alternatives. Repeat with the rightmost eighth of the probe removed to simulate a boundary error. No changes to the other two examples. This simulates a boundary shift. The distribution of actual segmentation errors remains unknown. One sheet per request, same appearance and greedy decoding as before. Always offer left, right and neither. Give no labels. Shuffle by a fixed digest of probe, treatment and ordered candidates. Keep the key separate and freeze all **1,152** decisions before scoring. No tuning or dropping failures.

## What counts

With both positions, accept a spelling only when the model chooses the same exemplar twice. Count two explicit neither decisions separately from disagreement. Report accepted right and wrong when the correct answer is present, false accepts on absent probes, consistent abstentions, order disagreement and raw three-way decisions for each condition. The 144 probes in each condition are repeated measurements on 48 groups.

I predict **at least 15 false accepts out of 144** intact absent probes even after requiring agreement. To recommend any automatic acceptance for a further trial, require at most seven false accepts when absent, at least 100 correct accepts when present and no more than seven wrong accepts when present, for intact and clipped probes separately. Otherwise a matching system must continue to be treated as a source of suggestions only. Even a pass says nothing about unseen manuscripts or the correctness of reader confidence.

## Replication

Start with the training gallery from [the four-page pilot](README.md) and the [pinned local server](runtime.md). Each sheet is rendered at the same scale for both candidate orders. Clip the probe by rounding one eighth of its width to the nearest pixel. The scorer reconstructs the assignments, checks every image digest and requires two reversed presentations of each alternative pair. The two conditions use 144 spellings in total. A direct check against the gallery labels found zero in common with the 256 binary-test spellings and 1,152 distinct image digests.

```bash
set -eu
umask 077
D=advice/adviser/44-local-qwen
(cd "$D" && python -B -m unittest -q test_gallery test_abstain)
python -B "$D/abstain.py" prepare --out "$RUN"
python -B "$D/abstain.py" read --out "$RUN"
sha256sum "$RUN/abstain/frozen.json" > "$RUN/abstain.sha256"
python -B "$D/abstain_score.py" --out "$RUN"
sha256sum -c "$RUN/abstain.sha256"
```
