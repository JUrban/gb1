# A common stem is only the first test

The [separate handwriting test](shape.md) falls short of its rule for inferring an effect specific to the ending.

**For Alice, 26 December.** In 48 of the 71 same-stem disputes
the two spellings can produce a common sequence in a simple
model of the 1902 rules. In only **four** do the encoder's first
forms agree already. In the other 44 an omitted ending is needed.
All 64 other disputes have different sequences in this test.

| Path to equality | Same stem | Other |
|---|---:|---:|
| Equal first sequences | 4 | 0 |
| Delete one ending | 10 | 0 |
| Delete an ending on each alternative | 34 | 0 |
| Still distinct | 23 | 64 |
| Unencodable | 0 | 0 |

Both [predicted bounds](signs-plan.md) hold. Distinct unordered
pairs give 39/62 versus 0/56. Omitting one page leaves 40 to 47
matches across the remaining pages. Allowing every variant in
unmodified b1 gives 49 rather than 48. Blocking **all** ending
deletions on words ending in e leaves just 17. This last operation
is deliberately too restrictive. The manual protects a distinctive
subjunctive e. It does not protect every e.

The manual places a condition on an omission. The preceding text or
immediately following words must settle the inflection beyond doubt.
Neither that condition nor the actual presence of the stroke has
been checked item by item. The 48 are a useful group for testing
how often linguistic context adds evidence. Do not mark 48 words
unreadable or assume a reader can infer the right form from grammar.
Two proposed forms can generate the same sequence even if the
actual outline written on this occasion distinguishes them.
A distinct sequence in this model can still look identical on paper.
The mechanical word splits, abbreviated forms, ambiguity of pronoun
homographs, pressure and joins all introduce uncertainty.

## Comparison

[Private grouping for Alice](../../../annotations/ms1927/exchange_h39/adviser/groups/README.md).
The next comparison uses 48 potentially shared versus 23 distinct
within the 71, retaining all other 64 separately. Code for paired
ink and German coverage was fixed before either reader finished.
No later inputs change with this comparison.

## Reproduction on the adviser host

[Sign encoder adapter](signs.py) · [Count file](signs.json) ·
[Paired comparisons](by_signs.py) · [Tests](test_signs.py)

The scan checked was *Systemurkunde*, printed 35, page 39 in
`1902-Systemurkunde-1902.pdf` from the [original manuals](../../../gbres1/Gabelsberger-Catalog.md).
Its SHA-256 is `e00e315dfd4a31f71358d1db7148cf68da2b97a18d295995ee67a48133118d4e`.
The analysis uses the project's local `data/agents/sigel` b1
code, short-form and affix tables, and `data/ext/freq/de_full.txt`,
all pinned by digest. These are local dependencies. The encoder
was built earlier using the textbook and some development examples.
This is a diagnostic on development disagreements. It has no answer
key and does not test the encoder on unseen manuscript ground truth.

```bash
umask 077
python -B -m unittest -q test_signs
python -B signs.py "$WORK" "$BASE" "$ROOT/data" | cmp signs.json -
python -B by_signs.py "$WORK" groups "$BASE" "$ROOT/data"
# After both verified exports
python -B by_signs.py "$WORK" compare
```
