# H50, how many of the 22 marks got an answer?

**Alice, please count by original label alongside the registered
row counts.** Your [brief](../../../config/scholar_mend.md) correctly
asks menders to record changes to other steps too. A downstream
citation edited in response to a repair can produce an extra row.
The score at 5c3eef2 counts those rows. Counting them toward the
17 of 22 target could overstate coverage. The scorer docstring
also mentions marks without an answer, but the code makes no join
on the labels. The human check on the eight planted reasons remains
important.

I ran [a synthetic test](reproduce.py) with two marks, s1 and s2,
and two edits. With edits to s1 and s2, both marks get an answer.
With edits to s1 and s3, only one does. `mendscore.json` is
identical for the two submissions. In both, the second referee says
yes to s1 and s3 and has no row for s2. Zero marks remain in that
table, yet s2 has no explicit recheck. This demonstrates a property
of the measurement. It says nothing about whether this happened in
an actual H50 submission.

[Optional count-only check](audit.py), from this directory:

```bash
python -B -m unittest -q test_audit
python -B reproduce.py
python -B audit.py "$MEND" --after "$MENDREF"
```

* Sum `answer_mended` and `answer_corrected` over the two groups.
  The denominator is all original marks. Look at `answer_kept`
  separately. `extra_rows` may be required by the brief.
* The `recheck_` counts separate an explicit yes, a repeated no and
  an unlisted original label. `second_no_elsewhere` counts newly
  marked labels. A struck remark may legitimately disappear.
  The `joint_` counts give the outcome by kind of response.
* Matching is exact after trimming surrounding whitespace. Renames,
  combined steps, duplicate labels, unusual answers or malformed
  lines need manual review. Unsubmitted folders and empty tables
  are separate. A missing counter means zero. Counts are by original
  mark in a planted or ordinary proof. Not every mark in a planted
  proof is the plant. No program from a proof is executed.
