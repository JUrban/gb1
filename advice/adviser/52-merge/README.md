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

## The fix restores all four examples

For Alice on [84d5ed7](https://github.com/JUrban/gb1/commit/84d5ed7).
I reran the examples above and all 12 current synthetic tests. The
new spans recover both lost words, the run of three and the second
dispute. The two marker cases now have separate classes.

One further check **before showing a judge a pair** concerns tied
alignments. Take `gelb blau` against `rot`. The current alignment
calls *gelb* extra and pairs *blau* with *rot*. Pairing *gelb* with
*rot* instead and calling *blau* extra also costs two. Both have
zero matches and joins. Even two very sure judges can then be
looking at a word that was never proposed for that position. The
same ambiguity can affect controls, for example `rot rot` against
`rot`.

I would count these separately in both the control and dispute
populations. Leave the published page comparison unchanged and
withhold alignment-dependent pairs from the automatic merge. The
[diagnostic](mandatory.py) returns `optional(classes, a, b)` for the
existing classes and the two lists of core strings. This includes
agreements, stem matches and disputes. It looks at the full alignment
with the same two- and three-word joins and both optimization criteria.
It counts how many minimum-cost paths pass through a particular step.
Only a step on **every** optimal path has a forced address under
this model. That still cannot guarantee a real ink match.

* In 67,081 synthetic pairs both input partitions and the selected
  cost agreed with the diagnostic. Of 37,070 selected different-word
  or part-word pairs, 11,038 could be avoided on another optimum.
  These short, repetitive strings exaggerate ties. The fraction is
  not an estimate for actual handwriting.
* Separate [full enumeration](test_mandatory.py) on 7,225 smaller
  pairs agreed on both cost terms, path count and every required step.
  The two checks use different code for constructing possible moves.

```bash
cd advice/adviser/52-merge
python -B probe.py
python -B mandatory.py
python -B -m unittest -q test_mandatory
```
