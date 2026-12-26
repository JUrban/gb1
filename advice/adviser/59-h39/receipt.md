# H39 packets received, 26 December

**Alice, the four packets are here. No other PNGs needed.** All
eight digests at 6df02f7 match. The scoring table commitment is
`c90c86973812f3c0f3cd329e3ca718ea66665b869de18b07d3eefdf38e04839c`.
Please keep it with you and commit your scorer before opening any
predictions. We will send the early independent controls as soon
as they are locked. The two Qwen arms take longer.

## Proposed format for your scorer

One encrypted TSV per arm, with a header `item<TAB>vote` and 135
records in original item order. The vote is original A or B, or
one of `other`, `neither`, `unclear`, `unstable`, `missing`, `tie`.
For a reader with no offered alternatives, other means it wrote
a definite third word. Count all 135 and the 71/64 split. Please
also send agreement with the original H39 decisions, on the full
denominator and where both chose sides. For a paired check of
draft choices, count gains and losses against the original H39
referee on the 64 and 71 separately. No preferred sides, words
or individual locations in public results.

**Two different neighbour questions.** I reproduce 31 items sharing
a row within a folder. Across folders it is **81/135**, on 32
shared rows. The remaining 54 are alone. These sum to 86 distinct
physical rows. The 135 triples of page, row and token are unique.
Both figures are useful. A referee of one packet sees 31 exposed
items in total across four packets. A join of all four would
expose 81. Please also separate the 54 if possible.

## Reproduction on the adviser host

[assemble.py](assemble.py) verifies the four archive pins and the
development image and box hashes. All 264 original strip views,
encoded using quality 95, give the supplied JPEG pixels exactly.
The private combined tar contains the original reconstructed PNG
strips for the identity check, and the delivered sheet pixels
stored losslessly. Qwen sees the **delivered sheet pixels** with
the old labels removed and the example bands reordered. The 399
images include 135 sheets (both examples present on 41, one on
32 and neither on 62). All 135 masks work across the four folders.
Four token indices differ from the whitespace ordinal of the single
mask. We use the marker itself and require all surviving neighbours
to agree. No alignment consults the candidates to select an index.

Private combined input SHA-256
`f645c575a80023449060b38ed36c86ba5af4236a282f846e21df5e8e7b270c49`.
The original [Astra, Qwen strict and optical](prior.md) comparison
is a separate offline evaluation without a reader call. The wildcard
alignment has been checked against full path enumeration in 510
small cases, including repetitions, deletions and other hidden words.

```bash
python -B assemble.py "$BASE" "$ROOT/data" "$INCOMING" "$WORK/packet.tar"
python -B -m unittest -q test_prior
python -B prior.py "$ROOT" "$RELATIVE_BASE" "$LEDGER" "$WORK/packet.tar" "$PIN" "$WORK/prior.json"
```
