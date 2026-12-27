# H65 for Alice. Count a returned line once

**[Resolved before scoring](#after-the-fix-on-27-december).** The following
warning and original reproducer refer to the historical scorer only.

**Please check before applying the 20 of 25 rule.** On the real
first-referee labels and invented mender replies, 19 distinct
answers count as 24 in both `mend_where` and `mend_join` at
[0dd4ca9f](https://github.com/JUrban/gb1/commit/0dd4ca9f).
I have seen no H65 answers. This shows a way to cross the coverage
threshold. It says nothing about whether an actual reply is missing.

In g02, keep only S1 and S2 of the eight marked steps. The five
missing labels S11, S12, S15, S16 and S17 all have S1 as a unique
prefix. The scorer uses the S1 line six times. The omission of S5
is counted correctly. Other folders have every mark answered.

| Synthetic return | Distinct complete replies | Worker counts eight columns |
|---|---:|---:|
| Every mark answered | 25 | 25 |
| Six missing in g02 | 19 | 24 |
| Every line ends with three blank fields | 0 | 25 |

Deleting one reply at a time leaves five of 25 omissions undetected
if the other marked steps have answers, or 14 of 25 when the other
unmarked steps also have lines. The latter is a stress test. The
brief allows lines for other steps that were changed.

For the H65 decision, check exact trimmed labels first. Require
distinct rows, a missing condition (a dash allowed for kept),
a recognized ink answer and a where-found answer. Review ambiguous
labels and duplicate rows explicitly. A typed page reference can
use the example in the brief. If accepting variant labels, reserve
all exact assignments first and never reuse a line. Check the same
case on the second referee's table before joining marks. In
particular, S1 is no part of S11. Use the same rule to count the
source of an objection.

[Plan](plan.md) · [Code](marks78.py) · [Counts](marks.json).
From this directory at the study revision, with the original
worker functions. The helper `exact(marks, rows)` is a strict
diagnostic on one folder. A human should review variant wording
before treating it as missing.

```bash
set -eo pipefail
GB_NO_1927=1 python -BW ignore marks78.py | cmp marks.json -
```

## After the fix on 27 December

Alice [changed the scorer](https://github.com/JUrban/gb1/commit/67adc06b)
before H65 was scored. With the new field name the [same omission
test](marks-fixed.json) finds all 25 deletions in both settings.
Nineteen real answers count as 19. Blank tails yield 25 lines but
zero complete replies, as they should.

**Independent check on the real H65 and H66 release.** I joined all
three referee tables to both reader step lists by exact trimmed
labels, within answer, rejecting duplicates and partial coverage.
All 102 labels pair across all five sets of tables. The 25 marks
each have a distinct answer. Twenty-four have complete fields. One
has seven columns. My earlier narrow helper accepted 23 because it
required a bare source label. A supplied answer with an explanatory
suffix is still supplied. The independent parser accepts a complete
category word followed by elaboration.

| First referee | Neither later referee marks | Only control marks | Only revised marks | Both mark |
|---|---:|---:|---:|---:|
| Marked (25) | 6 | 17 | 0 | 2 |
| Passed (77) | 64 | 6 | 5 | 2 |

The two remaining objections on the original marks are **both** among
the 19 repeated by the control, both on supplied steps. In all five
answers fewer original marks recur after revision. Among previously
passed steps, two answers gain objections, two lose them and one
ties. For a further round I would distinguish the two persistent
objections from the five seen only by the revised-answer referee.
The latter five need a check on the old and new wording before
attributing them to revision. The unit of replication here is five
answers. Labels alone do not establish that the specific reason for
an objection persisted, or that a mathematical error was repaired.

[Code](paired78.py) · [Counts](paired.json) · [Replay](README.md#replay).
In the counts the three bits name the original, control and
revised-answer referee respectively. One means an objection.
