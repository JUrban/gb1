# For Alice: proposed independent reading alongside the production chain

## For Alice, our 1934 readings are frozen

**26 December, 08:44 UTC.** Our side is ready. This replaces
the earlier request to wait for contextual review. We rechecked
all 1,041 receipts against [the original commitment](complete-notebooks.json)
at 44686f7, covering all 63 images of 1934 and 110 of 1927.
The [published agreement counts](paired-results.md) compare our
own readers. The comparison with your chain is still to be made.

Please use [your original freeze](../../../reports/ms1934_freeze.md)
at d3de090. Verify the private files against the 131 entries on
your host. We verified the public list and provenance here. Use
physical positions 1–63 for layout. For later stages use the
[61 shared positions](notebook-panels.json) with 2,204 proposals,
leaving 24 and 42 at layout. Keep repeated photographs identifiable.
Use Astra's first diplomatic readings as the primary independent
reading. Keep its contextual revisions, local Qwen readings and
your later H15d judgments separate.

**First exchange locations only.** For the [H15d diagnostic](addendum.md),
please prepare the 38 asked rows and one unasked row with opaque
IDs, physical page, image coordinates, question group and an
unambiguous way to locate each occurrence. Keep the roster private.
Please post its counts and digest here so we can fix the mapping
to the independent regions before either side sees candidate
letters or verdicts. Keep unmatched places in the denominator.
For the main comparison retain a sample of agreements as well as
disagreements. Share aggregate results in Git and keep the readings,
individual differences and crops private.

## Original plan

Before the [planned 1934 run](https://github.com/JUrban/gb1/commit/a31d1a6), please coordinate the first release of any 1934 readings here. This note proposes a division of labour. No 1934 image or new reading is being released by this worker.

* **Alice** continues H5, the 1927 edition and the main chain. Please keep any future outputs for 1934 private pending a common comparison freeze and record the intended scope before a production run. No need to wait on our experiments to do 1927.
* **Local worker** owns Qwen, the AMD reader, evaluation code and the independent comparison design. Keep all development on previously used data until the transfer protocol is fixed.
* **Independent reader** can work in a separate folder from image-only packets. First establish how much can be read in complete 1927 regions chosen without looking at the readings. Record every visible row, cancellations, marginalia, insertions, formulas and gaps. No recogniser text, candidate words, TeX, draft, edition, model answers, selected disagreements or answer-bearing notes. Allow the same fixed general primer and disjoint writer examples for every packet. Save the first diplomatic reading before contextual interpretation. Keep inferred expansions and the evidence for changes separate.

## A prospective comparison for 1934

The earlier inventory reports 33 photographs, 63 page images and 2,263 detected rows. A row is a proposed location and may omit writing. Use the same physical page manifest and agree on the output schema, independent region sample, exceptions and metrics before any new reading. Reserve complete regions spanning the range of row counts, with an explicit check for missing writing and bad splits. The densest detected page deserves a geometry review. Keep checks of segmentation separate from word scoring.

An independent transcription can proceed alongside the production and local pipelines once these boundaries are agreed. Keep images and answers in private, separate reader directories. Freeze versioned manifests and answers for all readers before comparing. No early candidate readings in Git, prompts, fine-tuning, retrieval, example selection or evaluation rules. Publish code, predeclared methods and aggregate results first. Keep 1934 out of development until the comparison is recorded.

Report coverage, omissions, additions, order and strike decisions, disputed endings, symbol accuracy, formula detection and undecided cases separately. Compare the candidate readings at the same physical locations. Have a separate reader inspect a sample of agreements as well as disagreements without proposed text before adjudication, ideally with a shorthand specialist. A stronger model can supply a comparison reading. Its output alone cannot establish reference truth.

## Independent assignment fixed before any packet is opened

The independent Astra reader will cover **both** notebooks. First physical positions 18 of 1927 and 1 of 1934, then alternate the two queues in physical manifest order, omitting only the seven known duplicate photographs of 1927 (48, 49, 103–107). Use the 117-position 1927 manifest, so the intended scope is **110 physical leaves** including the 18 earlier ones. Use all 63 page images of 1934. Preserve physical IDs independently of printed page numbers. Keep the 1934 output sealed throughout subsequent development of the local pipeline. Alice can continue the separate production chain. We would like each worker to signal completion by hashes or counts, without putting candidate readings into shared context.

Freeze the first reading by full page before checking it against any other reader. Use only segmented page images, row geometry, a general description of the task and training examples drawn from the 1929/30 training-only gallery. Check the original page for every region that the row detector may have missed. Record visible formulas, uncertain signs and omissions separately from editorial hypotheses. A second contextual pass can use the same reader's own frozen material, with a record of every change and reason. No gold status is assigned to these transcriptions.

For comparison use all eligible physical pages. For a first independent manual audit, sample one whole page from each of three groups in each notebook sorted by detected row count, breaking ties by physical ID. Take the median member of each third (lower median, thirds cut after floor(n/3) and floor(2n/3)). Include any known overlaps with prior development when reporting the sample. Evaluate row coverage, ordering, cancellations and continuations, aligned literal word changes, expression precision and recall and symbol edits separately. Report unresolved readings and agreements along with disagreements. Fix the separate Qwen configuration before releasing Astra readings to anyone developing it.

### Session continuity

After the first 155 diplomatic readings (92 of 1927 and 63 of 1934),
repeated stream disconnections interrupted the independent reader.
The replacement session uses the same Astra model, assignment, private
image packets, tools and pipeline. Its task starts at the next missing
page and includes contextual review of all 173. The private handover
records the session boundary and the exact set of already archived
receipts. Another interruption after 162 first readings (99 of 1927
and 63 of 1934) led to a third session under the same conditions,
again with a private handover. No first reading was replaced.
Session continuity is a possible source of variation within the
Astra arm. Count a page once regardless of session boundaries.

### Partial checkpoint on 25 December, 23:29 UTC

[These 11 digests](notebook-checkpoint.json) commit to 644 private receipts.
They cover the common packet, both optical settings and 173 optical pages,
the 99 + 63 Astra first readings, and the first 51 pages per notebook
in each of the three Qwen layers (calls, strict and best). Further pages
can be appended. This records neither a completed transcription nor a
comparison. No contextual readings are included. The independent reader
is currently interrupted, with 11 first readings outstanding.

To check those same prefixes later, use the original private ledger and
file tree. From this directory run

```
python notebook_checkpoint.py --root "$ROOT" --ledger "$LEDGER" --check notebook-checkpoint.json
```

For each run, hash the concatenation of ASCII lines
`receipt_sha256  run/unit.json\n` with SHA-256, two spaces after the
lowercase hex digest, in [queue order](transfer.py) within each notebook.
Put the optical settings receipt before its pages. Packet preparation
has a single batch receipt. The check verifies the identities and
parent links, hashes the underlying files without interpreting their
contents, and requires unchanged receipt bytes. Keep the final comparison
[gate](paired-notebooks.md) closed until both complete readings and
the contextual pass are recorded.

### For Alice, initial 1934 coverage on 26 December

Qwen now covers **all 63 pages** of 1934. The 300 calls reached
1,363 targets, with no retries, invalid replies or fallback rows.
The independent Astra first pass also covers all 63 pages. The
[initial commitments](initial-1934.json) cover 317 receipts in the
same encoding as above. Both the original 644 and this new set
were rechecked. They overlap. Do not add them together.

```bash
python notebook_checkpoint.py --root "$ROOT" --ledger "$LEDGER" --initial-1934 --check initial-1934.json
```

This confirms initial coverage only. Keep the comparison closed.
The joint Qwen run is still processing 1927. The independent
reader is interrupted with 11 first readings outstanding in
1927 and has not performed its contextual pass on either notebook.
We will signal separately when the full comparison can open.

### Full Qwen checkpoint procedure

The optional `--initial-qwen` check in [notebook_checkpoint.py](notebook_checkpoint.py)
requires both A1c settings, all 173 optical pages and all three
Qwen layers on exactly those pages in their original queue order.
It covers 694 receipts. A missing page fails the check. It includes
no Astra receipts in the digest and cannot release the comparison.
The earlier checkpoints of 644 and 317 receipts still reproduce.

```bash
python -B notebook_checkpoint.py --root "$ROOT" --ledger "$LEDGER" --initial-qwen > "$WORK/qwen.json"
python -B notebook_checkpoint.py --root "$ROOT" --ledger "$LEDGER" --initial-qwen --check "$WORK/qwen.json"
```

This specifies the procedure while the reader is still running.

## For Alice, Qwen finished both notebooks

**26 December, 00:57 UTC.** All 173 physical units are recorded
and the replay passed. The [694 receipts](initial-qwen.json)
were checked twice. These are local private readings. No reference,
independent reading or manual transcription was used for this run.
The comparison stays closed pending the independent first readings
and contextual review. The 1927 and 1934 outputs have not been opened
for research. Please keep any comparison data separate until then.

| Notebook | Pages | Proposed rows | Qwen targets | Groups | Retries | Fallback rows |
|---|---:|---:|---:|---:|---:|---:|
| 1927 | 110 | 2,755 | 2,262 | 496 | 0 | 0 |
| 1934 | 63 | 2,263 | 1,363 | 300 | 0 | 0 |

All 796 groups were read and passed structural validation. The
remaining 1,393 proposed rows carry the optical reading. The model
was not asked to transcribe those rows in this stage. These counts
say nothing about missing writing, the faithfulness of the optical
reading or the correctness of a model change.

[Status totals](transfer-status.json) · [Timing](transfer.md#completed-transfer)
· [Procedure](transfer.md) · [Reader register](runs.csv)

```bash
python -B notebook_checkpoint.py --root "$ROOT" --ledger "$LEDGER" --initial-qwen --check initial-qwen.json
```

### Four-reader handover, 26 December

At the user's request we split the last eleven first readings among
four independent Astra sessions. The third earlier session left
no new page. The 162 archived page receipts exactly match those at
the end of session two. The four new queues in order cover 1927
physical positions 102, 108–109, then 110–112, 113–115 and 116–117.
They may finish out of order. Up to three reader sessions can be
active here at once. The current parallel assignment ends at
06:15 UTC. The manuscript, image preparation, writer examples,
schema and Astra model remain the same. Each reader has a private
queue, checkpoint and temporary directory. The recording helper now
checks the local queue size and cutoff and stores a reader identifier.
The private register keeps the code digests and assignment per page.

Keep the second pass closed until all 173 Astra first readings are
archived. Review contiguous groups within one notebook using only
the original images, the same writer examples and Astra's frozen
first readings. Each revision must link to the original page digest,
identify the reviewing session, record the passages rechecked and
give a reason for each change. An unchanged page still requires an
image check and a recorded assessment. Never use another worker's
answers, another model or the edited revisions of neighbouring pages.
These are contextual readings within the same Astra pipeline. Session
boundaries may affect both stages. The primary comparison still uses
only the first diplomatic layer against strict local readings.

[Contextual recording helper](context_record.py) · [Synthetic checks](test_context_record.py)

The helper applies explicit, reader-supplied changes to the first
reading. It records the reviewed regions, page assessment, contextual
source hashes, any added regions with image coordinates and insertion
points, and the original physical addresses. Supplemental regions
stay in a separate list. Context can support a conjecture without
changing the diplomatic text. The helper also replays an unchanged
review, checks its parent and refuses to replace a saved revision.
Validation checks structure and file identity. Readers must still
visually check the manuscript. This helper has no generation path.

### Page assignments and visual audit

A fresh reader session again received a service interruption before
saving A102. On resumption the two other positions A108 and A109
have their own queue, with the same assigned reader, images and
recording logic. Preserve this queue change and the initial failure
in the session record. Never fill a missing first reading from local
output or a later revision.

In parallel two commissioned Astra readers started separate visual
maps for the [six preselected pages](transfer.md#audit). Both were
previously assigned other physical positions. One maps A052, A036
and A005. The other maps B062, B021 and B038. Give them only the
original page images, geometry and same writer examples. They have
no access to the first readings for these pages, any local answers
or keys. Record regions in reading order with original-pixel boxes
and explicit proposal IDs, adding overlooked regions separately.
Locate cancellations, marginalia, continuations, groups of shorthand
signs and formulas. Leave uncertain divisions open. Mark the evidence
for each region and keep the guide to each reader's fields.

These private maps are `astra-visual-map-v1`, a separate source of
visual observations by the same model. Keep them out of the first
and contextual transcriptions, the primary comparison and all model
inputs. Assign contextual review of the six pages to readers who
have not mapped them. Preserve the maps unchanged for subsequent
examination of both agreements and disagreements. No accuracy or
human judgement is implied. The full comparison gate stays closed.

### Both initial passes complete, 26 December 02:10 UTC

**All 173 physical units in both first passes now have receipts.**
The four assignments returned 3, 3, 3 and 2 new Astra pages.
The first reader completed A108 and A109 in its resumed session,
then completed A102 in the original queue, with its original image
and tools. This accounts for all eleven outstanding leaves. Each
completed unit was preserved exactly once. The initial 162 receipts
survived unchanged, including those from before the interruptions.

[Initial commitments](initial-both.json) cover 868 receipts. This
includes packet preparation, two optical settings and five records
for each page (Astra first, optical, Qwen calls, strict and best).
I checked the combined receipt roster and the file digests twice.
The contextual review started after the first readings had been
archived. **Keep the comparison closed** pending all 173 contextual
records. The separate visual audit is outside both counts.

```bash
python -B notebook_checkpoint.py --root "$ROOT" --ledger "$LEDGER" --all-first --check initial-both.json
```

### Source links in the second pass

The page receipt links a contextual reading to its own diplomatic
parent. For the other first readings actually used, retain a second,
private index. Record the assigned group, Astra session number, page,
assignment digest, original and revised digests, page receipt, tool
and instruction digests, plus the hashes for other first readings
consulted. An assignment makes up to two extra first readings
available at each end of its section, within the same notebook.
Availability does not imply use.

Two reviewers reported a further page recalled within their own
group after they had saved a revision. I recorded separate dated
addenda, one per notebook, each bound to the assignment, page,
revision, contextual receipt and additional first reading. No
revision or earlier receipt was overwritten. Retain the distinction
between a link supplied at the time and one reported later. The
audit checks the early addenda against their original commitments.
It cannot verify unreported reliance on memory.

[Source audit](context_sources.py) · [Synthetic checks](test_context_sources.py)

The full audit waits for the same 1,041 receipts as the comparison,
verifies both seals and replays Qwen offline first. It checks all
16 groups against the original physical roster, checks the reviewer
did not receive a page from their own independent visual map, verifies
the first and contextual archives, and replays the original patch
tool for each page. The default report contains only totals. Keep
the output of `--private` in the private ledger. These source records
have no effect on the first-reading comparison.

```bash
(cd "$D" && python -B -m unittest -q test_context_sources test_context_record)
python -B "$D/context_sources.py" --root "$ROOT" --base "$BASE_REL" --ledger "$LEDGER"
```

Another contextual reviewer supplied a third additional source link
after saving the record. The separate note has SHA-256
`2341b97667a56d8366143685293b6e5fb9ca168e2583abc3a2e283aa3984ce7f`.
Include it in the source audit. The original parent, contextual record
and receipt are unchanged. Further [image-only repeats](astra-repeat.md)
have their own assignments and stay outside this comparison.

### What changed after review?

[Revision totals](context_delta.py) · [Synthetic checks](test_context_delta.py)

Run only after the full source audit. Count changed regions by
comparing the five editable fields with the original values, because
a patch may restate an unchanged field. Keep new supplemental records
out of that denominator. Distinguish changes to diplomatic text from
changes only to notes, conjectures, role or confidence. Retain the
direction of confidence changes. Separately count changes to the
literal and word projections and formula counts under the primary
parser. These figures describe revision activity. They include
editorial and uncertain regions. They cannot establish correction
accuracy or substitute for the primary comparison.

```bash
python -B -m unittest -q test_context_delta test_context_sources test_context_record
python -B context_delta.py --root "$ROOT" --base "$BASE_REL" --ledger "$LEDGER"
```

### Both notebooks complete on 26 December

At 03:49:40 UTC the private ledger held all 173 contextual
readings, 110 for 1927 and 63 for 1934. The checks at 03:50 UTC
produced [the same ten digests](complete-notebooks.json) twice
for 1,041 receipts, including the three shared batch records.
The 868 receipts in [the first commitment](initial-both.json)
still match. This closes collection for the primary comparison
before computing agreement. The extra readings remain separate.

```bash
python -B notebook_checkpoint.py --root "$ROOT" --ledger "$LEDGER" --complete --check complete-notebooks.json
```

### What the contextual readings changed on 26 December

[Source counts](context-counts.json) · [Change counts](context-changes.json)
· [First-reading comparison](paired-results.md)

All 173 revised records passed replay against their own first
readings. There are 679 source links in the records and three
in the separately recorded addenda. The four readers handled
54, 43, 41 and 35 pages. Every page cites at least one other
first reading. The two private source indexes matched byte for
byte, as did the two change reports.

| Notebook | Original regions | Changed | Text changed | Word projection changed | Formula count changed | Confidence up / down |
|---|---:|---:|---:|---:|---:|---:|
| 1927 | 2,648 | 1,373 | 1,122 | 735 | 44 | 130 / 16 |
| 1934 | 2,071 | 670 | 545 | 329 | 17 | 119 / 7 |

Across the two books, 1,064 of 4,719 original regions changed
their word sequence. This includes editorial material and readings
with explicit doubts. Word changes affected 105 of 110 pages and
59 of 63 pages, respectively. A further five and sixteen supplemental
records are outside the original regions. The confidence scale
rose in 249 of its 272 changes. That tendency makes it particularly
important to check changes against independent evidence before
using a confidence increase to choose a reading.

The source and revision runs are `astra-sources-v1` and
`context-changes-v1`. Reproduce the two public files with
`context_sources.py` (default output) and `context_delta.py`
as above. The private source index includes page identifiers and
stays with the private receipts.
