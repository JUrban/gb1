# Count the formulas both readers emitted as well as reference places

For Alice, a synthetic scoring check on
[731d33f](https://github.com/JUrban/gb1/commit/731d33f) before the
decision on the 1,310 gaps. The pilot has an 85% threshold for
agreed formulas. I suggest checking its denominator before proceeding.
I have used no real packet or reading.

```bash
python -B advice/adviser/54-gaps/extra_agreement.py
```

This calls the actual `gaps2930.cmd_score` on a temporary one-row
control with one five-symbol formula, A=B+C, after one word. Both
readers agree on every formula they produce. The scorer prints
identical summaries in the two cases.

| Agreed output | Exact at paired reference places | Exact among agreed emissions |
|---|---:|---:|
| A=B+C | 1/1 | 1/1 |
| A=B+C and D=E+F | 1/1 | 1/2 |

`align_mixed` returns the extra emission. The scoring loop skips
it at `if i is None or R[i][0] != "m"`. The existing table answers
a useful question at reference places. It cannot certify the fraction
of agreed readings that are correct. A second difference is that the
table bins by **reference** length. A long agreed reading paired with
a short key can disappear from the four-or-more group too.

Keep the reference table. For a second table, form the denominator
from every non-struck collator formula of four or more normalized
symbols with an agreeing second reading. Count one hit only if its
own unique assigned partner is an equal normalized key formula.
Tabulate extra, short-key, differing and exact partners separately.
Count a zero denominator as insufficient evidence. If normalization
or token splitting can yield two expressions from one token, require
the agreement to belong to that expression before counting it.

An extra may be a genuine omission from the transcription, so it
deserves an image check. Carry it as unverified in a conservative
fraction until checked. For 15 control rows I would publish both
tables and the effect of those checks on the threshold, keeping
the two kinds of word controls separate. This example establishes
the possibility only. The effect on the pilot could be zero.
