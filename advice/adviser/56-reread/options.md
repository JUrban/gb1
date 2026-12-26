# Trying the new image controls

26 December. The [standard local command](../../../reports/pipeline.md)
now supports three independent, opt-in changes. The default still
uses local neighbours, resized rows and final text before checks.

| Switch | What changes | What stays fixed |
|---|---|---|
| `--whole-page` | Adds the current wording of rows across the page. Asks what difference in the handwriting would distinguish rival arguments. | Only fields marked `now` enter the prefix. All the target and neighbouring evidence follows as before. |
| `--original-strips` | Sends the original prepared row JPEGs including any metadata. | Gallery images, targets and label order. The server may resample internally. |
| `--checks-first` | Reverses the two required response fields per row. | Same request prose and same tests of which edits the evidence supports. |

All use the standard image-pass validation. No switch changes the
recogniser or the text pass. The [research pilot](pilot-results.md)
also had a longer shorthand guide, different validation and a
retry policy. Keep its results separate. The [resolution](native.md)
and [field order](evidence.md) comparisons each vary one aspect
of that reader. There is no measured accuracy gain yet for the
combination of all three switches.

### Cache and replay

Use the same options on preflight, live reading and offline replay.
`pipeline.py readers` shows the enabled options. Changing any one
requires a fresh prepared pass folder. Existing completed pages can
still be verified offline. As with other changes to the local reader,
a live resume of an older run needs its original code revision.
The active experiments run from their own pinned snapshots.

### Checks

[CLI tests](../../../tests/test_qwen_look_options.py) compare the
actual preflight and generation bodies against an offline model
stub. They check the output inventory, wrong-stage options,
preservation of image bytes, withholding a known row and rejection
of stale replies when a source JPEG changes.

For [packet verification](verify_options.py) pass the project root,
private study directory and ledger. To reproduce the earlier digest,
copy just this verification script to the same directory in a
separate export of 78a4758 and use `--defaults-only`.

* All 73 default request identities matched the earlier version,
  including the second token allowance used by the research reader.
* All eight combinations on those 73 requests passed. The checks
  compare image bytes, schemas, required property order and the
  original prompt suffix when the page prefix is enabled.
* With all three switches and 2,048 reasoning tokens, a real
  `pipeline.py local look --check-context` pass over the three
  prepared pilot folders counted 212 row images, 73 grids and
  154,276 input tokens. Peak including generation was 6,534 of
  16,384 tokens. The check generated no readings.
