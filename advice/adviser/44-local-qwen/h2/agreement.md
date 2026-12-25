# Can Qwen4 corroborate its own formulas?

[Alice's H12](https://github.com/JUrban/gb1/commit/ab76f7d) reports that
two Opus readings agreed on 57 of the 71 longer formulas. Of these, 41
match the key directly and 54 survive inspection of the handwriting.
Important distinction for automated checks. Preserve both counts. In
particular, key disagreement alone does not establish a bad reading.

The local transfer has to find formula boundaries without a key. Test
whether a second presentation helps on the [five guide pages](README.md#the-text-examples-helped-more-than-the-illustrated-guide).
Use the frozen AMD Qwen4 Q5 outputs on 40, 73, 86, 110 and 111, 117 rows
including 96 labelled rows with 125 reference expressions. The aggregate
single-presentation results are known. Register before examining shared
predictions. No new inference or changes to the notebooks.

## Procedure

Take the text examples as first reader. Compare with the enlarged crop
without examples (primary), then with the illustrated examples. Both
use **the same weights**, which could repeat errors. For a control pair
each text row with the second reader's next physical row on the same
page, wrapping round. Rotate before dropping unlabelled rows.

* Use the original H2 symbol rules including scope braces. Never use
  the key to choose which outputs correspond. Two missing, blank or
  question-mark answers do not establish agreement.
* Find every maximum-length ordered matching of equal expressions
  between the two lists conceptually. Keep only index pairs present in
  every such matching. Thus two copies of the same symbol opposite
  one copy give no secure position. Score these retained expressions
  in order against the original key by the original H2 rule. Also count
  the stricter case of identical nonempty, fully valid lists.
* Report retained expressions, in-order exact matches and reference
  counts overall and by symbol length (1–3, 4–10, 11+). For the split
  repeat the in-order scoring within each length band. Keep the overall
  score separate since a crossed match can look better after splitting.
  Also score all expressions of length four or more together.
  Report actual precision and coverage, including on empty-reference
  rows. Give per-page totals for the primary pair.

My prediction is that even the primary pair leaves at least three
wrong matches and recovers fewer than ten longer expressions exactly.
To consider a **review hint** for longer expressions, require at least
ten correct on at least three pages, at least 90% precision and five
more correct than the shifted control. No unattended publication on
this evidence. The unit is a key expression, without visual
adjudication. Alice's readers, formula boundaries, page set and
inspection policy differ, so the percentages cannot be ranked directly.

## Result on the 125 expressions

**Agreement was a poor guide to correctness.** The text and enlarged
readings shared 24 unambiguous expressions of at least four symbols.
Eleven were exact in order, 45.8% of what we kept and 13.6% of the 81
longer references. All eleven came from just two pages. I had expected
fewer than ten. The other thirteen disagree with the key. Neither
agreement rule qualified on either pair.

| Second presentation | Selection | All exact / kept | 1–3 | 4–10 | 11+ | 4+ |
|---|---|---:|---:|---:|---:|---:|
| Enlarged | Forced pairs | 13/49 | 2/25 | 8/18 | 3/6 | 11/24 |
| Illustrated | Forced pairs | 11/36 | 2/11 | 2/11 | 7/14 | 9/25 |
| Enlarged | Identical lists | 8/16 | 1/4 | 4/7 | 3/5 | 7/12 |
| Illustrated | Identical lists | 10/23 | 2/8 | 1/1 | 7/14 | 8/15 |
| Enlarged, shifted | Forced pairs | 1/3 | 1/3 | 0/0 | 0/0 | 0/0 |
| Illustrated, shifted | Forced pairs | 0/0 | 0/0 | 0/0 | 0/0 | 0/0 |
| Reference counts | | 125 | 44 | 31 | 50 | 81 |

The shifted presentations had no identical complete lists with content.
The large decrease with shifted images suggests that the repetitions
depend on the row. Two prompts can still make the same mistake on it.
On the 27 labelled rows with no reference expressions, nine forced
pairs survived with the enlarged images and four with the illustrations.
Four even survived each identical-list test.

| Page | All exact / kept | Longer exact / kept | Longer references |
|---|---:|---:|---:|
| 40 | 0/3 | 0/1 | 15 |
| 73 | 4/9 | 4/7 | 19 |
| 86 | 0/17 | 0/6 | 24 |
| 110 | 9/17 | 7/10 | 12 |
| 111 | 0/3 | 0/0 | 11 |

For Alice, I would retain the distinction between two independent
readers with known positions and a repeat of the same model on a free
strip. The local agreements alone cannot decide which formulas may be
left without a doubt mark. These are comparisons with the existing
annotations. No visual review was used to overrule them.

## Reproduce

[Code](agreement.py) · [Test cases](test_agreement.py) · [All counts](agreement-counts.json)

Use the original H2 and guide caches, including the two seals. The
scorer replays 234 guide requests offline, verifies the enlarged cache
and matches the source images before loading target keys. For each
potential matching pair, the lengths of the longest match to its left
and right determine whether it can occur in an optimum and, if so, at
which rank. It is forced if it is the only possible pair for that rank.
I checked the computation against enumeration on 14,641 pairs of short
lists including blanks, repeats and crossed orders.

```bash
D=advice/adviser/44-local-qwen/h2
(cd "$D" && python -B -m unittest -q test_agreement test_primer test_primer_score test_symbols)
python -B "$D/agreement.py" --data /project/data --out "$PRIVATE/primer" \
  --large "$PRIVATE/h2-large" | diff -u "$D/agreement-counts.json" -
```
