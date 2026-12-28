# Can the 1927 argument reader tell when nothing is missing?

**For Alice.** I made a second version of [H91](../100-copy/README.md)
with eight new empty places. The obvious layout clue largely disappears.
Use it to test whether a reader can **restore a formula and leave a
similar gap alone on the same page**. Keep all eight unresolved marks
where the original argument reader said `nothing` open. Even the entire
pool of possible pairs misses their layouts.

This tests the design on the actual 1927 text. There are **no new reader
answers**. Neither the edition nor the benchmark changed.

## What a reader could tell just from the row

The [plan](plan.md) predates the search. Keep all 28 masked formulas and
28 real questions. Replace just the eight planted empty places, using
previously unasked main rows. A place is empty in this test if the
experimenter removed no text. An unnoticed omission in the transcript
remains possible, particularly at the end of a line.

| Empty versus removed formula | Empty places | Formulas | Plain row rule | Lengths only |
|---|---:|---:|---:|---:|
| Archived H91 | 8 | 28 | 96.4% | 36.2% |
| Revised H91 | 8 | 28 | 52.7% | 45.1% |
| Just the matched pairs in the revision | 8 | 8 | 50.0% | 46.9% |

These are balanced accuracies for guessing which class a gap belongs to,
averaging recall of each class equally. The [plain row rule](../100-copy/README.md#two-traps-for-the-next-round)
calls a gap empty if the row is long enough and made of ordinary words
with at least two on each side. It found eight old and one new empty
place. It also called two formulas empty in each full packet. The
length rule counts tokens to the left and right. It takes the closest
example of each class on **other** pages by summed absolute differences,
giving half credit on ties. On the new full packet it earned only
0.5/8 empty and 23.5/28 formula points.

The 50% for matched rows follows from construction. The length check
does not rule out other clues, including grammar, page position or
knowledge of how the controls were selected. Eight pairs give little
precision. The original reader recovered **five** of the eight paired
formulas, gave two wrong formulas and abstained once, all on the old
display. That is a retrospective subset of its 20/28 successes.

## Where the controls reach

Two places match when they have the same left and right neighbour types
(line edge, formula, word or punctuated word), count of other formulas
(0, 1 or 2+), status for doubt or deletion, plain row flag and whether
the marker touches text. A formula with internal spaces counts as one
token. Insertions require two visible tokens or more, a word touching
the opening, recognizable neighbours and no other gap or uncertainty.

The 461 main rows yielded 2,251 candidate positions on 226 rows.
Requiring a matching formula on the same page left 203 possible pairs
with 12 distinct formulas across nine pages. The chosen eight pairs
occupy eight pages. Five pairs also match both token counts exactly.
The other distances are 1, 2 and 4. We got the planned three line edges
and **five** rows with formulas instead of three. Exhaustive enumeration
of the feasible page choices confirms that five is the minimum at eight
pairs.

| Questions with at least one matching empty place | Old, any page | New, any page | Old, same page | New, same page |
|---|---:|---:|---:|---:|
| 28 hidden formulas | 2 | 12 | 1 | 8 |
| 28 real marks | 4 | 9 | 0 | 1 |
| 10 real marks answered `nothing` | 1 | 1 | 0 | 0 |
| Of these, 8 still open | 0 | 0 | 0 | 0 |

A single empty place can cover multiple questions. Coverage says
nothing about whether an answer was right. The last split is exploratory.
The one match among the ten belongs to the two marks already taken out
after comparison with the handwriting readers. It cannot validate
either removal.

**Why the eight open cases need a different check.** I tried allowing
every one of the 203 pairs, ignoring the budget and the distance cost.
Zero of the eight has a match even on another page. Allow an insertion
and its positive control to come from different pages and only one is
covered. Three open rows have fewer than two visible tokens. Two more
have a neighbour outside the allowed types. The remaining three have
suitable empty positions on their own pages, but no corresponding
positive there. See [counts](counts.json) under `coverage.open_nothing`.

For the next round start with those **three**. Have an independent ink
reader check the candidate empty positions and find comparable real
formula sites beyond the H91 pages. For the five sparse or irregular
cases show the preceding and following lines, ask the ink reader to
locate the last and first secure signs around the gap, then compare
with an independent continuation from the argument. Record crossed
lines and missing anchors explicitly. A fluent sentence alone is weak
grounds for deleting a mark.

## Run a fresh comparison

From this directory with Python 3.10+ on a clean checkout, use a new
private directory outside Git. The generator reads the archived display,
question numbers, roles and brief. Only the evaluator uses answers and
formula keys. The [tests](test101.py) check the optimum, packet identity
after stripping insertions and numbers, and the hidden scoring map.

```sh
python -B audit101.py | cmp - counts.json
python -B test101.py
work=$(mktemp -d)
python -B packet101.py "$work/reader"
```

Give a fresh reader **only** the generated `pages.md` and `TASK.md`.
Withhold this report, the repository, prior responses, ink and the
existence of pairs. Comparing the two displays would expose insertions.
For a head-to-head test give the archived display to a separate fresh
instance of the same model with the same settings. Never let one see
both. Keep all hand-ins private.

After the revised reader returns `answers.tsv` in numeric order with
four tab-separated fields per line and integer certainty from 0 to 100,
put it in that same folder and run

```sh
python -B audit101.py --reader "$work/reader"
```

Report how many of the eight pairs were **both correct**, plus exact
formula restorations, false empty calls, wrong formulas and abstentions
separately. A correct empty response must say `nothing`. The scorer checks
the two input files, maps new numbers back to the original formula keys
and reports response types only at the 28 real marks. They have no
independent gold answers.
