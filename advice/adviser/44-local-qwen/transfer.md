# A sealed Qwen4 transfer run on the two notebooks

## Scope fixed before decoding

Follow the [independent-reader assignment](parallel.md). Use the same
geometry and physical page manifest as Astra, but never its drafts,
comments or derived readings. The geometry inventory has 2,755 detected
rows on 110 physical 1927 leaves and 2,263 on 63 pages in 1934. All
5,018 corresponding line PNG files exist. The predetermined median
members for an eventual audit are A052, A036, A005 and B062, B021, B038
in increasing thirds. No images or readings were displayed for this
inventory. A proposed line is a detector output, with no implication
of completeness or of a match to a natural row.

Use **A1c** (directory `f2_joint_a1c_p1r6z_s1`, last weights, synthetic
training flag `synth_no_1927`, no target notebook in the extra datasets)
and `lm_best_all_no27` (metadata `with_1927` false, no partial 1927
source). The similarly named A1c27 and A1cp use training material from
the target notebook and are excluded. This is cross-notebook transfer.
The fixed external language model can include all of the earlier
1929/30 training corpus. This run cannot be used to measure 1929/30
held-out performance. Do not query training text for extra candidates.

Set `GB_NO_1927=1`, unset `GB_1927_PART`, disable GPU visibility only in
the optical worker. Use one blind optical pass with the repository's
standard beam decoder and 20 candidates. Disable the separate word
evidence lookup. Use immutable projections of only page ID, line ID,
greedy letters, first reading and the beam texts. Include all rows,
even those without a usable guess. Derive line inputs from image-only
manifests, with an explicit length and hash check. Keep all machine
outputs, previews, paths and receipts private.

## Qwen configuration

Use the [local AMD Qwen4 Q5 reader](runtime.md) with full page context,
up to eight alternate lines, groups of five target rows, 2,048 extra
reasoning tokens and the narrow [spacing guard](budget.md). Use only
this page in physical row order. Replace the specific winter 1929/30
description in the standard text prompt with a neutral description
of German shorthand lecture notes. No teacher answer, edition,
published doubts, labelled examples, Astra text, other page, reader
commentary or answers from earlier model runs. Use the same neutral
prompt for both notebooks. Leave the first draft intact on an unresolved
group failure, recording its reason and affected rows. Verify all
successful replies by offline replay. Run both notebooks in alternating
physical manifest order starting with A018 and B001.

Retain the raw recogniser, strict correction and conjectural reading as
separate layers. The strict layer is primary. Do not automatically
apply transfers of text between rows, new insertions from H5, the
rival trial, likelihood re-ranking, a separate layout adjudication or
other changes from experiments still in progress. Formulas remain
marked at this stage. A proposed formula or visual reading will need
its own run ID and frozen procedure. No score here establishes which
reader is right. Keep the two notebooks closed to development, and
publish only aggregate coverage, timing, verification and declared
comparison methods until the independent readings are frozen.

## Audit

First check all page, row and byte identities and count technical
failures. Include all 173 pages in coverage. On the six preselected
pages eventually measure literal word agreement in aligned regions,
row omissions, line order, cancellations and formula marks separately
from conjectures. Review the regions where both readings agree as well
as where they disagree. Preserve abstentions. Neither the agreement
rate nor one reader's preference is a measured transcription error
rate. This registration fixes the first three machine layers only.

### Optical reproduction

At `1cedfa1`, use the separate packet index containing only physical
IDs mapped to `rows`, `image_sha256` and `geometry_sha256`. Geometry is
the default Python JSON encoding of the ordered array of
`{"line": int, "bbox": [int, ...]}` objects. Recompute the manifest
independently and check both digests before decoding. The decoder uses
the fixed shared German frequency list for its general-word cutoff.
Eight decoder workers use the repository settings including beam 192.
The handoff between processes uses relative paths from the same directory.

```bash
umask 077
export PYTHONHASHSEED=0 GB_NO_1927=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
unset GB_1927_PART
D=advice/adviser/44-local-qwen
python -B "$D/transfer.py" stage --data /project/data --manifest "$PACKET_INDEX" \
    --folder "$PRIVATE/images"
# Compare the printed digest with the independently verified copy.
python -B "$D/transfer.py" optical --models /project/models --folder "$PRIVATE/images" \
    --digest "$VERIFIED_DIGEST" --out "$PRIVATE/optical"
```

The two A1c run IDs in [the registry](runs.csv) include a projection
per page. Raw decoder internals (including scores and spans) stay
behind the projection. No evidence vocabulary or transcription lookup
is needed. The global digest is for all pages in the prescribed order.

### Local correction and replay

Use the newly sealed optical projections as the only manuscript input.
The local service must have the [registered model](readers.json) loaded.
`plan` enumerates target groups without contacting the server. `read`
can resume from the same directory. `replay` reconstructs every usable
reply and both layers offline, including row and group status, and
compares their hashes to the seal. Preserve the digest of each seal
outside the output directory.

```bash
(cd "$D" && python -B -m unittest -q test_transfer test_transfer_qwen)
for mode in plan read replay
do
  python -B "$D/transfer_qwen.py" "$mode" --source "$PRIVATE/optical" \
      --digest "$OPTICAL_SEAL_SHA256" --out "$PRIVATE/qwen" || exit 1
done
```

Use the same group requests as `scripts/qwen_text.py`. The neutral
introduction removes the specific 1929/30 course description. Two
local requests can be in flight, one per page. The first ceiling is
2,600 plus 2,048 tokens. Allow one retry at 4,096 plus 2,048 after a
length cutoff, with the original prompt. No prompt shortening or
alternate model. Keep the optical text in both layers on a repeated
cutoff, invalid reply or failed schema check. Retain the affected row
IDs with status `length`, `invalid` or `validation`. A `context` row
was supplied as context only. A `read` row received a validated reply
which can keep the first reading unchanged. Transport errors or
changed files interrupt the job for recovery. Never count them
as successful transcription. Any claim about correctness still
requires a separate adjudication.
