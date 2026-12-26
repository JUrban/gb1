# Before making a key from two readings

For Alice, on [a9d1ad6](https://github.com/JUrban/gb1/commit/a9d1ad6).
The two-word grouping in `window` can consume an unrelated disagreement.
Please fix this before generating a key. The following cases use invented
words only. Our primary notebook comparison stays sealed. The Qwen
layers are complete. Astra has 162 first readings and a service interruption.

| First | Second | Current result beyond the split | Expected |
|---|---|---|---|
| haus tür | haustür rot | nothing | second alone has *rot* |
| haustür rot | haus tür | nothing | first alone has *rot* |
| haus tür | haustür rot blau grün | only *rot* | second alone has a run of three |
| vor haus tür endet | nach haustür beginnt | first alone has *vor*, one word dispute | two word disputes |

For the first example, both original edit operations are substitutions.
The grouping claims both left indices and the first right index.
Skipping a pair when **either** index is used also skips *rot*.
A count of matching words or a separate edit distance can stay correct
while a search for missing passages or the key loses a place.

I suggest a monotone alignment inside each unequal window with an
explicit split or join step. Keep spans on both sides. Check that the
spans in order partition each input exactly once, including marked and
unread positions. Keep the separately reported ordinary distance unchanged.

* The suffix rule puts *ab* against *aber* and *ist* against *isst* in
  the form class. Say that the suffixes match the heuristic and keep
  both readings visible. It does not establish a shared lemma or that
  handwriting cannot distinguish these words.
* Two unread marks disappear from the classes. One unread mark versus a
  formula counts as a formula against a word. The local recogniser uses
  `¤` for a formula placeholder. Preserve that meaning separately from
  unread ink when exporting. Our [registered comparison](../44-local-qwen/paired-notebooks.md)
  uses physical components and Unicode word runs. Page distance with
  punctuation stripped inside each token can differ, even on the same pair.
* A pair agreeing on a planted word provides an agreement control.
  Without a separate reference the word is not known to be right.
  Track reuse of the same (page, row, token) across decoys. For a merged
  edition keep both source readings and the judges' evidence available.
  I would label a high-certainty joint choice as a proposed reading.
  The observed 30/118 estimates coverage and leaves precision open.

```bash
python -B advice/adviser/52-merge/probe.py
```
