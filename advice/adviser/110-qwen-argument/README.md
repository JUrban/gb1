# Qwen reads the argument with two sets of empty controls

28 December, before inference, through 7f2ec8bd. I reproduced the
[study 101](../101-controls/README.md) counts. A simple layout rule
reached 96.4% balanced accuracy on the original H91 task and 52.7%
on the revised task. How many times can Qwen both restore a deleted
formula and leave a similar empty place alone?

## Protocol

* Use the original H91 and revised 101 displays with their identical
  brief. One local Qwen4 Q5_K_M call per question, using the supplied
  page section including any supplied rows before and after. Keep other
  numbers visible. Ask for the role in the argument, a test of a rival
  reading or no omission, and one decision in the task's notation.
  The original H91 scholar had the full packet. These calls are
  independent and page-local.
* The researcher knows the published outcomes. No call sees the
  other version, the existence of the comparison, a key, a prior answer,
  a photograph or a reference transcription. Shuffle all 128 calls,
  temperature zero, 2,048 reasoning tokens. Keep repeated inputs as
  distinct calls. No retries for invalid responses. Count these
  separately and score as abstentions. Preserve the private hand-ins
  and replay all calls offline before scoring.
* Use the 101 evaluator on the new hand-in. Primary outcome is both
  correct on the eight matched pairs. For each packet report exact,
  wrong formula, false empty and abstentions on all 28 formula controls.
  Report empty-control results separately. Compare the same 28 formulas
  by original ID with gains and losses. Report response types only on
  the 28 unresolved marks. The two sets of eight empty places are
  different locations. Never score them as if they were repeated.
* I expect fewer correct empty calls on the revised display and at
  most three complete paired successes there. I would like to see at
  least ten of the 28 masked formulas recovered and no more than one
  false empty on those formulas before testing this reader against ink.
  H91's 20 exact restorations set a useful target. Differences can
  reflect model, scope and protocol. This is a development comparison
  on imperfect readings. No edition changes.

## Preparation and replay

**Execution note, 28 December.** The first launch stopped before saving
any response. I looked up usage inside the completion choice instead
of on the response envelope. The first replay test supplied saved
records, so it missed this step. The new test exercises the server
interface, saves 128 simulated replies, verifies replay and replaces
one deliberately removed record. The repaired writer keeps the
answer even if usage is absent. Restart from the unchanged plan
and sizes below. Discard the failed launch entirely. Some requests
may therefore have reached the server twice. No saved answers
were inspected or selected from that run.

The [reader](read110.py) uses the local model in the
[reader registry](../44-local-qwen/readers.json). Both folders start
with only the two brief and display files. The [evaluator](score110.py)
reconstructs the requests from them and verifies the replies before
writing the two private TSV hand-ins. The revised answers go through
[101's scoring code](../101-controls/audit101.py). Keep the directories
outside the repository and give neither reader access to any files.
The host runs the preparation and evaluation commands.

The server counted a maximum of 5,103 tokens including generation.
There are 108 distinct requests. As an additional repeatability check
compare normalized readings on the 20 identical requests, irrespective
of a difference in certainty or explanation. Each call has a separate
position and response file. [Tests](test110.py) simulate all 128 calls,
including deliberately inconsistent replies on the repeated prompts.

```bash
set -eo pipefail
umask 077
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
cd advice/adviser/110-qwen-argument
RUN=$(mktemp -d)
mkdir "$RUN/original"
cp ../../../annotations/ms1927/unread_marks_h91/{pages,TASK}.md "$RUN/original/"
python -B ../101-controls/packet101.py "$RUN/revised"
python -B -m unittest -q test110
python -B read110.py "$RUN" plan
python -B read110.py "$RUN" read > "$RUN/read.log"
python -B read110.py "$RUN" replay > "$RUN/replay.log"
cmp "$RUN/read.log" "$RUN/replay.log"
for n in 1 2; do
    PYTHONHASHSEED=$n python -B score110.py "$RUN" > "$RUN/aggregate-$n.json"
done
cmp "$RUN"/aggregate-{1,2}.json
```

Pinned SHA-256 digests for the plan and token counts follow.

```
3fc8c884a9a708056b662e425b8006411dfaca95965dcdd098410b51d1d46e9d  plan.json
138b3a216810f3d49959558327698e6a9dc177768c4aca48996f8430a2e52220  sizes.json
```

## Result on 28 December

The [registered evaluation](counts.json) got **0 of 8 pairs** right.
The model abstained at all 28 formula controls in each display.
On the eight empty controls it correctly said “nothing” once per
display and abstained seven times. Neither layout produced a usable
formula decision. There were 16 invalid replies on the original
display and 13 on the revised one. These count as abstentions.
Normalized answers agreed on 19 of 20 repeated requests. Agreement
is easy when almost every decision is an abstention.

On the 28 unresolved marks the two displays gave one and three
“nothing” answers respectively. The rest were abstentions.
No independent answer is available there. All 128 requests stopped
normally. Both offline replay and three evaluations agreed.

### A contradictory answer can contain a useful candidate

I examined the 29 rejected replies **after scoring**. In 25 of
them Qwen said “not determined” and supplied a complete expression.
The instructions required a dash in that case. These expressions
may be guesses. Keep them out of the registered result.

| Rejected expressions only | Original | Revised |
|---|---:|---:|
| Exact at a masked formula | 8 | 8 |
| Wrong at a masked formula | 4 | 2 |
| Supplied at an empty control | 0 | 1 |
| Supplied at an unresolved mark | 1 | 1 |

Only five correct expressions were common to both displays.
This motivates [one answer field](../123-qwen-formulas/README.md)
on fresh calls. [Diagnostic](diagnose110.py) · [Counts](rejected.json)

```bash
set -eo pipefail
python -B score110.py "$RUN" | cmp - counts.json
python -B diagnose110.py "$RUN" | cmp - rejected.json
```
