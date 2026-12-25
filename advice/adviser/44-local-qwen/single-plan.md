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
