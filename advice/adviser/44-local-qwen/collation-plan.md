# A local H5 control for short words that went missing

Alice is [testing a full collation pass](https://github.com/JUrban/gb1/commit/60e213e). The [local editor](editor.md) could not point at missing words at all. Test one narrow question independently on the same 16 historical development targets. Can a reader locate an unaccounted short sign and propose one insertion at the right address? Can it do so better with the right strip than with an unrelated one?

## Reader

* Project only the near strict text from the [continuation trial](next.md), all 213 rows containing letters. Number the target words and show up to one previous and one following physical row of strict text on the same page. Give no raw alternatives, editorial suggestions, reference text, reference coverage or manuscript identifiers. Never update the original pages.
* Supply the central row image and a fixed training gallery of the first two available examples per word from the original pilot gallery, additionally excluding **every page of fold 0**. Use the fixed list `die der das in zu auf ist so und von es ein eine dem den als im an sich für bei mit nicht`. Only one example remained for zu and mit. The list is fixed before counting which of the 30 known missing words it could cover. No 1927 or 1934 data, no reserved 1929/30 images.
* Each target has two presentations. Use the actual image in one. In the other rotate eligible images within the same page by half the eligible rows, rounded down, keeping the text, gallery and prompt unchanged. Shuffle requests by fixed hash. Two slots, greedy local Qwen4 Q5, 512 extra reasoning tokens and up to 512 answer tokens. One insertion at most, require a word on the list, a valid after-word offset, distinct visible ink described in the reply and certainty at least 80. The model may explicitly abstain. No substitutions, deletions, reordering or formula changes. Keep raw decisions separate from any suggested text. Record invalid suggestions and abstain. One retry at 1,024 answer tokens for truncation only. If exhausted retain an explicit failure as abstention.
* Freeze **all 426** answers before evaluating either presentation. Keep prompts, all image derivatives and replies private. Check the original hashes and the untreated baseline.

## Measurement

All 97 scored rows and 545 reference words as in the earlier evaluation. The initial text made 188 word errors, 30 of them deletions. Count the errors saved and added by insertions within the original row, with the same scorer. Also compute a ceiling by testing every allowed insertion at every position on scored eligible rows in the evaluator only. Include unscored proposal counts separately. Report unchanged, helped, harmed and net by condition, agreement at the same offset and word, and accepted suggestions. Spell out any interrupted or failed calls.

I predict fewer than five errors saved with real strips. Require at least five net errors saved from the initial 188 and at least three fewer errors than with rotated strips before considering a larger control. The rotated arm tests dependence on the specific row image. A loss there could reflect distracting ink. This is a limited study on familiar rows with a fixed vocabulary.

## Replication

Start with the paired run in `NEXT`, the four-page study's training gallery in `RUN/gallery`, the 1929/30 data tree in `DATA` and the [pinned R9700 server](runtime.md). Use a new private directory named by `COLLATE`. The two reader conditions are mixed in a single numbered sequence. The reader needs only that prepared directory. Repeating an interrupted read reuses completed requests.

```bash
set -eu
umask 077
D=advice/adviser/44-local-qwen
(cd "$D" && python -B -m unittest -q test_collation)
python -B "$D/collation.py" prepare --source "$NEXT" --data "$DATA" --gallery "$RUN/gallery" --out "$COLLATE"
python -B "$D/collation.py" read --out "$COLLATE"
sha256sum "$COLLATE/frozen.json" > "$COLLATE/answers.sha256"
python -B "$D/collation_score.py" --source "$NEXT" --data "$DATA" --gallery "$RUN/gallery" --out "$COLLATE"
sha256sum -c "$COLLATE/answers.sha256"
```

[The evaluator](collation_score.py) checks the rating, offset, allowed word and a nonempty evidence field. The latter is a structural requirement. It cannot certify that the model really saw a separate sign. It also checks the paired inputs, complete cached request replay, gallery, original paired run and initial counts. A single inserted word changes edit distance by at most one, so the evaluator can stop searching for a better insertion on a row after the first improvement. The original, unchanged row is always an option.
