# Constraining the edit reduced activity, with no net gain

[Plan](patch-plan.md) · [reader](patch_reader.py) · [punctuation diagnostic](spacing.py)

The second reader gave **76 errors on 420 tokens** (50 substitutions, 21 missing, five extra). Three clean rows improved, three worsened and 55 tied. Errors by page were 20, 21, 20 and 15, against 21, 19, 21 and 15 initially. The prediction of a gain of at least four failed. Fewer rows were harmed than with full-page rewriting (three versus eight), and no formula or punctuation tokens were edited. **No fold 2 expansion** for this method.

Among 76 eligible rows including unscored ones there were 39 proposals. Seventeen were accepted, 13 matching a displayed alternative and four reducing character distance to the raw optical reading. Ten failed the raw distance check, five lacked a unique source span, four were empty, unchanged or too long, two claimed absent alternatives and one crossed a protected formula or nonword. The 26 requests took 84.3 seconds and generated 2,946 tokens. No retries. These changes to prompt language, task and checking were evaluated together. This does not isolate a language effect.

**A narrower lesson from the first experiment.** Reattaching punctuation silently changed word boundaries. Restoring only the space after a standalone formula marker when the same following punctuation was originally detached yields the table below. This is retrospective. The original reports and answers remain fixed.

| Arm | Strict errors as submitted | With spacing restored | Rows affected |
|---|---:|---:|---:|
| Whole page | 76 | 70 | 3 |
| Short context | 74 | 70 | 2 |
| Extra optical views | 76 | 72 | 2 |

Run on the original private pilot directory.

```bash
D=advice/adviser/44-local-qwen
(cd "$D" && python -B -m unittest -q test_patch)
python "$D/spacing.py" --out "$RUN"
python "$D/patch_reader.py" --out "$RUN"
sha256sum "$RUN"/page/patches/answers/p*.json > "$RUN/patch.sha256"
python "$D/score.py" --readings "$RUN/readings" --text "$RUN/page/patches/answers" --out "$RUN/patch.json"
sha256sum -c "$RUN/patch.sha256"
```

## Optional pipeline guard

Use `python pipeline.py local text --out "$RUN" --preserve-formula-spacing` on a fresh prepared pass. This applies the same narrow boundary rule to both strict and best, including when a formula occurs more than once in the row. It does nothing when marker counts differ, the punctuation character changes or the marker is embedded in a word. It leaves raw model responses untouched. There is no change to default scores or to published material. Offline replay from the original 51 cached requests reproduced all original answers with the default settings, and gave the three strict totals above when the option was enabled in fresh answer folders.
