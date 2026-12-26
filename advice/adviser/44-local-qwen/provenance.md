# Which reader made an output?

Join [runs.csv](runs.csv) to [readers.json](readers.json) on `reader`. Keep the run ID when reporting a result. Two runs may produce exactly the same bytes. This index describes assignments and methods. Completion is established separately by frozen private files and the linked reports.

* **A1** supplies historical first readings in two different settings. The four-page pilot and the fold 0 continuation study use different recognisers. The model path in the historical record and a current checkpoint hash do not independently prove which bytes were loaded in the past. The extra optical views came from a fresh local A1 run.
* **Qwen4** uses the pinned [Q5_K_M and F16 projector](serve.sh). The projector is active on image requests. Each control, prompt, context length, reasoning budget or image presentation has a distinct ID. Zero budget means reasoning disabled. The spacing sensitivity calculation reuses existing answers. The next-page arms include the spacing repair. The H2 transport variants include [the resume fixes](h2/README.md).
* **Astra** has started first readings of both manuscripts from private image and geometry packets. Its two run IDs use physical manifest positions. The revision identifies the [declared protocol](parallel.md). Each page binds the particular tool versions, image and geometry. The hosted model name is available, the underlying checkpoint is opaque. Contextual revisions get separate IDs ending in `-context` and name the first reading as parent. The independent reading has no reference status.
* **Alice** owns the separate production chain. The [published 1927 chain](../../../reports/ms1927.md) and [H5 pilots](https://github.com/JUrban/gb1/commit/79e90dc) have their own provenance. Keep the reported Opus and Sonnet arms distinct, including the Sonnet comparison on blocks 3 and 7. A commit author or a model credited for editing code does not identify a manuscript reader. Please record exact reader versions where available, editor and collator assignments, input packet revision, threshold and output hashes privately. Report the IDs and aggregate counts here.

The revision column gives a reproducible procedure or protocol revision, including retrospective reconstruction where necessary. It is not a claim that the entire checkout was at that head for each request. Request digests include the serialized prompt, images, schema and decoding settings. A local alias alone cannot identify model weights.

## Look up an existing run

From the repository root run `python pipeline.py readers --out OUT`.
This prints a private JSON inventory without contacting the server
or writing to the run. It lists aliases, settings, recorded profiles,
packet numbers and corrected filenames. It omits manuscript text,
images and prompts. Keep the report private with the run.

* Find a corrected file under `corrected`. Each source identifies a
  pass and packet. A `routed_rows` list means these rows were handled
  on a different page in writer order. Only pages with recorded local
  sources appear in this list. Older exports may lack those records.
* Match the source to `packets` by stage and packet number.
  `matches` means the current answer and the recorded submission
  have the same digest after JSON serialization. `edited` marks
  a difference, which can include a change in key order.
  `missing_answer` and `no_local_record` are one-sided records.
  The latter can be a manual or other reader's answer.
* A `current` link describes the packet used at application time,
  even if it had already been edited then. Check `edited_at_apply`
  too. `changed_since_apply` means the answer has since changed.
  `different_reader_or_record` and `unavailable` need inspection.
* Under `readers` use a model profile for attribution only when
  `identity` is `profile`. The stage's binding must match the
  receipt's hash. `alias_only` has recorded settings without weight
  identity. A `legacy` page lacks the binding. A `binding_mismatch`
  must never inherit the current profile just because of its folder.

This lookup covers the standard `passes/` workflow. It does not
replay inference, rehash the model on the server or confirm that
a corrected transcript has gone unedited. Use `--verify-cache`
to replay a pass offline, and use the separate reader ledger for
the study-specific experimental formats.

## Local pipeline

For new experiments, use a fresh directory and an explicit private profile. With the verified server from this study, the following binds a text pass to the model profile. Use your actual run ID and matching server. Keep all private material outside the checkout.

```bash
umask 077
D=advice/adviser/44-local-qwen
python - "$D/readers.json" "$RUN/profile.json" <<'PY'
import json, sys
p = json.load(open(sys.argv[1]))["qwen4-q5"]
for key in ("hardware", "seed", "temperature"):
    del p[key]
with open(sys.argv[2], "x") as f:
    json.dump(dict(p, run="my-trial-001"), f)
PY
python pipeline.py local text --out "$RUN" --reader-profile "$RUN/profile.json" --jobs 2
python pipeline.py local text --out "$RUN" --reader-profile "$RUN/profile.json" --verify-cache
```

A fresh pass writes a unique ID, stage, settings, code hashes and optional declared profile to `passes/STEP/local/reader.json`. Every page record binds its digest and contains the ordered request hashes and the normalized answer hash. Resume checks the profile, reader code and settings before reusing cached answers. Without an explicit profile the local pass only knows the server alias. Verify actual model files when launching the server. Legacy caches can still be replayed offline and cannot acquire a new profile retroactively.

## Private ledger for any reader

[reader_ledger.py](../../../scripts/reader_ledger.py) takes explicit files only. Use separate private roots for artifacts and the ledger. An identity JSON must include `run`, `model`, `pipeline` and `revision`. Supply model hashes, settings, year and stage as additional metadata where known. Never include credentials, logs, manuscript text or prompts in identity files. A unit can be a page or a batch. All paths below are relative to the private artifact root except the ledger and identity paths.

```bash
book=(python scripts/reader_ledger.py --root "$ARTIFACTS" --ledger "$LEDGER")
"${book[@]}" record "$FIRST" A018 --input packets/A018.png --input packets/A018.json --output first/A018.json
"${book[@]}" record "$SECOND" A018 --parent astra-1927-v1/A018 --input first/A018.json --output revised/A018.json
"${book[@]}" verify
"${book[@]}" find first/A018.json
```

The example assumes the first identity names run `astra-1927-v1`. A second identity must name a different run. `find` also accepts a file SHA-256 and returns every matching run. The ledger records raw byte hashes, parent receipt hashes and registration time, which can be later than inference. Exact repeats are harmless. Changes require a fresh ID. Verification checks registered files and links. Compare the resulting units with the planned queue to assess coverage. Hashes detect ordinary drift and are not signatures.

**Local backfill, 25 December.** Rechecked the original frozen checksums and registered 24 earlier batches, covering three A1 projections or optical runs and 21 Qwen variants. Both layouts retained three usable pages out of four. The two exhausted H2 replies are retained as failures. A separate collector checks each incoming Astra page and the H5 batch on completion. No manuscript outputs, per-page hashes, gallery, raw requests, private identities or reference material are in this index.

## Formula and likelihood runs

* The `q4-guide-` pair gets images of target strips without target words.
  Both arms get example transcriptions. Only one gets their images.
* The `q4-h6-` pair gets **expert** words and positions on six development
  pages. Only the sheet condition sees the examples.
* The `q4-slot-` arms get **A1** words and positions. The rotated arm
  intentionally uses a different image from the same page. Its receipt
  preserves which image was sent.
* `q4-rank-cpu` is the full 12-thread run of the direct likelihood path.
  The two `q4-prefix-` runs have a separate two-thread profile and an
  experimental binary for a numerical check on two beams. They never
  supply replacement scores for the main run.

### Transfer to 1927 and 1934

The [transfer protocol](transfer.md) uses new A1c weights and the
language model with the 1927 source excluded. Use physical IDs starting
with A for 1927 and B for 1934. For each year, `a1c-YEAR-v1` identifies
the initial readings. Its page receipt binds the actual line images.
`q4-YEAR-v1` identifies Qwen's replies for the page and has that
page's A1c receipt as parent. The two descendants ending in `-strict`
and `-best` materialize the supported and conjectural layers of **one**
inference pass. Count a shared reply once when measuring cost or
independent support. Neither output is a revision of Astra's text.
The per-row status distinguishes fallback and context from a validated
decision. All registry rows describe procedures, including queued jobs.

### Corrected analysis attribution

Use **`q4-visible-v2`** for the [displayed-option check](visibility.md).
I mistakenly assigned `q4-visible` the profile for expected word edit
distance. The visibility program compares membership and computes
edit counts directly, without softmax weighting or fresh inference.
The new identity has `supersedes` set to the old run ID. The original
receipts remain in the audit history. Both point to exactly the same
inputs and output bytes. For any table of experiments omit the
superseded ID. The actual model responses remain attributed to
`q4-b2048`, `q4-near` and `q4-far`.

## The six records for each notebook page

Alice now records her production stages in
[chain.json](../../../config/chain.json) with a per-folder
[provenance writer](../../../scripts/provenance.py). Our two experiments
have different stages. Use the same physical manifest position in the
two local chains, with a separate run ID for each stage.

| Record | 1927 run | 1934 run | Direct parent |
|---|---|---|---|
| Astra diplomatic | astra-1927-v1 | astra-1934-v1 | Image packet |
| Astra contextual | astra-1927-v1-context | astra-1934-v1-context | Diplomatic |
| A1c optical | a1c-1927-v1 | a1c-1934-v1 | Model settings |
| Qwen4 responses | q4-1927-v1 | q4-1934-v1 | Optical |
| Strict projection | q4-1927-v1-strict | q4-1934-v1-strict | Responses |
| Conjectural projection | q4-1927-v1-best | q4-1934-v1-best | Same responses |

[Check the page inventory](notebook_receipts.py) · [Synthetic cases](test_notebook_receipts.py)

```bash
D=advice/adviser/44-local-qwen
(cd "$D" && python -B -m unittest -q test_notebook_receipts)
python -B "$D/notebook_receipts.py" --ledger "$PRIVATE/provenance"
```

This checks the private receipt files against the public assignments,
full procedure revisions and model profiles. It verifies the page
inventory, parent receipt hashes and the links to the recorded input
hashes for both projections, the Qwen requests and the contextual pass.
The program reads metadata only. It never follows the paths in the
input and output lists. Counts can lag a concurrent publication.
`all_receipts_present` requires all six records on exactly the expected
173 pages. Before any comparison the [full protocol](paired-notebooks.md)
still requires verification of the **actual** files, image geometry
and offline replay. Two projections of the same model replies do not
count as independent readers.

### Following a local correction back to its physical page

A text packet can contain another page's line under a key such as
`p011.02`. In a two-page test, the local reader corrected it on page
12. Before the fix, `passes apply` wrote the new reading to page 11
but attached the local-reader flag only to page 12. The confidence
warning disappeared precisely where it was needed.

The [router](../../../scripts/layout_text.py) now remembers the
packet number for each accepted answer key. In the corrected JSON,
[local_sources](../../../scripts/qwen_sources.py) lists the pass, packet
number, local alias, answer and original answer digests, and, for
bound runs, the reader digest. A moved response has `routed_rows`
listing its physical row numbers. A packet accepted unchanged has
`matches_local_answer` true. A subsequent change anywhere in the
packet sets it false for the entire packet. The digest covers the
compact JSON encoding used by the local reader. An explicit empty
submission still counts on its own page. Unsubmitted rows and ignored
keys create no cross-page attribution.

Keep the pass folder to recover the full profile and use offline
verification before relying on its contents. These links describe
inputs to application. They do not establish which individual words
survived image review or later editing. The [synthetic regression](../../../tests/test_qwen_sources.py)
checks both corrected pages and the rendered confidence warning,
including changes after inference and a nonlocal submission.

## Verifying a superseded input after a pull

The calibration refit at `3d921de` changed a tracked file used in
`q4-confidence-audit`. Its existing receipt still requires the old
bytes. Prefer a separate immutable directory per run. For an existing
receipt, retain the original input under its recorded SHA-256 in a
private directory. The explicit archive option checks the original
digest and reports each input it used. It never substitutes for an
output, model identity, parent receipt or page record. Without the
option a changed input still fails verification. No receipt is
rewritten.

For this historical public configuration only, recover the original
from the scoring revision. Use a new directory relative to the
private root and keep the remaining paths private.

```bash
umask 077
A=reader-input-archive
H=3d6d7a0daca579f52a572ce15600f40e9657d9bc32a395b9ec27cfb338eae602
mkdir -p "$ROOT/$A"
( set -C; git show d0664cd:config/corrector_calibration.json >"$ROOT/$A/$H" )
echo "$H  $ROOT/$A/$H" | sha256sum -c -
python -B scripts/reader_ledger.py --root "$ROOT" --ledger "$LEDGER" verify --input-archive "$A"
```

## Trace an experiment through the registry

From a full clone, run the [lookup](reader_index.py) for a summary
or add a run ID to see the registered parent runs in dependency
order. It resolves every procedure at its own Git revision and
checks the report paths, profile assignments, parent graph and
supersession links. A hosted reader points to its protocol. A
calculation that reuses a model's answers has its own identity.
The result gives the profile settings, full commit, procedure path
from the repository root and report path relative to this directory.

```bash
D=advice/adviser/44-local-qwen
python -B "$D/reader_index.py"
python -B "$D/reader_index.py" --run q4-1934-v1-strict
python -B "$D/reader_index.py" --run q4-visible-v2
```

For example, the first lookup with a run ID traces the A1c
projection, Qwen calls and supported output. The conjectural
output is a sibling of the supported output. Both reuse those
calls. The second traces the corrected attribution for the earlier
visibility calculation.

Optionally add `--ledger "$LEDGER"` to check the private identity
of every initialized run and the reader digest, run and unit
binding of each registered receipt. This reads metadata only.
No private paths, candidate words or response objects are returned.
A null count means that no identity is registered locally yet.
Zero means the identity is recorded, with no receipts yet. Units
can be batches, settings or pages, so the count alone cannot show
completion. The local staging and smoke-test identities are
outside the experiment registry. Use the separate ledger verifier
to check the files themselves and the actual links between units.

## Outline comparisons

Each public `answers.tsv` beside the six original item lists in
sets A and C is a conversion of the single Sol reading. Each
`answers_opus.tsv` is Alice's separately published result, one
Opus judge per location. The ledger records the latter as an
external attribution based on the published model name and
precommitted digests. It cannot verify the hosted inference
environment. The heading control and Qwen conditions have
separate records. For the paired counts run

```bash
python -B "$D/reader_index.py" --run h19-agreement
```
