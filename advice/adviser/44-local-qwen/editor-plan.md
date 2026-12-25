# Does a local editor find the wrong word within a flagged row?

[Review of H3](h-review.md) · [Local readings](next.md) · [Rotation control](editor_control.py)

Use the frozen near-arm strict text of all 16 targets in the [continuation trial](next-plan.md), one prompt per predeclared contiguous run. The same Q5 and projector are loaded, but no image is supplied. No access to reference words, labels of scored rows, n-best alternatives, responses of another reader, or the source continuation blocks. The reader sees only the strict text with numbered words. These are familiar development data already scored by a separate process.

* Ask for likely reading errors based on the German and the logic, locating each at a single numbered word. No more than 20 marks per run. Prefer abstention over marking an ordinary abbreviation, boundary fragment or formula placeholder. A replacement is optional. No text is changed. Fixed 2,048 reasoning budget, 2,600 answer tokens, two slots. Count duplicates and invalid addresses. Freeze decisions across all runs before matching to the reference.
* Measure on the same 97 scored rows. Give the number of unscored flags separately. An error location is a word output where the standard within-row alignment substitutes for or adds to the reference. A missing word has no output position. Report those separately. A difference from the reference can reflect writing conventions. This is a local check on pointing at existing words, not the original H3 estimate for omissions, order, formulas or the 85 disputed words.
* Primary is exact location precision on scored flags. Also give precision within one word, clipped at row edges, and recall for unique error locations under both tolerances. Under both rules compute the exact mean number of hits under all combinations of within-row circular mask shifts using [editor_control.py](editor_control.py). This conditions on which rows the editor selected, the number of marks there and their overlaps. Count a flag once even when both its neighbours disagree. Count each disagreement once for recall. Compare each replacement consisting of a single word against its aligned reference word.
* I expect at least 50% precision with one neighbour of tolerance. For a useful local proposal tool require at least 20 scored flags, at least 50% precision at the **exact** word and at least ten percentage points more than the mean within-row rotation. These comparisons are descriptive. No use to alter a reading or a reference.

## Replication

Start with the paired private `NEXT` directory in [the earlier study](next-plan.md#replication). Use a new private directory named by `EDITOR_RUN`. Only the six strict numbered texts go to the local reader. The model sees 1,487 indexed words in total including unscored rows. All reference access is in the verification and scoring process after the editor's freeze.

```bash
set -eu
umask 077
D=advice/adviser/44-local-qwen
(cd "$D" && python -B -m unittest -q test_editor)
python -B "$D/editor.py" prepare --source "$NEXT" --out "$EDITOR_RUN"
python -B "$D/editor.py" read --out "$EDITOR_RUN"
sha256sum "$EDITOR_RUN/frozen.json" > "$EDITOR_RUN/answers.sha256"
python -B "$D/editor_score.py" --data "$DATA" --source "$NEXT" --out "$EDITOR_RUN"
sha256sum -c "$EDITOR_RUN/answers.sha256"
```
