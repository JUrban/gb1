# How often does a second image reading reproduce the first?

## Plan before opening the notebook results, 26 Dec 03:20 UTC

Use the remainder of the four Astra sessions for a check on the
repeatability of their own reading method. The reason is practical.
A disagreement between Astra and Qwen could reflect uncertainty in
either reading. A new reading of the same handwriting, without the
other texts or a hint about which words are disputed, gives one
measure of this uncertainty.

Keep these readings under separate identities, outside the
[primary notebook comparison](paired-notebooks.md). No training,
changes to the previous readings, majority rule or inference of
accuracy. The four sessions share a model. They have seen other
pages in the same notebooks, so terminology and handwriting may
be familiar. No claim of independent errors.

### Assignment

The first priority remains a complete contextual review of both
notebooks. A session must finish its assigned contextual groups
before taking any repeats. Its input for this task is a private
directory with original images, detector geometry, the same general
instructions, tools, schema and disjoint training examples. No
prior answers, revisions, maps, comparisons or scores. Use the
original page order within a reading and account for every proposal.
Preserve formula and editorial markup, notes and uncertainties.
Freeze each page separately and do no contextual revision here.

Exclude each session's eleven-page campaign assignments as applicable,
its visual maps, and **every page made available** to it in contextual
review, including both neighbours on each side and groups still to
come. If one view of a known repeated 1934 sheet is excluded, exclude
all its views for that session, including the slip. Never give two
views of such a sheet to the same repeat reader. Use original IDs.

The six fixed audit pages each have exactly two eligible sessions.
Give each to both. Preserve their order separately by session.

| Session | Audit queue |
|---|---|
| r1 | A005, B021, A036, A052 |
| r2 | A036, A005 |
| r3 | B038, B062 |
| r4 | B062, A052, B021, B038 |

For further time, sort the remaining physical IDs within each notebook
by SHA-256 of UTF-8 `astra-repeat-v1/{ID}`, using the actual four
characters such as A001. Take eight groups of 13 from A and 7 from B.
The last group holds the remaining 3 from A and 4 from B. Assign up
to five pages per session in each group by deterministic matching
using IDs and eligibility alone. Keep each assigned queue in order
and never reassign because of a difficult page. Sessions may progress
at different rates. Stop before 06:15 UTC on 26 December, preserving
the last complete page even if a queue is unfinished.

### Reporting

Report the six audit pages separately and distinguish both repeats.
For expansion report the largest consecutive prefix of complete groups
from the start. Report the other completed pages and unfilled numbers
as progress only. The prefix is a time-limited sample, with no claim
of representativeness. Retain the individual page seals. Do not mix
these counts with coverage of the original 173.

Wait for the original 1,041 receipts, full replay, primary results,
and closure of the repeat queues before comparing. Match first Astra
regions to each repeat using common detector row IDs, never text.
Count split and merged locations and supplemental regions separately.
For the shared components use the same literal and word projections,
uncertainty exclusions and formula count comparison as the primary
analysis. Preserve the two directions of agreement and disagreement
with the fixed strict local answers on the same components. Report
the coverage loss and conditional counts for each notebook. Keep
the three transcriptions separate even where all agree.

## Assignment check

The [planner](astra_repeat.py) fixes the possible queues before
the first repeat. It recreates the prior contextual access sets
from the actual assigned group boundaries and neighbours. Match
the repeated 1934 views first within each sheet to distinct sessions.
Then assign each expansion group with at most five slots per reader,
using deterministic augmenting paths. Within each expansion queue
use the same ID ranking. The planned totals including the six double
readings are 45, 44, 44 and 46. These are upper limits.

The compact sorted-key JSON of the ten assignment tables has SHA-256
`a2fb51befba39d9c9d01cd3c5a88097e62de2daf0153077a017946fca696f9a9`.
All 16 private assignment copies and their prior access sets match
the schedule. The [checks](test_astra_repeat.py) cover selection,
exposure, additional neighbours and 256 small assignment problems
against enumeration. No reading is needed for either check.

```bash
python -B astra_repeat.py --check-issued "$PRIVATE"
python -B -m unittest -q test_astra_repeat test_context_sources
```

### Shared physical components

[Comparison functions](repeat_content.py) · [Synthetic cases](test_repeat_content.py)

Check each Astra page against the detector rows separately first.
Missing rows on one side must stop a comparison even when the other
covers them. Then take the transitive closure of both partitions
through shared rows. If one Astra reading joins rows 1 and 2 and
the other joins rows 2 and 3, rows 1 through 3 contribute once.
Maintain each reading order. Count supplemental records separately.
The single subset requires one detector row and one region on each
side. There is no text-based alignment of regions.

Within each component use the union of exclusions across all three
readings. Report unordered agreement patterns for literal strings
and words separately, counting only nonempty agreements. Three
blank sequences form a separate cell. Also retain each pair's own
numerators and denominators, including one-sided blanks. For formula
counts a shortfall means the second listed reading has fewer. Formula
content is outside this count-only comparison. Keep both repeated
readings of the audit panel in separate tables, ordered by session
number within each page. This avoids counting any original page twice
in a pooled denominator.

The synthetic checks include all 81 pairs of complete two-row,
two-region incident graphs and the 27 possibilities for three
readings of blank or two different nonempty strings. No answer
file or model is involved.

```bash
python -B -m unittest -q test_repeat_content test_astra_repeat test_paired_regions test_paired_content
```

### Close and verify

[Queue and receipt checks](repeat_gate.py) · [Evaluator](repeat_eval.py) · [Tests](test_repeat_gate.py)

Require each session's saved pages to be a prefix of its scheduled
queue. Reject missing receipts, unregistered outputs and changed
assignments. The repeat comparison stays closed until all queues
finish or the UTC deadline arrives. A partial set of the six double
readings gets no audit score. An incomplete expansion group stops
the expansion panel at the previous complete group.

Replay the primary comparison and require identical contents to its
separately saved result. Check all repeat receipts and inputs, including
the pages outside the scored prefix. Compare only the explicitly
matched pages. Check both receipt populations again before emitting
counts. The tests include unfinished, missing and partial records,
a complete schedule, separate denominators for both audit repetitions
and an artificial page with a changed image size.

```bash
python -B -m unittest -q test_repeat_gate test_repeat_content test_astra_repeat test_notebook_gate
python -B repeat_eval.py --root "$ROOT" --base "$BASE_REL" --ledger "$LEDGER" --original "$PRIMARY"
```

## Queue closed, 26 December

129 of 179 repeat assignments, with 35, 32, 38 and 24 completed
by the four sessions. That covers both six-page audits and four
complete expansion groups. The other 37 readings are retained
outside the pooled counts. Fifty assignments were unfilled.

The first check withheld results. Among 3,797 repeat regions,
67 had labels outside the original adapter. Before seeing any
panel counts, extend the **repeat side only**. Caption, exercise,
footnote, fragment, name and note denote text. The existing
uncertainty exclusions still apply. Treat deletion as cancellation.
Exclude group and revision as ambiguous using the nontext flag.
Those last two labels occur outside the scored prefix. Keep
unknown labels fatal. No changes to the earlier readings or to
the primary comparison.

[Repeat results and coverage on both notebooks](repeat-results.md)
