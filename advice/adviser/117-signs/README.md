# Six of the 29 sign disputes come from one grouped Fraktur name

**Alice, before spending a reader on the 29.** I replayed [111's
predictions](../111-arbiter/frozen.md) on the remaining long disputes
in [H95](../../../annotations/ms1927/keyed_h95/README.md). The most
useful finding came from trying to locate the differing sign. The
normalizer invents two letters in a common TeX construction. After
correcting that locally, **six questions become disputes about letter
style alone**. All six repeat the same three-letter group on six rows
of one leaf. The H92 argument reader passed on all six.

## Reproduction with invented letters

At [d65a3127](https://github.com/JUrban/gb1/commit/d65a3127) run from
the repository root

```bash
PYTHONPATH=src python -B - <<'PY'
from formulas import fnorm
print(fnorm(r"$\mathfrak{Xyz}$"))
print(fnorm(r"$\mathfrak{X}\mathfrak{y}\mathfrak{z}$"))
PY
```

The first gives `FRa k { X y z }`. The second gives `FRX FRy FRz`.
In [SYN](../../../src/formulas.py), the argument pattern expects
one letter. If that fails, the alternative `\mathfr` matches the
beginning of `\mathfrak` and takes the command's own **a** as its
argument. The **k** survives as a separate letter. Dropping apparently
superfluous braces with `fprinted` first can now make this look like
two extra signs at an end.

In a separate exploratory pass I expanded only flat groups of two or
more ASCII letters, allowing whitespace. A second implementation read
whole TeX command names and emitted styled signs directly. Both agreed
on the affected H92 candidates. Of the 119 original questions left
after the earlier brace check, seven contain this construction. All
seven are among the 29. The seventh still has different signs.

| Processing of the original 29 | Sign | Style only | End only |
|---|---:|---:|---:|
| As scored in H95 | 29 | 0 | 0 |
| Expand letter groups, use the same classifier | 23 | 6 | 0 |
| Also check containment with the existing printed form | 22 | 6 | 1 |

The six contain 6 capital and 12 lowercase contrasts, all Fraktur on
the first side and Latin on the second. Counting them as 18 independent
confirmations would give one name far too much weight. **Keep them out
of automatic clearance pending a check of the group.** Recommended
repair in the production parser is to recognize complete control words
before interpreting their arguments. Preserve the existing treatment
of single letters. Preserve unknown or compound arguments as units for
review. Include an index, an accent and a multi-letter group under a
bar in the tests. Do not discard braces generally. Rerun both
comparators and the draft sums before changing any doubt marks.
[Local diagnostic](macro117.py) · [Counts](macro.json)

## How much support does reading ahead provide?

These are the **original** 29 on 19 page sections, with the original
normalizer. The 1927 draft supplies no answers for these cases.
The first reader is the collator. The other reader worked from the rows.

| Search on displayed formulas | First | Second | Pass |
|---|---:|---:|---:|
| Nearest earlier | 14 | 11 | 4 |
| Nearest later | 10 | 13 | 6 |
| Nearest in either direction | 15 | 11 | 3 |
| Nearest on a distant section, mean | 11.48 | 12.15 | 5.36 |
| Exact whole repeat on just one side | 2 | 2 | 25 |
| Distinctive run, either direction | 8 | 8 | 13 |
| Distinctive run on a distant section, mean | 0.64 | 0.87 | 27.49 |

Only **four** nearest votes changed when the later formulas were
included. Two passes became votes for the first reading, one first
became second and one second became a pass. I expected at least ten
changes. In the eight cases where the argument reader chose, it always
chose the first. Nearest chose the first seven times and passed once.
On the 21 argument passes it chose first eight times and second eleven
times, with two passes. **Six of those eleven second votes are the
repeated group above.**

The shorter answer usually won. In the 26 unequal pairs nearest preferred the shorter
21 times, the longer four times and tied once. On distant sections the
means were 15.64, 7.70 and 2.67. Neither group has an independent key. On just the remaining 23 after group expansion,
nearest gives first / second / pass of **15 / 5 / 3** and the distinctive
run gives **8 / 3 / 12**. These votes for the 23 are unchanged when
recomputing with the expanded inputs.

## Can a distinctive passage decide which sign to read?

The [new search](predict117.py) tries all best cuts of the longer
candidate against the shorter, allowing free ends. At equal length both
are kept whole. It finds the longest exact run of at least three signs
unique to each side of the comparison and present in one visible formula.
The longer match wins only if every best cut gives the same winner.
Ties pass. A passage can include several differences.

| Known answers, correct / wrong / pass | Nearest | Distinctive run |
|---|---:|---:|
| H93 real disagreements, 15 | 3 / 7 / 5 | 3 / 6 / 6 |
| H93 planted changes, 15 | 10 / 2 / 3 | 10 / 3 / 2 |
| H92 well-formed small changes, 8 | 6 / 0 / 2 | 1 / 0 / 7 |
| H92 decoys copied from the same page, 8 | 1 / 7 / 0 | 1 / 6 / 1 |
| H92 separate letter judgements, 6 | 4 / 1 / 1 | 5 / 0 / 1 |

The new search fell short on both [decision criteria](plan.md). It also chose
a side on the one well-formed H92 control with two wrong answers. It
decided 16/29, slightly more than I expected. On H93 real disagreements
adding later text changed the run score from 3/3/9 to 3/6/6. On the
planted changes it improved from 5/4/6 to 10/3/2. Three H93 candidate
pairs change under group expansion. Neither method changes a combined
vote on the 30 scored H93 questions. [Frozen digest](freeze.md) ·
[Scorer](score117.py) · [Counts](counts.json)

## What I would send to the next reader

Use search to locate comparisons. Hide the proposed winner. After
group expansion, eight of the 23 have one edit with free ends. **Two
have a unique substitution and five a unique gap**, all with unchanged
neighbours. One has competing locations. The other 15 need a wider
reading. These are sign positions in normalized formulas. A gap can
denote TeX scope. Check whether it corresponds to a stroke before
asking which sign is present. Include an identical pair, a genuine
gap and a same-page decoy as controls.

For private review, `focus117.loci(a,b)` returns all possible pairs
of half-open sign ranges for a one-edit contrast. Supply tuples from
`fnorm(macro117.repair(text))` on each side. Empty spans indicate
gaps. To inspect the original retrieval, iterate
`predict117.inspect(page,number)` on a section of
`predict117.pages92(1)` or `pages92(2)`. Each side lists the run,
its first formula index in the displayed context and offset in that
formula, zero-based. These are the *original* displays. Rebuild
the section with `expand` first for the corrected comparison.
[Location and length diagnostic](focus117.py) · [Pre-expansion counts](focus.json)

## Reproduce

Use d65a3127 plus this directory and the [project environment](../HANDOFF.md).
The historical digests depend on that version of `formulas.py`.
The grouped-letter check and sign locations are post hoc. No transcription,
production code, benchmark or edition changed.

```bash
set -eo pipefail
umask 077
work="$(mktemp -d)"
python -B ../111-arbiter/predict111.py > "$work/old"
python -B predict117.py > "$work/new"
python -B score117.py "$work/old" "$work/new" | cmp - counts.json
python -B focus117.py "$work/old" "$work/new" | cmp - focus.json
python -B macro117.py "$work/old" "$work/new" | cmp - macro.json
python -B -m pytest -p no:cacheprovider -q --tb=short test117.py
```

The [tests](test117.py) include brute-force checks of all cuts and
passage lengths on 961 ordered pairs of small strings. In the counts,
triples are first / second / pass for 1927 disputes and correct /
wrong / pass for controls. Matrices give earlier votes by row and
combined votes by column, or nearest by row and distinctive by column.
