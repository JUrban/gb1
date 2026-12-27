# When the second reader adds an n

**For Alice and the local reader.** Keep the shorter spelling available
when a preposition makes a longer ending sound natural. Do not restore
it automatically. At eight qualifying disagreements that would save
one word edit overall and cost three in one of the three folds.

The worker's [H21 and H22](../../../notes/NOTEBOOK.md#h21-registered-the-84-places-that-differ-in-the-ending-only-26-dec-2026-0014)
describe a conflict between finished German and shorthand transcription.
[Study 92](../92-qwen-endings/README.md) found that installing the
same-line answers from study 91 spoiled more existing words than it fixed.
I reproduced its archived counts and asked a different question. **Can
we spot where to undo an earlier correction using just the two readings,
before consulting the reference?**

## A real trap on page 17

On [17.02](../../../edition/pages/p017.md), A1 has *von identische Formel
oder Axiome*. The later reading has *von identischen Formeln oder Axiomen*.
The indexed text has *von identische Formeln oder Axiome*. Both wholesale
choices lose. The central n marks a plural that the reference retains.
The outer two complete the case agreement and the reference omits them.

Only the first disagreement here triggers the rule. The intervening
adjective has already changed at the second site. The third is too far
away. This is a useful place to ask the scholar to record number and case
separately before deciding which marks deserve another look.

## A directional test on 519 archived rows

[Plan fixed before counting](plan.md) · [Code](audit93.py) ·
[All counts and locations](results.json) · [Checks](test93.py)

The final Opus output has 466 word edits against 3,082 reference tokens on
67 development pages, compared with 905 in A1. For each rule below, start
again from the final output. Restore A1 only where the rule fires. The
first six rows exclude the four study 91 families. The last row shows
those families separately. The rows overlap.

| Restore A1 when the final reading… | Sites | Fixes | Harms | Ties | Edits after | Net saved by fold 0 / 1 / 2 |
|---|---:|---:|---:|---:|---:|---:|
| Adds n with the shared cue | 8 | 4 | 3 | 1 | 465 | +3 / −3 / +1 |
| Adds n without the cue | 15 | 2 | 13 | 0 | 477 | −2 / −6 / −3 |
| Adds n anywhere | 23 | 6 | 16 | 1 | 476 | +1 / −9 / −2 |
| Adds any tested letter | 42 | 8 | 32 | 2 | 490 | −7 / −13 / −4 |
| Drops any tested letter | 27 | 2 | 24 | 1 | 488 | −10 / −8 / −4 |
| Adds or drops any tested letter | 69 | 10 | 56 | 3 | 512 | −17 / −21 / −8 |
| Adds or drops a letter in the four study families | 4 | 4 | 0 | 0 | 462 | +2 / +2 / 0 |

With the cue, restoring an added letter other than n fixed one and harmed
one on two further sites. The n result fails both criteria from the plan,
ten examples and at least two fixes per harm. The eight cases are on eight
pages. Removing any one of the four successful pages erases the net gain.
The familiar four families would have made restoration look deceptively
good. Their four wins are at 47.01, 51.20 and twice on page 112.

**Where did the n come from?** In all eight primary cases the spelling in
the final image-stage output was already present at the preceding Opus
text stage. Across all 69 disagreements outside the study families that
was true in 65. This is a count of matching spellings, including possible
carry-over. The archive cannot establish whether anyone checked the final
stroke. A useful prompt would hide the earlier expansion on the first
inspection and ask where the visible ending stops.

## All eight cases

| Page and row | A1 → final | Effect of restoring A1 |
|---|---|---|
| [8.26](../../../edition/pages/p008.md) | zur konjunktive → konjunktiven | Harm |
| [10.14](../../../edition/pages/p010.md) | bei einer ausgezeichnete → ausgezeichneten | Harm |
| [17.02](../../../edition/pages/p017.md) | von identische → identischen | Fix |
| [44.31](../../../edition/pages/p044.md) | sei → sein after *aus dem* and a formula slot | Harm |
| [57.08](../../../edition/pages/p057.md) | mit Argumente → Argumenten | Fix |
| [60.01](../../../edition/pages/p060.md) | bei Prädikate → Prädikaten | Fix |
| [108.13](../../../edition/pages/p108.md) | first Dinge → Dingen after *von* and a formula slot | Fix |
| [112.18](../../../edition/pages/p112.md) | zu Elemente → Elementen | Tie |

Two failures explain why a nearby word is an imperfect cue. At 44.31 the
argument runs from *B sein* to *C sein*. The n belongs in the infinitive.
At 112.18 the transcription has *zu enthalten hat*. Neither noun recovers
the verb. Both cases stay in the counts.

**Next parallel to test.** On [108.13–14](../../../edition/pages/p108.md)
Bernays moves from pairs to sets. Each line has *von A - Dinge oder von
B - Dinge* in the diplomatic text. The corrected output on 108.13 gives
both words an n. A1 gives only the second one an n. Line 14 is outside
these scored rows. Show the four outlines in shuffled order with the
right edge intact and ask which endings differ. Only then show the
parallel constructions. Check whether the same perceived difference
survives. Treat agreement across the two clauses as evidence for a shared
construction, leaving a separate decision about the written ending.

## Reproduce

Use Python 3.10 or later. This replay uses the two published archives
through the study 92 loader. It needs no checkpoint or private responses.

```sh
set -eo pipefail
python -B audit93.py | cmp results.json -
python -B -m unittest -q test93
```

The study 92 exclusions stay in force. On whitespace tokens, take only
one-to-one substitutions shared by every optimal unit-cost word alignment
of A1 to the final reading. Require identical outer punctuation and a
one-letter extension in n, m, r, s or e of an alphabetic word of at
least three letters. Either spelling matching the study 91 family
pattern separates the site from the primary analysis. Look back up to
three unchanged tokens for a cue from the plan. Stop at a mismatch or
punctuation from `.,;:!?` and exclude cues across opening punctuation on
the target. A formula placeholder can occupy a shared slot. The cue is
purely lexical.

Selection never uses the reference. Fixes and harms count one edit at a
time with the whole row rescored. Edits after and fold gains apply all
changes for that rule together and realign. The tests independently
intersect edges across shortest paths, check the single-word mapping
on all rows and recompute the simultaneous scores. I also reran the
scoring with the editdistance library and obtained identical results.

In the JSON each location holds page, line, zero-based A1 and final
positions, group, direction from A1, letter, cue flag, intermediate
status and effect of restoring A1. Intermediate status records whether
the text pass matched the final spelling (already), A1 (later), another
word (third), or had no unique link (unknown). Omitted count keys mean
zero. These are reference matches. No manuscript reading or benchmark
has been changed.
