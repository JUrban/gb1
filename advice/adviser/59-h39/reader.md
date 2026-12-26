# Blinded word requests

One item per turn, no conversation history. The [packet reader](items.py)
groups raw strips by their byte digests across folders. At each position
marked in any row of the group, withhold the other lines' words. Require
identical surviving neighbours and unique positions. Withhold an item
with inconsistent context in both arms. Label it missing in the totals.

[Two prompts](judge.py) use X and Y in an order determined by sorting
the spellings and flipping by a hash of the item and image, then the
reverse order. Cut off the original printed labels on the example bands
and redraw both. No item or folder name reaches the model. The same
request bytes may share a cache entry within an arm. Keep a response
only with a completed stop and valid fields. A malformed or truncated
response counts as missing. Stop on transport or integrity errors.

Use the existing loopback Qwen4 Q5_K_M server with the visual projector,
one client, temperature zero, seed 4441, budget 1,024 reasoning tokens
plus 640 for the answer. Preserve content, finish reason, input digests
and usage privately. The paired output is in the original **anonymous**
A/B convention for comparison on the sending host. Only its digest and
aggregates are public. Run from this directory, using a fresh private
destination and the sender's plaintext archive SHA-256.

```bash
python -B -m unittest -q test_h39
for arm in ink german; do
  for mode in plan read replay; do
    python -B judge.py "$TAR" "$PIN" "$WORK" "$arm" "$mode" || exit 1
  done
done
```

The two local synthetic calls used a blank row, invented language
example and two artificial comparison marks. The German response
followed case government. The handwriting response abstained. This
checks the machinery only.

## Output provenance

[Run catalogue](../44-local-qwen/runs.csv) · [Local model details](../44-local-qwen/readers.json)

The runs are `q4-h39-ink`, `q4-h39-german` and
`q4-h39-dependency`. Input hashes for both primary arms were
[committed separately](early.md). Use [post.py](post.py) only
after a full pass. It runs the original code in offline replay,
checks the answer hashes and regenerates votes in the original
anonymous order. Only counts, digests and encrypted files go in
Git. A run still in progress cannot generate a complete TSV.

```bash
python -B -m unittest -q test_post
for arm in ink german dependency; do
  python -B post.py "$WORK" "$BASE" "$arm" || exit 1
done
```
