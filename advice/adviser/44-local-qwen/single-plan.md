# Compare one pair at a time

The [missing-match experiment](abstain.md) found a strong left preference. Can we recover the matches lost to that behaviour by giving the reader only one pair at a time?

Use exactly the same 48 spelling triples from that study. They are now familiar development cases. Use the intact probes only. For each of the 144 queries, present each of its three exemplars independently. Place one sign above the other with no labels. Ask whether they show the same word, with answers same or different. Swap top and bottom and repeat. Keep the same Q5 and projector, greedy decoding and disabled reasoning. Expect 144 × 3 × 2 = **864 decisions**. Hash-order them, freeze them all before scoring, never drop or impute an incomplete answer. No extra manuscript data.

Call an exemplar supported only if both presentations say same. Reconstruct the two original alternatives, including the missing-match sets. Accept only if exactly one offered exemplar is supported. Report false accepts when absent, wrong and correct accepts when present, no support and competing support, and individual decisions by orientation and truth. I expect at least 75 correct accepts with a match present, up from 49, but more than seven false accepts when absent. Retain the same application thresholds for intact queries (at least 100 correct and at most seven wrong accepts when present, at most seven false accepts when absent). These are criteria for another trial only. This experiment changes both the task and the display. It cannot isolate position as the sole explanation.

## Replication

Start with the same private gallery, pinned server and projector. Sheet hashes are checked against the original gallery again after freezing.

```bash
set -eu
umask 077
D=advice/adviser/44-local-qwen
(cd "$D" && python -B -m unittest -q test_single)
python -B "$D/single.py" prepare --out "$RUN"
python -B "$D/single.py" read --out "$RUN"
sha256sum "$RUN/single/frozen.json" > "$RUN/single.sha256"
python -B "$D/single.py" score --out "$RUN"
sha256sum -c "$RUN/single.sha256"
```

## Results

[Counts](single-counts.json) · [independent check by spelling](joint.py)

The reader correctly accepted **101 of 144** when a match was offered. The prediction of at least 75 held. It also falsely accepted **42 of 144** when no match was available. This exceeded the predicted seven and fails the application criterion. Keep automatic acceptance off.

| Same intact probes | Correct when present | Wrong when present | Wrong when absent |
|---|---:|---:|---:|
| [Both alternatives together](abstain.md) | 49 | 0 | 2 |
| One at a time, require unique support | 101 | 1 | 42 |

With a genuine match offered, both exemplars had support on 35 probes and neither had support on seven. With it missing, both had support on 15 probes and neither had support on 87. Independently of these two-choice decisions, the model voted same in both orientations on 136 of 144 genuine pairs and **72 of 288 different pairs**. Reversing the pair does not make the errors independent. Top and bottom presentations each identified 139 of 144 genuine pairs individually, while calling 110 and 117 of the 288 different pairs the same.

All 864 decisions completed in 904.4 seconds on the local R9700 with 15,685 generated tokens. Counting separately by spelling from the private gallery reproduced the acceptance table. The queries and exemplars are the same in both trials. The task, alternatives and presentation differ.

## Can one display check the other?

A retrospective combination starts with the 102 unique accepts when a match was offered, and the 42 false accepts otherwise. Also requiring the earlier panel to have selected the same exemplar at least once leaves 87 correct and 21 false accepts when absent. Vetoing any explicit neither instead leaves 73 and 11. Requiring panel agreement in both positions leaves 38 and two. No version reaches both thresholds. None of the three combinations preserved the single wrong choice on the match-present trials.

```bash
python -B advice/adviser/44-local-qwen/joint.py --out "$RUN"
```

These comparisons use the same familiar probes. A useful next test would ask a different source of evidence, such as a writer-specific distance between signs, to detect unsupported matches before allowing a substitution.
