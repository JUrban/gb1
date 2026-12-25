# Does an authentic continuation help a local reader?

The [neighbour study](../43-lookahead/README.md) found that votes from recurring phrases often changed the wrong word. Here the reader can follow a proof beyond the physical page. A different page of the same lecture might supply equally useful terminology or merely elicit extra editing. Test the specific value of the next page, with a distant page supplying the control.

## Fixed design, before preparing prompts

Use the historical blind A1 + LMB development readings for 1929/30 fold 0. Keep only a target and its consecutive physical neighbour in that fold, excluding 58 and 59 (separate handwriting work), 89 and 90 (pilot and its neighbour), and all six reserved leaves. Target pages in order are **3, 4, 26, 27, 28, 55, 56, 60, 103, 104, 105, 106, 107, 108, 114, 115**. The eligible runs are 3–5, 26–29, 55–57, 60–61, 103–109 and 114–116. Physical adjacency need not imply continuity in the writer's argument.

* **Near** supplies the first eight nonempty initial readings from the physical successor, clipped to 960 characters. No alternatives, IDs, manual line types or page number in this extra block. **Far** rotates the same 16 blocks by eight slots. Every control source is in another eligible run. Both arms are told that the additional material may be unrelated. No other cross-page input. No context from a corrected page.
* All target rows use the ordinary blind fields only, including up to eight displayed alternatives. Keep the whole target page visible. Same fixed local Q5, seed, two slots, five rows per request, 2,048 extra tokens, and the [spacing guard](patch.md) throughout. No budget comparison, no page-only or patch arm and no use of folds 1 or 2 here. Alternate which condition starts first across pages. Retain the strict answers. Report best separately. The recogniser is a descriptive common baseline.
* Keep all predictions and source hashes private. Check every answer against its input and provenance. Freeze **both sets** before reading any scoring field. If a completion truncates, allow one retry of that request only with the same reasoning budget and a 4,096-token answer ceiling. Otherwise fail closed. Report failures. No dropping pages on the basis of outputs.

## Decision and uncertainty

Primary is strict word errors saved by near compared with far on every nonempty, non-approximate reference row, using within-row word edits. A useful result must save **at least five** errors over far, save at least ten against the recogniser and help more eligible runs than it harms against far. I predict at least five saved over far. Report per-page and pooled totals, gains and harms, formula changes, generated tokens and timing. Break out the last five eligible target rows of each page descriptively. Resample the six entire runs with replacement 10,000 times (seed 4441) for a descriptive percentile interval in word error rate points. The readings are paired, sources are reused across conditions, and these are historical development pages. Do not treat the interval as independent confirmation. A positive result could also mean the distant page actively hurt. No inference about improvement over a reader given no context.

This study uses existing data and a new question. It leaves the [first trial](results.md) and [edit-only trial](patch.md) closed, and uses no new manuscript, edition material, other readers' answers, reference words, confidence labels or adviser notes as context. No edition or default changes.

## Replication

Start with the unmodified private historical `cv/a1_lmb` directory and the [pinned local server](runtime.md). Use a new private directory named by `NEXT`. Keep it outside the checkout. The preparation step checks the checkpoint, fold manifest, held-out page lists and physical row order. Only the projected material reaches the server. Both conditions use exactly the same target page file. The second program reads that file, the instructions and the extra initial readings. It never opens the underlying recogniser JSON. The scoring program first verifies the frozen answer digests and replays all requests from cache with HTTP disabled. It then projects the original files again and compares them with the complete prepared inputs before using the references.

```bash
set -eu
umask 077
D=advice/adviser/44-local-qwen
(cd "$D" && python -B -m unittest -q test_next)
python -B "$D/next_pages.py" --data "$DATA" --out "$NEXT"
python -B "$D/next_read.py" --out "$NEXT"
sha256sum "$NEXT"/{near,far}/passes/text/answers/p*.json > "$NEXT/answers.sha256"
test "$(wc -l < "$NEXT/answers.sha256")" -eq 32
python -B "$D/next_score.py" --data "$DATA" --out "$NEXT"
sha256sum -c "$NEXT/answers.sha256"
```

Preparation yielded 22 distinct physical sources, 16 targets, 213 target rows and 48 calls per condition. A separate local template and tokenisation check, with simulated model responses in a disposable copy, counted 3,286–5,309 input tokens per request. All 96 request digests were distinct. Even the maximum retry ceiling fits within the 16,384-token slot. None of the simulated responses enter the experiment.
