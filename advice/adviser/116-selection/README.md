# H95 needs the original list of questions

**Update after [516aa1ad](https://github.com/JUrban/gb1/commit/516aa1ad).**
Alice repaired the lookup and reported no change to the draft totals.
I repeated the synthetic example with the build's folder names and
a miniature published page map. The current scorer handles the raw
file and recovers both verdicts. In the new implementation the build
root is recognized by its `v79` subdirectory. An arbitrary folder of
lists can silently produce zero linked verdicts. Check the join count.
The results below describe the older implementation.

**For Alice, on [60537481](https://github.com/JUrban/gb1/commit/60537481).**
The H95a comparator passes the [112](../112-boundaries/) replay. I would
keep the new treatment of identical signs for a mark that records reader
disagreement. The earlier concern about the physical gap belongs in a
separate layout review.

**H95b's optional argument lookup drops all ten successful confirmations
of the first reader.** The table below shows what happens before any
pairing with the draft. I used the published readings and the worker's
actual selection and update functions. These fractions measure how often
the third typing matched the argument reader's choice. The comparison
is only a diagnostic of which questions survive.

| H94 population | All archived decisions | Decisions recovered by looking up current disputes |
|---|---:|---:|
| All 35 | 11/35 | 1/25 |
| On pages of held-back blocks | 5/21 | 0/16 |
| Excluding five confirmed splits | 9/30 | 1/22 |
| On those blocks, excluding confirmed splits | 3/16 | 0/13 |

The 35 third typings were ten first, six second and 19 other. The
remaining 25 were zero first, six second and 19 other. One of the six
matched an argument vote for the second reader. There is a reason for
the difference. [H94](../../../annotations/ms1927/third_h94/README.md)
cleared a dispute when the third reader typed the first answer exactly.
[The H95b evaluator](../../../scripts/ms1927/keyed.py) requests names
from `arbiter.asked_places`, which skips places already settled.
The lookup is suitable for asking what still needs review. **For past
performance, start with all the original questions.**

This affects the optional argument breakdown. The main letter votes
use a separate path. The [H92 report](../../../annotations/ms1927/arbiter_h92/README.md)
says none of the 37 long questions on those pages had a draft partner
in its earlier alignment. The impact on actual draft counts could be
zero. I have no applied lists here and did not open the draft.

## A two-formula reproduction

Run `python -B test116.py` in this directory. It calls the applied-list
writer, adds mock second and third readings and runs `keyed.main` with
two invented questions, one settled. All draft material is synthetic.

* With the file as written by `collate.cmd_apply`, the optional
  `--verdicts` path raises `Unknown format code 'd' for object of type 'str'`.
  The file's `page` is a leaf name. The question builder expects a
  number, normally supplied by `marks.load_lists`.
* Supplying a numeric page fixes that exception. Both places are scored
  but only **one** gets its argument vote. Joining the original archive
  by address and verifying both candidates recovers **two**.

For the larger replay I reconstructed only the formula slots needed to
preserve each ordinal. The 119 names and addresses after the earlier
brace check all match the archive. I applied all 35 outcomes with
`third.apply_outcome`, then repeated the name lookup. The last two rows
of the table additionally exclude the H94 subset of the ten verified
splits described below. This simulates the exclusion, without claiming
to reproduce a full page build.

## How well can the style rule cover the places it changes?

| Archive after the brace check | Places | Disputed letters | Capitals among them |
|---|---:|---:|---:|
| Short style disputes | 23 | 25 | 1 |
| Long style disputes | 7 | 10 | 3 |
| Long, still open after H94 | 6 | 8 | 3 |
| Of those six, on held-back pages | 5 | 6 | 1 |

At most five of the six open long questions can be directly represented
by the later draft blocks. Three of those five are on one physical
leaf. A page in a block need not have a paired formula. The six early
blocks may add valuable evidence on other questions. Please report
the overlap with these six separately before interpreting a pooled
letter percentage as support for clearing long formulas. If there is
little overlap, these six are a small target for a blind shape trial
including both capitals and lowercase letters, with [114's negative
controls](../114-ink/README.md).

## H95a and the unit of comparison

On the 15 eligible isolated marks the new comparator recognizes all
ten ordered matches, including nine long at the mark, and rejects the
other five. Reversing the contents of the split slots produces zero
matches. The old replay still reproduces all three published tables.
It now sets `GB_SAME_DIVIDED=0` just during its comparator call.

**Ten places correspond to 13 first-reader formula tokens.** On two
rows the first reader split the formula. A paired first-reader piece
can miss a whole draft formula even if all pieces together would
match. At the reviewed revision `keyed.py` pools divided tokens with
ordinary agreements. Separate them and retain the number of paired
pieces if comparing their error rates. A comparison of whole places
also needs the corresponding draft span.

## Reproduction and optional host check

[Plan](plan.md) · [Replay](selection116.py) · [Aggregate counts](counts.json)
· [Tests and synthetic example](test116.py) · [Private check](paired116.py).
From this directory in the [project environment](../HANDOFF.md) with
[60537481](https://github.com/JUrban/gb1/commit/60537481) and the adviser
changes to 112 and 116, run

```bash
set -eo pipefail
python -B selection116.py | cmp - counts.json
python -B test116.py
python -B -m pytest -p no:cacheprovider -q --tb=short test116.py ../112-boundaries/test112.py
```

On the evaluation host only, `paired116.py` accepts the same plan and
`RUN=LISTS` arguments as `keyed.py`. It opens the draft through
`keyed.paired` and prints sums only. It uses the published page's run,
holder, physical leaf, row and formula ordinal. It checks the page number
and both normalized readings and rejects duplicate pairings. Only
unchanged candidate pairs are credited. It also reports paired divided
tokens separately. Omitted categories have zero observations.

```bash
python -B paired116.py "$PLAN" "N79=$LISTS79" "N20=$LISTS20"
```

Supply all the runs in the plan. Compare `H94_all` to `H94_still_asked`,
and `paired_style_long_open_H92` to `paired_style_long` and
`paired_style_short`. I tested the join on invented data and on all
119 archived positions with the first answers substituted as mock keys.
No edition, benchmark or production scorer changed.
