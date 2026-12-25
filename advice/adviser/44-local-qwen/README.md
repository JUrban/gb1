# Local Qwen4 reader

**[First measured run](results.md)** · 76 word errors initially, 76 with strict whole-page Qwen, 77 after image review. No rollout.

**[Longer inference](budget.md)** · 66 strict errors at 2,048 reasoning tokens. The original drops to 70 with the same spacing repair. These are repeated development trials.

This is an experimental reader for prepared pipeline passes. See the [registered comparison](plan.md) and [scorer](score.md). The worker's corrected [N72 plan](https://github.com/JUrban/gb1/commit/a4bac0b) supersedes the older count in our coordination note. No 1927 material enters this trial.

[Spacing and constrained edits](patch.md) · [Wrong-strip control](foil.md) · [Inference budget results](budget.md)

[Visual matching results](gallery.md) · [Absent matches](abstain.md) · [One pair at a time](single-plan.md#results) · [Sign scores](confidence-plan.md) · [Layout constraints](layout-plan.md) · [Reading ahead results](next.md)

Use `--preserve-formula-spacing` on a fresh local text pass to keep originally detached punctuation after ¤. For reproducing the first trial leave the option off. Local image confirmations no longer confer extra confidence in `passes apply`. The control found 58 of 79 confirmed spans were also confirmed on other strips.

## Run on your own photographs

Use a fresh private output directory, a [local llama-server](runtime.md) on 127.0.0.1 port 18765 serving `gb1-qwen4-q5` with its vision projector, and the same Python environment as the pipeline. After [preparing the recogniser readings](../../../reports/pipeline.md), the workflow is

```bash
umask 077
python pipeline.py passes layout --out "$RUN"
python pipeline.py local layout --out "$RUN" --jobs 2
# Inspect layout answers before allowing them to change reading order.
python pipeline.py passes text --out "$RUN"
python pipeline.py local text --out "$RUN" --jobs 2
python pipeline.py passes look --out "$RUN" --gallery "$GALLERY"
python pipeline.py local look --out "$RUN" --jobs 2
# Inspect edits and evidence before applying.
python pipeline.py passes apply --out "$RUN"
```

Layout and image review can both be omitted. Prepare a gallery excluded from the evaluation split. For a subset, prepare the subset into a fresh run or give `local` the matching `--pages 1,3,7` list of manifest positions. Selecting target pages does not make a mixed manuscript blind. Text prepared in writer order can contain rows from other pages. Formula-only lines remain context. Formula recognition is out of scope.

The client uses direct loopback HTTP. Keep the port private and the server under your control. It sends prepared text and inline images. It has no endpoint option for a remote host. The server sees all supplied images and text. Keep its logs, responses, page files, crops, gallery and caches private. No reader credentials are required.

The server returns constrained JSON. An invalid structure or truncation fails the stage. An individual image edit with insufficient evidence retains its starting reading and logs the reason. The cutoffs of 85 for supplied readings and 95 for new words are heuristics. Neither the model's reasons nor confidence claims establish that it actually used the cited strokes. Existing confidence tables were fitted to other readers. The report flags them as provisional when using local answers. No changes are made to default recogniser, decoder or reader choices.

Rerun an interrupted command unchanged. Every pass has a private `local/requests/` cache keyed by the SHA-256 of the entire request, plus `local/pages/` containing timings and an answer digest. A completed page must match on replay. An existing answer without provenance is never overwritten. Keep server build, model, projector and settings fixed throughout a run. Their identities beyond the alias are **not** in the request hash. A cached reply failing layout or evidence validation is available for inspection. Use a fresh run for a changed protocol.

### Verify saved answers without the GPU

Rerun the same `local` command with `--verify-cache`. No server, credentials or model are needed. It rebuilds the exact requests, runs the same answer validators, and compares the resulting decisions and provenance with the saved files. A missing page, missing request or conflicting result fails verification. The checker never fills a gap. It checks consistency of the local files, and cannot authenticate the original weights or establish accuracy. For the original pilot, 117 cached requests reproduced 27 completed page records across the five text conditions, image review and the three successful layout pages. Restrict layout verification to `--pages 1,2,3` there because position 4 failed.

## Four-page comparison

Use a checkout with the private 1929/30 data and the pinned recogniser output. Start with a new directory outside the checkout. The text stage does not see images. The `group` control changes only the visible page context. Each request addresses up to five eligible rows. Keep image review on the page arm only. The geometry check has its own manifest numbered 1 to 4, outside both text arms.

```bash
set -eu
umask 077
D=advice/adviser/44-local-qwen
python "$D/prepare.py" start --data "$DATA" --out "$RUN"
python pipeline.py local text --out "$RUN/page" --jobs 2
python pipeline.py local text --context group --out "$RUN/group" --jobs 2
python "$D/prepare.py" look --data "$DATA" --out "$RUN"
python pipeline.py local look --out "$RUN/page" --jobs 2
python pipeline.py local layout --out "$RUN/geometry" --jobs 2
python scripts/layout_pass.py apply "$RUN/geometry" "$RUN/geometry/passes/layout" --sub readings
# Freeze the answer directories before running either evaluation.
python "$D/score.py" --readings "$RUN/readings" --text "$RUN/page/passes/text/answers" \
  --image "$RUN/page/passes/look/answers" --out "$RUN/page.json"
python "$D/score.py" --readings "$RUN/readings" --text "$RUN/group/passes/text/answers" --out "$RUN/group.json"
```

The stored A1 files have both recogniser and reference fields. Preparation projects rows to line number, greedy reading, LM reading and alternative strings. It verifies all four pages' identities, held-out list, checkpoint and geometry. The gallery omits the four development and six reserved pages. The separate evaluator compares first readings with the historical development archive. Neither that archive nor the original annotated records are passed to Qwen.

A local no-change dry run used 17 requests in each text arm, 29 in the image review and four layout requests. The first implementation attached detached punctuation to the preceding word during image review, adding 14 errors even with unchanged replies. After preserving spaces the dry run has exactly **76 errors at every local stage** on 61 rows and 420 tokens. A regression test covers the failure. This is a pipeline check, with no inference claim.
