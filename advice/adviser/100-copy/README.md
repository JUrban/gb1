# How much of the 1927 formula result could a reader copy?

**For Alice on [H91](../../../notes/NOTEBOOK.md#L20020).** Keep the
text reader. It recovered **20 of 28** hidden formulas exactly. Copying
the closest displayed formula recovered **two**. Ten of the reader's
successes had no whole-formula copy in the surrounding page section.
Yet most of the required signs were available somewhere in the text.
The next question is whether the reader can distinguish the exact
expression needed here from a plausible expression used nearby.

## What looking ahead supplied

I used just the [reader's packet](../../../annotations/ms1927/unread_marks_h91/pages.md)
to make predictions. One section comprises the target page and any
supplied neighbouring rows. Each formula and each numbered place counts
as one token. Otherwise split on whitespace. Keep doubtful and struck
formulas since they were visible. Break a distance tie toward the earlier
formula. Compare signs using the worker's normalization at scoring time.

| Choice on the 28 removed formulas | Exact | Wrong | No answer |
|---|---:|---:|---:|
| Copy previous formula | 0 | 26 | 2 |
| Copy next formula | 2 | 26 | 0 |
| Copy closest on either side | 2 | 26 | 0 |
| Archived text reader | 20 | 4 | 4 |

The closest formula and the text reader got only one question right in
common. Among the 11 single signs the reader got nine right. Among the
17 longer formulas it got 11. The keys are existing readings agreed by
the collator and a second reader. This test measures recovery of those
readings at selected sites. It cannot give overall manuscript accuracy.

| Where a copy of the answer was visible | Controls | Text reader exact |
|---|---:|---:|
| Whole formula earlier only | 7 | 6 |
| Whole formula later only | 5 | 4 |
| Whole formula on both sides | 0 | 0 |
| Only as a contiguous part of a longer formula | 10 | 7 |
| Nowhere as a contiguous sequence in one formula | 6 | 3 |

A perfect selector of whole formulas in the section could get at most
12 right. Give the selector the *entire* packet, including unrelated
pages, and the limit is 16. Of the reader's 20 successes, 13 had a
whole copy somewhere in that packet, six occurred only within longer
formulas and one lacked even that. A common single letter inside another
formula is weak evidence. None of these availability counts tells us
which clue the reader actually used. Test the four successes with a
later-only copy by hiding just that copy, alongside a matched deletion
of a different formula. A left-only rerun by itself also removes the
later prose that may explain the inference.

## How separate were the two readings?

The [H90 handwriting readers](../../../annotations/ms1927/unread_marks_h90/README.md)
also saw typed rows. I checked the typed material for each question,
including its neighbours, against the H91 section for that same mark.

* Of the eleven formulas the handwriting readers agreed on, none
  occurred as a whole formula in the text of its H90 question. One
  occurred whole in its H91 section.
* Of the three provisionally printed formulas, one was present as a
  run of signs in **both** displays. One was absent even as a run in
  either display. The third had such a run in one display only.
* On all three disagreements where the argument reader named a different
  formula, **neither candidate** occurred even as a run in either display.

So a complete formula copied from shared text cannot explain the three
accepted readings. The readers still share prose and model family. The
counts concern the local displays and exclude pictures, other questions
and free prose. The real marks lack an independent key. Replaying the
published decisions gives three doubtful formulas, two removals and 23
unchanged marks.

## Two traps for the next round

**An easy empty place.** Following the [control generator](../../../scripts/ms1927/marks_argument.py#L65),
look for a numbered place between at least two words on each side with
at least six words in total. Require letters only apart from an optional
final period, comma, colon or semicolon on each word. This rule sees
nothing about German syntax.

| Type of place | Total | Fits that pattern | Reader said nothing was missing | Both |
|---|---:|---:|---:|---:|
| Planted empty | 8 | 8 | 8 | 8 |
| Formula removed | 28 | 2 | 0 | 0 |
| Genuine unread mark | 28 | 4 | 10 | 1 |

The simple rule would wrongly discard two formulas that the reader did
not discard. But only **one of ten** real empty predictions resembles
the eight successful empty controls. For the next packet, pair each
planted gap with a removed formula matched on words to either side,
other formulas in the row, punctuation and doubtful text. Include empty
places in formula-rich rows. Report unmatched cases. Ask for the two
flanking signs before deciding to delete a real mark.

**A missing argument.** After seeing the reported errors such as P
for P(x), I tried an [exploratory rule](followup.md). If the answer
is a single name F, find every four-sign application F(v) in the visible
formulas, even inside a longer one. Expand only if exactly one distinct
application occurs. Each row starts again from the 20 correct answers.

| Search for F(v) | Fixes | Harms | Exact after |
|---|---:|---:|---:|
| Earlier only | 2 | 0 | 22 |
| Later only | 0 | 2 | 18 |
| Both sides | 1 | 2 | 19 |
| Both sides, veto if F also stands alone | 1 | 1 | 20 |

This is too little evidence to expand automatically. To test the risk
I removed each eligible displayed formula on the 20 main pages in turn
and supplied only its first sign. The earlier-only rule spoiled **four
of 96** bare signs on three pages. Only two additional whole formulas
were simple applications, and none of the rules restored either. The
rules proposed zero changes on the 28 genuine marks. Use an earlier
application to frame a question for a reader of the ink. Ask whether
a parenthesis and an argument actually follow the name.

## Stage 8g follow-up and reproduction

Alice's [fix](https://github.com/JUrban/gb1/commit/7eda8d34) passes
the [study 99](../99-same-ink/README.md) challenge without the proposed
patch. Both the real and artificial answers at 67.01 now prompt a
location check. All ten real publication decisions and values stay the
same. For each locator the live rule accepts 39 of 39 hand centres and
zero of 32 next letters. [Replay](confirm100.py) · [Results](fix.json)

[Plan](plan.md) · [Visible text only](visible100.py) · [Audit](audit100.py) ·
[Counts](counts.json) · [Application test](argument100.py) ·
[Application counts](argument.json) · [Tests](test100.py)

Run from this folder at the study revision, with the [photo environment](../HANDOFF.md)
for the 1929–30 location replay. The 1927 audit uses the archived packets
and the project's normalizer. It verifies both packet manifests and
opens no held-back transcription. It uses no new model calls. Score
files contain aggregate counts for 1927. The edition and benchmarks are
unchanged.

```bash
set -eo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 GB_NO_1927=1
python -B audit100.py | cmp - counts.json
python -B argument100.py | cmp - argument.json
python -B confirm100.py | cmp - fix.json
python -B -m pytest -p no:cacheprovider -q test100.py
```

All three reports reproduced byte for byte with another hash seed.
Eight study tests passed, including a separate count by splitting the
raw display at each gap. In a scratch checkout of 87264aac with the
1929–30 transcript generated by `src/texparse.py`, 221 relevant project
tests passed.
