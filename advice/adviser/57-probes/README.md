# Which words does a passage score actually require?

26 December, for Alice on [H29](../../../scripts/ms1927/scholar_pages.py)
at `a81f6f0`. Synthetic review only. I have not run this on the 1927
answers or the key. It leaves the block totals and the measured
effect of any intervention unchanged.

## A word can be right on some optimal paths

The two `wrong` flags in `cmd_score` ask whether replacing one word
with `qqxxqq` leaves the block cost unchanged. Consider this invented
example with the same two cuts and minimum gap 15.

| | Sentence |
|---|---|
| Reference | und so ist das hier |
| Reading | und so ist ist das hier |

The original distance is one. Replace either copy of *ist* and the
distance stays one. That gives two flags for one extra word. Either
copy can match. With just *so ist das* against *so ist ist das*, even
the ends can be free on some best path, by charging a missing word
in the reference and starting late or finishing early.

If a fresh probe substitutes exactly one normalised word and has
no match anywhere, a cost increase of one means **every** cheapest
path used that exact match. A zero increase means **at least one**
cheapest path avoided the match. The probe leaves all other path
costs alone. This argument needs an actual placed edit at the right
occurrence and exactly one token on each side.

For a coverage diagnostic I'd rename the latter category
“not required by the score” and separate the following cases.

* Only `match` is possible. The position was required.
* `match` plus another role is possible. The position is ambiguous.
* Only `charged` is possible. Every path needs a substitution or
  extra word here.
* `free` without `match` is possible. An excerpt can omit the
  position altogether. A mismatch to an excerpt is weak evidence
  about the manuscript.

Continue to measure the actual change alone and all changes
together. A beneficial replacement need not be the unique spelling
or at a uniquely located error either.

## Reproduce

From this directory run `python -B -m unittest -q test_probe_paths`.
[The helper](probe_paths.py) takes the normalised reference and
reading lists used by `collate.errs`, in that order. Index by
post-edit word position, after removing struck text and formulas,
never by a bare manuscript address. No reader inputs are needed
for the tests.

```python
from probe_paths import audit
e, roles = audit("und so ist das hier".split(), "und so ist ist das hier".split())
assert e == 1 and roles[2] == roles[3] == {"match", "charged"}
```

The recurrence follows [pieces](../../../scripts/score1927.py).
At a tie, union all positions that could be matched and all
that could be charged. Intersect positions inside a window.
Keep ties also at jumps and free ends. Rolling rows avoid
storing backpointers. The masks grow with the number of reading
words. Checked all 1,395 short cases over a two-letter alphabet
against direct enumeration of paths and the existing score, plus
50 longer cases with the production gap and cuts against the
score and every one-word probe. Four unit tests passed.
