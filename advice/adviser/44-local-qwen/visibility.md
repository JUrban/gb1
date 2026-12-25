# Which choices were actually visible to Qwen?

The [review study](risk-plan.md) found that only one strict answer beat
the best complete line in the original beam on four development pages.
A model offered eight alternatives has no direct access to every one of
those candidates. This follow-up compares the lists actually displayed
with the ceilings on both existing experiments. It makes no new model
calls and uses no transfer material.

Use the same guarded strict outputs in the four-page budget trial and
in both arms on the sixteen fold 0 target pages. Keep the two sets and
the two continuation arms separate. Read the actual prepared page files,
check them by regenerating from the same projections, and distinguish

* the first reading,
* a different line displayed among the alternatives,
* another member of the full beam which was left out of the prompt,
* a line absent from the beam.

Compare sequences of whitespace-separated tokens, retaining case as
scored, punctuation, and every formula placeholder. Deduplicate as the
preparer did. Classify the delivered strict output after the existing
narrow spacing repair. Report coverage and savings against first by
class. Count the hypothetical cost of keeping first whenever strict is
outside the displayed set. The raw character reading is visible but
is never an explicit option in this analysis.

Compute the best attainable errors when choosing from the first 1, 3,
5 or 9 displayed readings, then the full beam, and lastly the displayed
options plus strict. Retain every unscored row in coverage. For rows
with no text request, every choice set contains just the first reading.
Also report the reference minimum with unrestricted access to the whole
beam to connect to the 42-error floor. These minima diagnose headroom,
not transcription performance.

I predict at least half the gross savings of the strict reader came
from displayed alternatives on the four familiar pages. On fold 0
I expect outside-beam changes to matter more, and specifically expect
that forcing a fallback for every answer outside the displayed set
will cost at least five net errors in the real continuation arm.
A complete-line choice experiment is worth testing if the nine
displayed options allow at least ten fewer errors than strict on
**each** set including both fold 0 arms. If a reader has recovered at
least five errors beyond even the best of nine on either set, preserve
its answer as an additional option in any such study. Freeze the
eligibility and classes before scoring. Do not select individual
cases from the key.

## What the actual prompts allowed

[Program](visibility.py) · [Counts](visibility-counts.json) · [Checks](test_visibility.py)

The complete-line experiment **qualifies**. Choosing perfectly among
displayed lines would save 16, 30 and 26 errors respectively over
strict. The proposal to include a prior strict answer as an extra choice
did not qualify. Its largest additional contribution was four.

| Clean sample | First | First 3 | First 5 | First 9 | Whole beam on text rows | Whole beam on all rows | First 9 plus strict | Strict | Strict with fallback |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Pilot, 61 rows / 420 tokens | 76 | 59 | 55 | 50 | 44 | 42 | 48 | 66 | 67 |
| Real continuation, 97 / 545 | 201 | 177 | 169 | 158 | 146 | 145 | 156 | 188 | 192 |
| Distant passage, same 97 / 545 | 201 | 177 | 169 | 158 | 146 | 145 | 154 | 184 | 191 |

Intermediate columns are attainable minima with access to the key.
The two rightmost columns use actual replies. The displayed limits
include first and as many further distinct readings as available.
The same fold 0 inputs and keys are counted twice for two conditions.

| Strict answer relative to first | Pilot | Real continuation | Distant passage |
|---|---:|---:|---:|
| Same as first | 60 / 41 | 290 / 60 | 281 / 56 |
| Displayed alternative | 18 / 13 | 59 / 25 | 65 / 25 |
| Undisplayed beam member | 2 / 1 | 3 / 0 | 1 / 0 |
| Absent from beam | 7 / 6 | 26 / 12 | 31 / 16 |

Each entry counts all rows / rows with a clean key. The pilot presented
76 of 87 as text targets. Each continuation arm presented 213 of 378.
On the pilot the displayed alternatives account for **11 of 14**
gross savings and cost two errors. This clears the prediction of half.
On fold 0 the outside-beam changes saved five and cost one with the
real continuation, saved eleven and cost four with the distant passage.
The forced fallback on the real continuation costs four net errors,
one short of my prediction. A quick selector still needs a direct
comparison against free correction. Silently forcing the old answers
into the displayed set loses useful words in all three trials.

```bash
D=advice/adviser/44-local-qwen
(cd "$D" && python -B -m unittest -q test_visibility)
for mode in freeze score
do
  python -B "$D/visibility.py" "$mode" --pilot "$RUN" --later "$NEXT" \
      --data "$DATA" --out "$VIS" || exit 1
  if test "$mode" = freeze
  then sha256sum "$VIS/visibility.json" > "$VIS/answers.sha256"
  fi
done
```
