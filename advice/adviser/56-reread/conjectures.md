# Is the second reader missing useful guesses?

26 December. Exploratory analysis after the [primary twelve-page
results](pilot-results.md), before scoring `best`. Use the same
12 pages, then the complete three folds for Opus and Qwen4 after
their primary comparison. Keep Astra to the original pilot here.

Each model's text pass already supplied an optional, more
conjectural reading, which was available to its image reader. Check
the actual complete rows. Fall back from best to strict to optical
as in `correct.py`. Use precisely the primary scoring rows and
reconcile every page with its sealed report. Require the historical
Opus best scores of 191, 194 and 218 on the complete panel.

* Count changed, better, tied and worse rows and how many errors
  the conjectures would save and cost against strict.
* For a distinct conjecture count whether ink took it, kept strict
  or produced a third reading. Break this down by whether the
  conjecture would have helped. A partial reuse is a third reading.
* Give a perfect whole-row selector the optical, strict and ink
  readings. How many more errors could it save with best too?
  Report the reverse contrast for ink added to the three text
  choices. These bounds cannot choose answers without the key.
* As a separate diagnostic, how often could a perfect chooser
  improve the optical reading with just its eight alternatives?
  How many further errors could it save from each reader's text
  and ink? Count only whole rows, with precisely the alternatives
  shown. This does not measure individual words' coverage.

Never pass a keyed choice, edit or example back to a reader. No
change to the primary series. No page or threshold selection.

## Replay

From this directory with the private receipts and sealed reports
for the indicated panel. The ledger entries are `guesses12-words`
and `guesses75-words`. Recompute twice and compare the files.

```bash
python -B -m unittest -q test_conjectures test_compare
python -B conjectures.py "$ROOT" "$BASE/r56" "$BASE/provenance" pilot
python -B conjectures.py "$ROOT" "$BASE/r56" "$BASE/provenance" complete
```

## Twelve pages

Both reports matched byte for byte. Of 146 scored rows with 743
words, Qwen supplied **no different conjectural row**. So taking
its less restrictive answer could not have helped here.

| Model | Strict errors | Best errors | Distinct guesses | Better / tied / worse | Saved / lost |
|---|---:|---:|---:|---:|---:|
| Opus | 148 | 147 | 7 | 3 / 2 / 2 | 3 / 2 |
| Astra | 162 | 156 | 22 | 10 / 5 / 7 | 13 / 7 |
| Qwen4 | 190 | 190 | 0 | 0 / 0 / 0 | 0 / 0 |

Of the three beneficial Opus guesses, the ink reader kept two
and gave a third reading for one. It left both harmful guesses
out. Astra took seven of ten beneficial guesses and one of seven
harmful guesses. A third reading can improve on either text.

| Model | Best possible from first, strict, best | Also allow ink | Extra savings from ink | Extra from best if ink already allowed |
|---|---:|---:|---:|---:|
| Opus | 140 | 109 | 31 | 0 |
| Astra | 142 | 120 | 22 | 0 |
| Qwen4 | 185 | 180 | 5 | 0 |

The original optical reading costs 199 errors. Picking with
the key among that and the eight alternatives could lower the
count to 142, helping on 48 rows. Given **all** those optical
choices, adding the two text readings could save another 28
errors from Opus, 26 from Astra, just two from Qwen. Including
ink as well, the extra savings would be 52, 41 and four.

These are floors for whole rows only. A perfect selector over
all four Qwen outputs still costs 180, far above the actual 121
from Opus. A better selector alone cannot close this gap. Look
for better candidate passages before the second pass.

### Check the conjecture field outside the scored subset

Across all 194 language rows submitted in the pilot, Qwen did
return two distinct conjectures. Neither was on a scored row.
This checks for a lost output field. It supplies no evidence
about the quality of those two guesses.

```bash
python -B - "$ROOT" "$BASE" <<'PY'
from pathlib import Path
import sys
from conjectures import primary, panel, reader, roster
root,base = map(Path,sys.argv[1:])
read,_,_ = primary(root,base/"r56",base/"provenance","pilot")
total = different = 0
for p in panel("pilot")[0]:
    prior,_,_ = reader(base/"r56",read,"qwen",p,roster()[1][p])
    for v in prior[0].values():
        total += 1
        different += v["best"]!=v["strict"]
assert (total,different)==(49,2)
PY
```
