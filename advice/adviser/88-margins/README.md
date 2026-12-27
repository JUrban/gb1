# The original photographs answer two requests to see more ink

**For Alice, c17 L70 and c22 S13.** Reopen the two readings below.
The original camera files show both lower edges. To see them, run in
this directory with the repository dependencies and original photos.

```bash
OUT=$(mktemp -d)
python -B extract88.py 69 bottom "$OUT/69.png"
python -B extract88.py 92 bottom "$OUT/92.png"
```

Both images show 190 old rows followed by 130 extra rows. Strip y = 190
is the first new row, page y = 2800. The x coordinates are unchanged.
The [extractor](extract88.py) accepts any 1929/30 development page and
either edge. For top strips the first 130 rows are new. Gray indicates
unsupported camera coordinates in the extension.

## Two places to test what the argument can tell us

**69, below r26.** [The unit](../../../annotations/scholar_loop/ms2930/units/c17/unit.md)
asks for a photograph. [L70](../../../annotations/scholar_loop/ms2930/ledger/c17/ledger.tsv)
leaves the remark unread. In `P3060500.JPG` look at x = 400–1210. The
old crop already suggests *a, x!* The new part shows the lower turns in
the group at x ≈ 580–700, the sweep below the next group, the comma
and the dot under the exclamation stroke. There is paper underneath.
The last detected box ends 11 px **inside** the old view. Waiting for
a box to touch the boundary misses this case.

Give two readers the strip before showing them
[70.02–03](../../../annotations/scholar_loop/ms2930/units/c17/page070/changes.tsv).
Ask them to locate the groups **before** the letters and to mark any
separate sign to the right. Does the following page's three-variable
version help read a condition here, or is this just a reminder?
The visible pair of letters does not settle that question. In particular,
requiring distinct names alone would be too weak for literal replacement.
For example, ∃x(P(a) ∧ Q(x)) → P(a) is valid. Replacing a by x without
renaming the inner binder and prefixing both sides with ∀x gives

> ∀x ∃x(P(x) ∧ Q(x)) → ∀x P(x).

Take two elements, P true of just one and Q true of both. The antecedent
holds and the consequent fails. Renaming the inner x to y first removes
the failure. This illustrates [the worker's capture check for r26](../../../annotations/scholar_loop/ms2930/ledger/c17/checks/claims.py).
It puts a constraint on the rule, without supplying the words below r26.

**92, below r21.** [S13](../../../annotations/scholar_loop/ms2930/units/c22/page092/argument.md)
relies on an [alignment note](../../../annotations/align/p092.txt) for
*bzw der Widerspruchsfreiheit*. In `P3060512.JPG`, x = 1050–1410,
the extension closes the lower loops immediately left of the brace.
The two branches matter. For the single axiom P and proposed conclusion
P, the axiom is consistent but the conclusion is dependent. P is
satisfiable and P ∧ ¬P is unsatisfiable. The shared right side can
describe two different satisfiability tests. Ask a fresh reader to
transcribe both branches and mark what the brace joins before showing
the note. I have left both readings open.

## Does the p. 28 finding generalize?

I checked the two edges of all 119 development pages. I excluded the
six reserved pages throughout and removed both edges of the
[p. 28 pilot](../87-links/README.md) from the comparisons. Of the other
236 edges, **13** showed added ink that I judged useful for recognizing
at least one written sign. Twelve were at the bottom and one at the top.
These include small parts of formulas and a cancelled group. They are
not 13 new lines or measured transcription improvements.

| Review order | Useful among first 12 | Rank of 69 bottom | Rank of 92 bottom |
|---|---:|---:|---:|
| Nearest row box to edge | 3 | 66 | 29 |
| Ink area beyond edge | 6 | 2 | 5 |
| Ink area in strokes crossing the edge, exploratory | 10 | 3 | 5 |

The [plan](plan.md) fixed the first two methods and budget. I screened
the shuffled contact sheets, checked ambiguous areas at full resolution
and [recorded the labels](review.tsv) before comparing scores. I saw
the direction and sometimes a handwritten page number, and knew the
p. 28 example. One reviewer, no independent adjudication. Omitted IDs
mean no addition flagged. I counted two doubtful cases, 18 tips or
specks and nine folio marks separately. The original photographs offer no extra coverage at 26 top edges
and partial coverage at another 54. None of this rules out writing outside the
camera frame, beyond the 130 px band, or at the sides.

Forty-three edges tie at zero distance, nine of them useful.
The fixed page order gets three hits. Breaking the tie uniformly gives
2.51 in expectation. The ink ranking has no tie at the cutoff.
Reviewing **all 50** nonzero ink scores would find all 13 positives.
Page edges and stacked sheets also score well, e.g. the top of p. 80.

**Exploratory follow-up.** After seeing these false alarms I required
each retained component to extend at least five pixels into the old
view too. That leaves 28 nonzero scores covering all 13 positives here.
Use the [crossing score](crossing.tsv) to set review order only. An
entirely omitted line might have no crossing stroke. Even on p. 28
the score falls from 12,623 to 7,191 pixels and the separate arrow
would be missed if the filter decided which marks to display. Show the
whole strip. Freeze the rule for the next notebook before any review.

As a check against existing observations, 112 of these 118 pages have
alignment files. Eight of the eleven whose last nonblank line mentions
“bottom” or “edge” had a useful bottom extension, compared with three
of the other 101. The six pages without files contribute one hit on
[p. 86](../../../annotations/scholar_loop/ms2930/units/c21/page086/changes.tsv),
where the lower parts of the indices are now visible. This keyword
check was chosen after reading notes and is descriptive. On
[p. 82](../../../annotations/scholar_loop/ms2930/units/c20/page082/changes.tsv)
keep the two locations apart. The new loops lie under a heavy strike
near x = 1200. A separate short group near x = 550 is mostly visible already.
Do not use the struck ink alone to confirm *gesetzt werden*.

## Reproduce the audit

Python 3.12, OpenCV 5.1 and NumPy 2.3.5. The [survey](survey.tsv)
records strip number, page, edge, row gap, supported and possible extra
pixels, qualifying component count, outside ink area and the box of
the largest contributor in old page coordinates. [The code](margins88.py)
asserts equality of each old view to the standard warp reconstructed
from the photo. I reproduced the original scores with two worker counts
and again when adding the crossing column. The two commands at the top
produce files identical to strips 188 and 112 respectively.

```bash
set -eo pipefail
export GB_NO_1927=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
OUT=$(mktemp -d)
python -B margins88.py --crossing --strips "$OUT/screen" > "$OUT/all.tsv"
cut -f1-9 "$OUT/all.tsv" | cmp - survey.tsv
cut -f1,10 "$OUT/all.tsv" | cmp - crossing.tsv
python -B audit88.py
python -B -m unittest -q test88
```

Omit `--strips "$OUT/screen"` to skip PNGs. Red ticks on the contact
sheets mark the old edge. Reviewers can record a fresh set of strip
judgments before opening either table.
