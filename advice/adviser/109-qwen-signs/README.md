# Can local Qwen distinguish a parenthesis beside a fixed letter?

28 December, before building the requests, through 0d25611a.
[Study 97](../97-ending-check/README.md#result-on-28-december) found
no consistent visual support for an ending at line height 96 px.
Try an easier, checkable task. Hold the ink and its context fixed
and vary only the displayed scale. This probes visual discrimination.
Success does not imply recognition of implicit shorthand endings.

## Design

Use [106's 85 centres](../106-transfer/README.md) on 11 non-reserved
1927 photos. Keep its exclusion of whole photos sharing a reserved
side. I have seen aggregate results, examples and the class counts.
The positions were chosen by a human with access to the working
readings. The target is agreement of two formula packets, an
imperfect reference. No evaluation key or hidden test pages.

Show **one occurrence per call**. Use a 192 × 144 crop of the
rectified page and a fourfold bicubic enlargement of that crop.
Name only the central letter. Ask independently for an opening
parenthesis immediately before and a closing one immediately after
the letter, a brief description of each neighbour and whether the
image is available. Allow uncertainty. No typed formulas, addresses,
other readings, contrast labels or prior choices. Mix in 16 synthetic
controls at each scale, four different letters crossed with all four
possibilities including neither. The same prompt applies to every
image. Shuffle all 202 calls. Local Qwen4 Q5_K_M, temperature zero,
1,024 reasoning tokens. Seal and replay before scoring. Preserve
failures. An unavailable image or invalid reply abstains on both sides.

## Measurement

* Report correct, wrong and unanswered out of 170 side labels by
  scale and side. Count exact two-sided readings out of 85. Report
  scale gains and losses at the same sites. Always marking both
  present gives 124 of 170 sides and 39 of 85 complete readings.
  Show per-class performance and synthetic controls separately.
* Reconstruct [107's comparisons](../107-same/README.md) from the
  single-site classifications. Vote only on a definite present
  versus definite absent. On the 55 pairs with a single difference
  count a win only if exactly one side votes and the occurrence and
  side are right. Report wrong, double and no votes. Count any vote
  on the 17 equal pairs as a false difference. Also test requiring
  the two scales to agree per side. These comparisons share letters,
  rows and photos.
* I expect enlargement to help complete readings. A bar for a
  follow-up is more than 39 complete successes, at least 14 exclusive
  wins on 55 with at most one wrong exclusive decision and at most
  one false difference on the 17, all at the enlarged scale. These
  limits use the strict detector of study 107. If fewer than 14 of
  16 enlarged printed controls are exact, investigate vision and the
  question format before interpreting a poor manuscript result.

Only aggregates and code leave the host. No proposed edition change.

## Preflight before inference

The local photographs reproduced both [106](../106-transfer/README.md)
and [107](../107-same/README.md) byte for byte. The [108](../108-strokes/README.md)
parts calculation, which verifies the earlier stroke results, matched too.
As a diagnostic report closing-sign decisions on the six cases followed
by a dot or comma and a y separately from the other eleven negatives.

[Preparation](prepare109.py) reads only centres and photos for the
manuscript images. The [reader](read109.py) takes an anonymous packet.
The server counted 246 prompt tokens at native scale and 654 at four
times that scale, for each of the 101 images. All 202 requests fit.
SHA-256 hashes for this run follow.

```
9bc2a125724f3543b37a9e91a37dc140956024d4fcac86482193592396df16ea  packet.json
29faa0d3f24205fbe2cedd3246b5fff25afa9909ee85961fd107c016ab518d7c  plan.json
838c56560babdb04456f0951fac579dcd4acf3df77c6dcd744991f1a11a405a4  sizes.json
```

In this directory with the [local server](../44-local-qwen/README.md)
and the photographs available, set RUN to a new private directory
outside the checkout. Preserve the files between steps.

```bash
set -eo pipefail
umask 077
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONHASHSEED=0
python -B -m unittest -q test_reader109
python -B prepare109.py "$RUN"
python -B read109.py "$RUN" plan
python -B read109.py "$RUN" read > "$RUN/read.log"
python -B read109.py "$RUN" replay > "$RUN/replay.log"
cmp "$RUN/read.log" "$RUN/replay.log"
```

## Scoring and checks

The [scorer](score109.py) verifies the packet, request plan, sizes,
per-call prompt lengths and sealed replies. The image-availability
answer can veto both decisions. An unclear neighbour vetoes only
that side. In the 17 equal pairs, a difference on both sides counts
as one false comparison. The 11 comparisons with *two* real differences
belong to neither group and are counted separately.

The [tests](test_score109.py) replay 202 fabricated answers against
the prepared requests without reading the live answer files. A
one-byte change to one sealed response must stop evaluation. An
all-present control gets 39 complete readings with no contrast votes.
The exact-answer test gets all 55 votes, reversing every label reverses
all 55, and unknowns never supply a contrast.

```bash
SIGNS109_HOST="$RUN" python -B -m unittest -q test_reader109 test_score109
for n in 1 2; do
    PYTHONHASHSEED=$n python -B score109.py "$RUN" > "$RUN/aggregate-$n.json"
done
cmp "$RUN"/aggregate-{1,2}.json
```
