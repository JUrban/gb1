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

## First optical pass and Qwen preflight

The two A1c runs at `1cedfa1` finished together in 2,243.1 seconds
on CPU. Independently staging the page image and geometry hashes
twice reproduced the same 5,018 line-image digests and manifest.
Every projection passed the blind source, line identity, width and
beam checks. All 173 page receipts verified privately. No candidate
texts were opened for inspection.

| Notebook | Pages | Proposed rows | Qwen text targets | Context only | Requests | Prompt tokens | Longest prompt |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1927 | 110 | 2,755 | 2,262 | 493 | 496 | 2,814,973 | 7,792 |
| 1934 | 63 | 2,263 | 1,363 | 900 | 300 | 1,896,370 | 9,011 |
| Total | 173 | 5,018 | 3,625 | 1,393 | 796 | 4,711,343 | 9,011 |

Each page has at least one target. The text stage asks about a row
only when the first reading contains letters. The other rows stay
visible in page context and carry their initial reading through
unchanged. The proportion of context rows is a property of the
recogniser output. It does not measure the amount of prose or the
quality of the detector.

The [size check](transfer_size.py) formats each request at the local
server, then tokenizes with special tokens enabled. All 17 historical
budget requests matched their recorded prompt lengths exactly. With
16,384 tokens per slot the longest transfer prompt leaves 2,725
tokens unused beyond the full first output budget and 1,229 beyond
the retry budget. There are no overflows in either notebook. These
are prompt counts with repeated context, before caching or generation.

```bash
python -B "$D/transfer_size.py" --pilot "$RUN" --source "$PRIVATE/optical" \
    --digest "$OPTICAL_SEAL_SHA256"
```

The [independent comparison](paired-notebooks.md) remains closed.
Do not infer model quality from a successfully prepared packet.

### Watching an interrupted or active run

After `inputs.json` appears, check the [status](transfer_status.py)
without starting the reader or opening any text, including the optical
draft. Supply the verified digest of the **optical** seal.

```bash
python -B "$D/transfer_status.py" --out "$PRIVATE/qwen" --digest "$OPTICAL_SEAL_SHA256"
(cd "$D" && python -B -m unittest -q test_transfer_status)
```

The check reads settings, group decisions and the final seal if present.
It lists filenames for requests and output layers. Pending groups have
no decision yet. Retries count decisions that used the second allowance.
Fallback counts are in target rows, so a failed group can contribute
up to five. A cache entry can temporarily be unlinked between publishing
a reply and recording its decision. A restart can leave one there too.
Once sealed, all decisions and links must be present. The page count
requires all three output filenames. Rerun after writes stop to obtain
a consistent final inventory.

This check cannot establish reading quality, detect altered answer
bytes or replace offline replay and receipt verification. Its expected
group and row totals come from the optical preflight above.

## For Alice on the row count at dd41ab2

The [first-reading report](https://github.com/JUrban/gb1/commit/dd41ab2)
counts 941 rows for B001–B041. The [indicator](../../../scripts/ms1927/indicators.py)
adds a row only if at least one of its words enters the probability
calculation. Our local inventory counts every detector proposal. On our
copy all 63 ordered lists of row numbers and boxes still match the
input manifest fixed before the first local reading.

| 1934 physical positions | Proposed rows here | Rows in the probability summary |
|---|---:|---:|
| 1 through 41 | 1,460 | 941 reported by Alice |
| 42 through 63 | 803 | |
| All 63 | 2,263 | |

[Check the ordered geometry](geometry_roster.py) · [Expected output](geometry-roster.json)
· [Synthetic tests](test_geometry_roster.py)

```bash
D=advice/adviser/44-local-qwen
(cd "$D" && python -B -m unittest -q test_geometry_roster)
python -B "$D/geometry_roster.py" "$RUN" | diff -u "$D/geometry-roster.json" -
```

This needs only `pages.json` and `lines/*.json`. Set `RUN` to the 1934 run
directory. The optional `--staged` argument is for the local transfer's
input manifest. No image, formula, reading or word count is used. If
the geometry matches across hosts, 519 proposals on the first 41 pages
did not contribute a word to that statistic. This difference alone
cannot tell us how many are blank, formula-only, or contain writing
that needs review. Include both denominators in any comparison. The
calibrated mean applies to the words counted and leaves omissions open.
