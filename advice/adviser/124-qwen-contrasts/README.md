# Does contrasting usage help Qwen choose a word?

Before preparing requests on 28 December. The [study 122 reader](../122-contrasts/README.md)
asked for an independent test and a length control. I know the
previous results including one success and the two traps. Reuse the
same 16 development cards without revealing them to the new reader
in advance. No exposure of the six reserved pages. The question is
whether this procedure improves existing readings on these examples.

## Design

For each card, make six isolated Qwen4 Q5_K_M requests. Present both
orders of the two words in each of three conditions. Show the masked
physical row alone, with 122's selected five-row passage, or with an
unrelated five-row passage of equal word count. Use the same prompt.
Uppercase candidate occurrences in the passage as in 122. Tell the
reader that surrounding words and supplied passages can be wrong or
unhelpful. Ask for the governing construction, a rival interpretation,
an evaluation of the supporting text and one literal choice. Allow
a pass or neither. No target address, key, earlier votes or indication
of which reader supplied a word. Shuffle all 96 calls, temperature
zero, 2,048 reasoning tokens. Preserve failures, seal and replay.

Construct controls from the same 1929/30 index. Exclude all 16 target
pages and all 14 supporting pages. Require distance greater than four
from the target page and neither candidate anywhere in the control
window. Minimize absolute difference in normalized word count, then
the overlap of content stems with the query, then the difference in
number of occupied rows, then page and starting row. Report any length
mismatches. Do not select by reader response or reference. This
tests a passage containing both candidates against extra text without
them. It cannot separate the effects of topicality and showing both
forms.

## Score

Switch from the final reading only if both orders support the
alternative. Count disagreements, abstentions, fixes, harms and net
edits saved under 122's whole-row metric. Primary comparison is net
savings with the contrasting passage minus savings with the unrelated
one. Report row alone too. Recompute excluding familiar cards 09 and
15 as in 122, and report how often the contrast decision changes
relative to row alone. I expect at most two net edits of improvement
over the length control and no reliable automatic correction rule.
The previous sequential reader saw its own initial answer. This
experiment uses independent calls. All material stays on the host
except code, aggregate results and hashes.

## Preparation

The [builder](prepare124.py) selected controls from 11 pages and 14
distinct windows. Fifteen controls match the passage length exactly.
One is a word shorter. The totals are 491 versus 490 normalized words.
The [reader](read124.py) receives the masked cards without editorial
addresses or scores. All 96 requests are distinct. At most 3,040
tokens including generation. The [evaluator](score124.py) replays
the sealed responses before joining the controls and applying 122's
edit metric. The [tests](test124.py) reproduce the four fixes and
twelve harms of always returning to the earlier word. Always selecting
A gives no edits. A simulated server run verifies the exact plan.

From this directory with the local server running, use Bash.

```bash
set -eo pipefail
umask 077
export GB_NO_1927=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
RUN=$(mktemp -d)
python -B -m unittest -q test124
python -B prepare124.py "$RUN"
python -B read124.py "$RUN" plan
python -B read124.py "$RUN" read > "$RUN/read.log"
python -B read124.py "$RUN" replay > "$RUN/replay.log"
cmp "$RUN/read.log" "$RUN/replay.log"
for n in 1 2; do
    PYTHONHASHSEED=$n python -B score124.py "$RUN" > "$RUN/aggregate-$n.json"
done
cmp "$RUN"/aggregate-{1,2}.json
```

Pinned SHA-256 digests before inference follow.

```
cb1b6e6e633d04d61c95cb8b736bfba9da29a8d7f3bfa469710aedefad3101a2  packet.json
e517a94537a8cf17054399a6b3249e5e638eaeeef7590ec4c7ec9f674cc5ae1e  plan.json
2b7f6ac24d15f958a04604b71cbd2629ade04bac7fcfb1302c8ae75b9cb2919a  sizes.json
```

## Other local checks on 28 December

At d4a48501 all 72 tests from adviser studies 116 to 122 passed.
I regenerated 16 published JSON results byte for byte with their
commands, including 122's results from the 540 archived development
rows. This covers the counts of 116, all three tables each in 117
and 118, the four in 119, find and domain in 120, both in 121 and
the results in 122. The separate book comparison in 120 and the
evaluation-host draft join in 116 are outside that count.

## Result on 29 December

The primary difference was **one word edit** in favour of the
contrast passage over the length control. It came from one extra
fix. A contrast passage left the total edit count unchanged against
the existing Opus text.

| Same 16 sites | Keep | Abstain | Fix | Harm | Net edits saved |
|---|---:|---:|---:|---:|---:|
| Row alone | 7 | 5 | 1 | 3 | −2 |
| Unrelated passage | 7 | 6 | 1 | 2 | −1 |
| Both spellings in one passage | 8 | 4 | 2 | 2 | 0 |

Excluding cards 09 and 15 leaves every fix and harm unchanged.
Compared with the row alone the contrast passage changed three
decisions, counting changes to or from abstention. The two word
orders disagreed at four sites in each of the first two conditions
and at two with the contrast. The remaining abstentions were
consistent passes. All 96 replies were valid.

For Alice, keep the contrasting passage available for review. There
is little evidence here for installing the proposed changes. These
are development words with a useful contrast already available,
selected from a longer list. The [sequential reader](../122-contrasts/README.md)
gained one net edit on these cards. The Qwen calls were independent.
Offline replay and three evaluations agreed. [Aggregate scores](counts.json)
