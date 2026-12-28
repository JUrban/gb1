# The formula marks the collation of the 1927 notebook left unread, before two blind readers (H90)

**Listed, not applied: nothing in `edition/ms1927` was changed by this round alone.**  A second round put the
same marks before a reader who had the argument and no photograph ([H91](../unread_marks_h91/README.md)); where
that reader named the formula both readers here had typed (3 marks), or all three found nothing (2 marks),
the edition was changed.

The edition of the 1927 notebook has 28 places where a formula stands and nobody typed it (`¤`).  Two readers
(`claude-opus-5-6`, `claude-sonnet-5-6`), each alone, got the row with the mark, two typed rows above and
below, and one picture of the row cut from the page built 130 pixels wider; no argument, no transcription.
Among their 42 rows were 14 hidden controls.  Program `scripts/ms1927/marks.py`, notebook entries "H90".

| file | what |
|---|---|
| `places.tsv` | the 42 places: 28 asked, 8 with a typed formula taken out, 6 with a mark set between two words |
| `rows.md`, `TASK.md` | what a reader had beside the pictures (the pictures are not in Git) |
| `opus/answers.tsv`, `sonnet/answers.tsv` | the answers as handed in |
| `outcome.json` | for each mark what the rule of the stage says, with both answers; `applied_to_the_edition` is false |
| `check.json` | the formula score over the blocks with a held-back transcription, before and after, in sums |
| `PROVENANCE.json` | models, cost, chain, departures, hashes |

Both readers had all 14 controls right.  At 11 of the 28 marks both typed the same at the same place (the
rule would print these as doubtful formulas), at 2 both found only shorthand (the rule would take the mark
out), at 15 nothing follows (2 of them because the two looked at different places).  The rule fixed
beforehand for taking the outcome into the edition is not met: over the held-back blocks the number of
formulas that agree with the transcription symbol for symbol stays at 14 of 60, one unread formula becomes
a formula that differs from the transcription's, one formula is read where the transcription has none.
The transcription leaves out rows of formulas on those pages, so this check can judge very little; it is
what was registered, and the readings stay a list.
