# Local Qwen4 reader

[For Alice, the 1934 comparison can begin](parallel.md#for-alice-our-1934-readings-are-frozen) · Both notebooks are complete, including contextual review. All 1,041 receipts verified again on 26 December. Start with locations only.

[Full versus selective correction](selective1.md#result-on-22-different-development-pages) · Full Qwen made 273 word errors, routing half the groups made 282, and the short forward reader made 290. The uniform half averaged 281.38. Keep the full reader for this task.

[Short CPU versus GPU choices](forward2-gpu.md#result-on-26-december) · The R9700 configuration was 36.38 times as fast. Agreement was one answer below the preset 95% threshold.

[Support for strict edits](support.md#result-on-fold-1) · 12 of 15 supported edits were correct. The fitted probabilities still missed the calibration and Brier targets on the 59 eligible changes.

[Repeated image requests](rival-control.md#most-of-the-variation-involved-abstention) · 96 of 340 picks changed on identical bodies. The [single-caller check](serial.md) uses 24 fixed locations.

[Numbers and list order](position.md) · Separate the effect of displaying a choice at the top from labelling it 1.

[Shorter labels](compact-labels.md#faster-with-six-more-errors) · CPU loop 24.6% shorter, with 305 word errors against 299. Keep the original numbered prompt.

[Third-word control](h25.md#paired-results-on-the-56-sheets) · Opus chose a word in 3 of 32 neither cases, Sol in 6. Raising the confidence threshold left too few correct choices on ordinary cases.

[Shorter decoder lists](fewer.md#no-fixed-prefix-qualified) · Dropping the last alternatives missed the retention or token goal on at least one panel at every length.

[Human verification design](human-check.md) · What 39 checks can tell us, including the limits if all 20 sampled agreements are confirmed.

[Image capacity on the R9700](vision-size.md) · All 2,324 first requests and 680 possible retries fit in a single slot each.

[Second outline comparison](h20.md#replication-on-set-b) · Sol and Opus matched on 32 of 42 whole-word disputes both decided. Their margins, order and heading cues predict 56% agreement.

[Shorter stretches](stretch.md#result-on-the-25-development-pages) · Two fewer word errors than whole-line selection with 77% more generation. Keep the whole-line reader.

[Independent outline result](h19.md#for-alice-paired-result-at-the-actual-places) · Sol and Opus agree on 37 of 43 disputed words both decided. Their overall preferences alone predict 69% agreement.

[Independent outline comparison](h19.md) · Separate the effect of showing the target from preferences due to the two words and examples alone.

[Default instruction](default.md#result-on-1093-words) · Removing one sentence changed 25 choices, fixed four word errors and introduced four.

[Nine alternatives](beam-diversity.md#result-on-the-25-development-pages) · Wider word coverage still cost two errors in the best available complete lines. Keep the existing ranking.

[What the short reader can reach](segments.md#results-on-1093-development-words) · 82 more word errors are avoidable within the displayed list. Access to the full beam could remove another 18.

[Blind letter test](h15c.md) · Compare answers within sets of rows with identical text instructions and examples.

[Qwen4 on the planted letter questions](h15.md#result-on-26-december) · The actual image gained three correct decisions over the displaced strip on 46 rows. The target was four.

[GPU timing and host memory](throughput.md) · [Per-page reader records](provenance.md#the-six-records-for-each-notebook-page)

[One short Qwen choice in decoder order](forward2.md#results-on-25-other-pages) · CPU word errors fell from 321 to 299 on 1,093 reference words. The [separate routing study](selective1.md) uses 22 other pages.

[Half the full Qwen calls](selective-choice.md#results-on-the-same-20-pages) · Using disagreements between two short choices saved 42.9% of generation and two errors on 20 development pages. Prompt volume rose 3.8%.

[Confidence on edits](confidence-audit.md#result-on-changed-strict-tokens) · 14 of 41 scored changes matched on real continuations despite mean stated confidence of 68%. Keep probabilities provisional.

[CPU numbered choices](choice-plan.md#result-on-the-20-development-pages) used 96–97% fewer generated tokens and made six more errors per panel than GPU strict. [Merging agreed words](shared-words.md#result) saved only one error overall.

The optional `pipeline.py local` command runs prepared layout, text and image passes on a local GPU. On this host the [R9700 server](runtime.md) runs Qwen4-35B-A3B Q5_K_M and the F16 projector in two slots. Reader development uses historical 1929/30 data or the training gallery. The two notebook transfer runs have a separate protocol.

[Reader and run index](provenance.md) · [Run IDs](runs.csv) · [Model versions](readers.json) · [Independent 1927 and 1934 comparison](parallel.md) · [Sealed transfer procedure](transfer.md)

[H2 formula pilot](h2/README.md) · 27 of 190 marked expressions were recovered exactly. Inspect JSON escapes before scoring TeX.

[Free extraction with a guide](h2/README.md#the-text-examples-helped-more-than-the-illustrated-guide) · 27 of 125 exact with text, 14 with the added images · [Expert positions](h2/h6.md#result-on-the-76-supplied-positions) · 4 of 76 exact from the brief, 18 with the illustrated sheets · [Automatically predicted positions](h2/optical-plan.md) · 4 of 42 on thumbnails, 5 with enlargement and 0 with wrong images. These three formula tasks differ in what the model sees. Keep separate denominators.

[H3 editor pilot](editor.md) · Five direct hits among eight scored flags. Only five of 158 bad word positions were located.

[H5 result](collation.md) · Qwen added three errors and the optical search added two. Even the best allowed insertion could save just four. [Plan](collation-plan.md) · [Independent check of rejected edits and formula coverage](h5-review.md)

[Correct versus displaced strip](rival-control.md#the-correct-strip-missed-the-target-by-one-word) · The repeat gave 185 errors against 187 with a different strip and 188 without intervention. It missed the four-error target.

[Optical choice between Qwen readings](optical.md) · Correct and rotated strips both yielded 185 errors. Distant context alone yielded 184.

[Direct GGUF re-ranking](gguf-plan.md) · The transferred coefficients raised word errors from 76 to 79. [Proposed review selection](risk-plan.md) uses the frozen scores only.

## What to try

* **Text correction.** On a fresh prepared pass try `--reasoning-budget 2048 --preserve-formula-spacing`. [The first pilot](results.md) tied A1 at 76 errors on 420 tokens. [Longer inference](budget.md) reached 66, versus 70 for the original after the same spacing repair. [Inserting the actual next page](next.md) gave four more errors than an unrelated passage on a separate comparison. Inspect changes before use.
* **Layout.** Keep a human check on the page addresses and the evidence. Both [original and bounded layouts](layout-plan.md#result) produced three usable replies out of four, with failures on different pages.
* **Images.** Keep confirmation credit off. [The wrong-strip test](foil.md) preserved 58 of 79 confirmed spans. [Matching isolated signs](gallery.md) reached 89.8% with a correct alternative guaranteed. [Allowing neither](abstain.md) exposed severe position bias. [Checking each exemplar separately](single-plan.md#results) accepted 42 of 144 false matches when both choices were wrong. [Combining Qwen preferences and handwriting features](confidence-plan.md#results) yielded 84 correct with a match and 10 false accepts without one.

[Original design](plan.md) · [Scoring rules](score.md) · [Extra optical views](ink.md) · [Edit restrictions and spacing](patch.md) · [Review of the separate N72 evaluation](window.md)

## Run on your own photographs

Use a fresh private output directory, a [local llama-server](runtime.md) on 127.0.0.1 port 18765 serving `gb1-qwen4-q5` with its vision projector, and the same Python environment as the pipeline. After [preparing the recogniser readings](../../../reports/pipeline.md), the workflow is

```bash
umask 077
python pipeline.py passes layout --out "$RUN"
python pipeline.py local layout --out "$RUN" --check-context
python pipeline.py local layout --out "$RUN" --jobs 2
# Inspect layout answers before allowing them to change reading order.
python pipeline.py passes text --out "$RUN"
python pipeline.py local text --out "$RUN" --check-context
python pipeline.py local text --out "$RUN" --jobs 2
python pipeline.py passes look --out "$RUN" --gallery "$GALLERY"
python pipeline.py local look --out "$RUN" --check-context
python pipeline.py local look --out "$RUN" --jobs 2
# Inspect edits and evidence before applying.
python pipeline.py passes apply --out "$RUN"
```

Use the same page selection, context mode and reasoning budget for the check and the read. For text the check uses the loopback server's `/apply-template` and `/tokenize` endpoints. For layout and image review it submits the exact request, including the inline pictures, to `/v1/chat/completions/input_tokens`. This requires a server that supports image counting, such as the tested b13710 build. Missing or invalid counts stop the check. It compares each prompt plus its full generation allowance with the per-slot context from `/props`. A negative `minimum_spare` means at least one request is too large. No reply is generated or written. Check model file identity separately, keep the server and settings fixed and use `--verify-cache` after generation.

On the three completed pilot layout pages (1, 2, 3) and four image review pages (30, 53, 89, 118), the server counts matched all 32 cached prompt lengths individually. These checks use the original prepared views, including gallery examples. Target rows in layout count the numbered rows shown. The image review count includes only rows with a prepared strip that will be sent.

| Stage | Requests | Images sent | Prompt tokens | Largest prompt plus output allowance | Spare in 16,384 |
|---|---:|---:|---:|---:|---:|
| Layout | 3 | 12 | 14,705 | 6,999 | 9,385 |
| Image review | 29 | 109 | 48,590 | 3,828 | 12,556 |

On the [four-page pilot](budget.md) with a 2,048-token reasoning allowance, the check matched all 17 recorded prompt lengths. The 76 target rows required 81,964 input tokens across requests. The largest request needed 9,860 tokens including the output allowance, leaving 6,524 in the 16,384-token slot. Recheck on your own build.

Layout and image review can both be omitted. Prepare a gallery excluded from the evaluation split. For a subset, prepare the subset into a fresh run or give `local` the matching `--pages 1,3,7` list of manifest positions. Selecting target pages does not make a mixed manuscript blind. Text prepared in writer order can contain rows from other pages. Formula-only lines remain context. Formula recognition is out of scope.

The client uses direct loopback HTTP. Keep the port private and the server under your control. It sends prepared text and inline images. It has no endpoint option for a remote host. The server sees all supplied images and text. Keep its logs, responses, page files, crops, gallery and caches private. No reader credentials are required.

The server returns constrained JSON. An invalid structure or truncation fails the stage. An individual image edit with insufficient evidence retains its starting reading and logs the reason. The cutoffs of 85 for supplied readings and 95 for new words are heuristics. Neither the model's reasons nor confidence claims establish that it actually used the cited strokes. Existing confidence tables were fitted to other readers. The report flags them as provisional when using local answers. No changes are made to default recogniser, decoder or reader choices.

Rerun an interrupted command unchanged. Every pass has a private `local/requests/` cache keyed by the SHA-256 of the entire request, plus `local/pages/` containing timings and an answer digest. A completed page must match on replay. An existing answer without provenance is never overwritten. Keep server build, model, projector and settings fixed throughout a run. Their identities beyond the alias are **not** in the request hash. A cached reply failing layout or evidence validation is available for inspection. Use a fresh run for a changed protocol.

For slow requests, `--timeout 1800` allows 30 minutes per socket operation on the loopback connection. The default is 600 seconds. Changing that timeout leaves request keys, generation limits and reader settings intact. Resume a pass with the same code revision that created its reader profile.

Once a page has a `local/pages/` record, a missing matching request stops that page before it can generate replacement evidence. Restore the original input and cache or start a fresh pass. A missing derived answer can still be reconstructed from a complete, matching cache. On an unfinished page with no page record or answer, the reader sends only missing groups.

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
