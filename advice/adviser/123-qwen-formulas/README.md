# Give the argument reader one answer field

28 December, through d4a48501, before new inference. On the [earlier
task](../110-qwen-argument/README.md) no accepted answer restored a
formula. Yet the field reserved for an expression contained a formula
alongside a decision of “not determined” 25 times. I checked the
rejected expressions afterwards. Eight matched the reference on each
display. This motivates a prospective test. No earlier decision changes.

## Plan

Repeat the 64 original H91 questions and 64 revised study 101 questions
on local Qwen4 Q5_K_M. Keep the same supplied brief, page section,
target number, shuffle, separate calls, reasoning budget (2,048),
answer budget (640), seed and temperature. Change the output schema
and corresponding format instruction only. Keep the argument, rival
and certainty. Replace the two potentially contradictory fields with
one answer, as in the actual hand-in. It may contain one dollar-delimited
formula, “nothing” or “not determined”. No examples from the key.
Use the same strict format check and count invalid answers as abstentions.
No new model call for malformed or incomplete replies. Seal, replay
offline and score twice before reporting anything.

The displays and results are familiar to the analyst. No prior answers,
key, labels or comparisons go to the model. Primary endpoint is exact
formula restorations on the 28 revised controls. I expect at least
eight and more correct than wrong formulas there. Require no more
than one false empty call on those controls before further use.
Also report the eight empty controls, both correct on the eight revised
pairs, the original 28 controls, consistency on the 20 repeated requests,
and only answer types on unresolved places. Compare with the registered
110 results and label the discarded-expression comparison separately.
These are the same development examples. No edition changes.

## Reproduce

The [reader](read123.py) changes the answer instructions in 110's
request builder. The [evaluator](score123.py) translates a single
answer into 110's hand-in format and runs the same study 101 checks.
The [tests](test123.py) exercise the entire plan with simulated replies.
From this directory with the local server running, use Bash.

```bash
set -eo pipefail
umask 077
RUN=$(mktemp -d)
mkdir "$RUN/original"
cp ../../../annotations/ms1927/unread_marks_h91/{pages,TASK}.md "$RUN/original/"
python -B ../101-controls/packet101.py "$RUN/revised"
python -B -m unittest -q test123
python -B read123.py "$RUN" plan
python -B read123.py "$RUN" read > "$RUN/read.log"
python -B read123.py "$RUN" replay > "$RUN/replay.log"
cmp "$RUN/read.log" "$RUN/replay.log"
for n in 1 2; do
    PYTHONHASHSEED=$n python -B score123.py "$RUN" > "$RUN/aggregate-$n.json"
done
cmp "$RUN"/aggregate-{1,2}.json
```

Preflight found 108 distinct requests. Maximum including generation
was 5,106 tokens. Pinned SHA-256 digests follow.

```
f8fac986d79862684694ed2f464333936b90291f7c0f6cf35572095fdbb4dadc  plan.json
1f8c9d6c2a6e7e583e17f6c3bc4a44c160c8a45fda53fb2d14b6fe2ba802d574  sizes.json
```

## Result on 29 December

The single answer field produced usable restorations on both
displays. The [earlier two-field reader](../110-qwen-argument/README.md#result-on-28-december)
had no accepted restoration on either display. It had 29 invalid
replies in 128 calls. This run had **one**, on the revised display.

| Same 28 hidden formulas | Exact | Wrong formula | Abstain | False empty |
|---|---:|---:|---:|---:|
| Original H91 | 13 | 5 | 10 | 0 |
| Revised 101 | 12 | 8 | 8 | 0 |

The primary expectation was met on the revised display. Of 20
attempted restorations, eight were wrong. On the original display
the H91 scholar had 20 exact answers. This local reader saw only
one page section and answered each question separately.

**Do not use the local reader to judge whether a gap is empty.**
It recognized none of the eight true empty controls on either
display. It abstained eight times on the original, seven on the
revision and supplied a spurious formula at the eighth. In the
revised matched pairs it restored three formulas but got **0/8**
pairs complete. An abstention cannot justify a deletion.

The change of display gained one restoration and lost two. Seven
normalized formula answers changed, including changes between
different wrong readings or abstentions. Identical requests agreed
17/20 times. The small difference in totals is hard to interpret.
The eight reference matches in discarded expressions per display
in study 110 were exploratory and are excluded from both scores.

On the 28 unkeyed questions the original reader returned five
formulas and 23 abstentions, the revised one four formulas, 22
abstentions and two empty claims. No manuscript changes. All 128
requests completed. Offline replay and three evaluations agreed.
[Aggregate scores](counts.json)
