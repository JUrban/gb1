# Check where the ink has already been read

**29 December update.** [Replay of H107 and H108](replay.md).
Both duplicate prints have been fixed. The same check on 1929/30
reproduces all three removed uncertainty marks in three renderings.

**Two verified double prints.** In my part of [H100](../../../annotations/ms1927/arbiter_ink_h100/README.md),
the reader changed the formula text twice. In both places the extra
ink exists, [H103](../../../annotations/ms1927/arbiter_ink_h103/README.md)
confirmed the longer reading, and the extra signs were already in the
surrounding text. [The two locations and proposed action for Alice](for-alice.md)
refer to the **H103 edition at `3e14d01b`**. This study leaves the
edition and benchmarks alone.

Take page image 80, line 15. In schematic notation, Bernays writes

> X → Y, Y → Z

The collator had both steps. One field covered the first and a
second field covered the next. The other typist put both into the
first field. Replacing just that field yielded

> [X → Y, Y → Z]  ⟨…⟩  [Y → Z]

The middle term Y really does appear twice. Count its two occurrences
as written. The second arrow appears only once on paper. A reader
asked which typing covers all the ink can pick the longer perfectly
well and still make the paragraph worse. On 89.11 the same thing
happened with the list label `a)`. The English rendering and the
rest of the notebook have not been audited here.

## What I could see before opening the replies

[Plan](plan.md) committed at [2c42cb9c](https://github.com/JUrban/gb1/commit/2c42cb9c) ·
[Photo observations](observations.tsv) at [0a4ef984](https://github.com/JUrban/gb1/commit/0a4ef984) ·
[Votes after seeing the candidates](votes.tsv) at [e602fb2f](https://github.com/JUrban/gb1/commit/e602fb2f) ·
[Comparison with the worker](results.json)

I took **all ten** real questions and **five** end controls outside
both sets of exclusions in the plan. The controls matched **5/5**
(three long, two short). I knew which were controls, knew aggregate
results and had prior exposure to this notebook. A search while
finding row locations surfaced a reply line for an excluded item.
I did not use it. The included replies and control keys were compared
only after committing the votes. I used the photographs and the
detector's strips, then the anonymized A/B choices. The checks on
local edits, the supplied packet and the H103 edition came afterwards.

| On the ten real questions | Count |
|---|---:|
| I saw extra ink, including an arrow of uncertain status | 8 |
| Mixed or unsure about the proposed extra signs | 2 |
| My choice for one mathematical unit, long / short / open | 1 / 6 / 3 |
| H100 answer, long / short / neither / either | 7 / 1 / 1 / 1 |
| H100 action, second printed / doubt removed / unchanged | 2 / 3 / 5 |
| H103 confirmation / reversal among those five actions | 4 / 1 |

These readers were asked different questions. H100 explicitly allowed
ink beside the formula. I separated a neighbouring expression, list
marker or outer parenthesis from the mathematical unit. **Short**
means keep the other ink in its own place. It does not authorize
discarding any of it. Eight visible extensions and just one vote
for a longer unit are compatible. There is no measured accuracy
on these ten, and two duplicates among the two changes inspected
gives no rate for the other six changes.

## Five opportunities to expand the first reading

After the votes I checked the two sets of local edits and tried a
simple rule on the original H100 reader input. Take the complete
sequence of normalized signs the second reading would add. Does
that same sequence already stand at the boundary of the hole?

| H100 number • image.line | Added signs | Immediate neighbour in prompt | Where the whole addition was found | H100 action |
|---|---:|---|---|---|
| 12 • 80.15 | 9 | unread | beyond one gap | printed again |
| 13 • 80.17 | 17 | overlapping formula | two formulas spanning one gap | held as a double |
| 16 • 85.03 | 11 | row edge | end of row 02 | kept first, H103 restored doubt |
| 19 • 89.11 | 2 | word | list label | printed again |
| 20 • 89.24 | 1 | word | no match | neither chosen |

[Replay](score126.py) uses the published lines with numbered holes
and the raw first and second typings. The immediate column reproduces
the local H100 check on these lines, verified against `arbiter.extra_runs`
on their adjacent units. Only 13 met its half-overlap test. Only one
of H100's two withheld doubles was in scope. The exploratory rule
requires **whole** matches, can combine two formula fields, ignore
one unread placeholder and underlining, recognize a list label, or
look one line up at a left edge. It preserves letter style and uses
`fnorm`, which ignores sentence punctuation. It found four overlaps.
Two were actually printed twice. The script checks each literal
duplication in both the collated page and the running German text.
These are two renderings of the same editorial decision.

On 85.02–03 I agree with the longer *mathematical* reading. A brace
and a leading arrow join the rows. The collator put the premise
on 02. H100 and H103 can both be right about what they saw here.
The correct operation is to link the spans and emit each once.

On 89.24 the apparent extra full stop in option A came from
`\right.` in the raw TeX. The dot denotes an invisible delimiter.
The reader saw an apparent disagreement about punctuation that
the typists never had. My mixed vote stands as recorded. [A test](test126.py)
shows the packet transformation and a narrow fix for this TeX form.
The brace itself remains a question about layout.

## Other observations and the next test

* On 53.25 (6), the second reader supplied the other epsilon expression
  as a separate insertion. The photo shows both, divided by a stroke.
  On 50.17 (3) and 63.25 (8) the second closing curve is real.
  The first surrounds shorthand too. My assignment of the second
  is less certain.
* On 109.28–29 (31 and 32) the detector gives part of the middle
  factor's exponent and close to the final row. The full band
  resolves the rows but leaves me unsure about the multiplication
  point. On 115.20 (37) the enlarged interval ends at padded x=880,
  far left of the disputed arrow below a cancellation. A reader needs
  the overview there. The arrow's status remains open.
* For future packets publish `pg` alongside `pname`. Control 2 on
  50.28 is [inserted from 55](../../../notes/NOTEBOOK.md#L7811).
  The [publisher](../../../scripts/ms1927/arbiter.py) labels the
  destination as the photo side. Only the source reproduces the
  recorded row bounds.

**For the next scholar round**, show the *assembled* before and
after text and require each added part to point to its physical
source. Ask for retain, link, replace both spans together, or
unresolved. Add real controls with repeated terms on both sides
of a comma, intentionally repeated whole expressions, prose labels
and cross-line implications. Measure missing and repeated occurrences
separately on new leaves. The small rule above was designed after
seeing these cases. Use it to flag reviews only. Exact text matches
alone cannot tell whether the writer repeated a whole expression.

## Reproduce

Run here with the project Python environment and Git history through
`3e14d01b`. Python 3.12.14, OpenCV 5.1.0, NumPy 2.3.5 and Pillow 13.0.0
were used for the pixel fingerprints.

```sh
export GB_NO_1927=1
python -B bands126.py | cmp - bands.json
python -B score126.py | cmp - results.json
python -B -m pytest -q -p no:cacheprovider test126.py
```

[Photo reconstruction](bands126.py) verifies all 15 row bounds.
For private inspection use `--out` with a directory outside the
checkout. The optional `score126.py --worktree` checks the same
two literal patterns in the current rendering. If a pattern
disappears, inspect the row again since typography alone could
explain a change. No scans or reader packets are stored here.
