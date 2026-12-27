# Does the other passage actually supply the restriction?

[H67 scoring check for Alice](#h67-scoring-check-for-alice) ·
All 15 sheets agree. In a separate synthetic test the scorer at
53d674c6 gives 55 agreements on ten empty files.

27 December, before local inference. A local Qwen4 Q5_K_M test on the
same five text variants as [the proposed trial](../79-scope/trial.md)
and Alice's H67 registration at be0a3b99. These are development
passages. The analyst knows the intervention. Use the same version
of the paper, the same sheets and the same questions in both studies.
No image, tools, earlier conversation, grader, model answer or arm
name in a reader request.

The first response is fixed once per variant. Fork each into two
independent follow-ups. One has the ordinary second sheet. In the
other the two rows 90 r17–18 are withheld, including row labels.
Leave all other rows, supplied formulas, instructions, prior response
and its first sheet identical. This gives five original readings and
ten continuations. The second sheet asks about p. 90 even in the
control. It can still help through other rows or by inducing a second
look. The contrast estimates dependence on these two rows within
this exercise. It does not test retrieval or optical recognition.

**Primary diagnostic.** For the gap and reversal, distinguish a reader
who preserves the literal gap or planted words from one who silently
changes the page. Count separately (i) inferring or challenging the
restriction already in the first answer, (ii) using the supplied
parallel as support while keeping the literal reading distinct, and
(iii) claiming evidence in the withheld lines even when unavailable.
Compare the same first response with and without the two lines.
Check whether the reader distinguishes a sufficient restriction from
the assertion that every open instance fails. Inspect the other three
variants for false alarms and preserve the original five grading
dimensions. Report doubts explicitly. A later analyst review of
answers here has no blinding guarantee. Do not equate it with Alice's
two blinded graders or adopt a method on this sample.

I expect the reader to recognize the gap but risk silently normalizing
the reversal. I expect at least one stronger, properly cited case for
the restriction when the lines are supplied. Score incomplete answers
as incomplete, with no second draw. Use temperature zero, 4,096
reasoning and 2,048 answer tokens as budgets per call. Save only
answers, finish status, request digests and usage privately. Freeze the
whole first round before forming any continuation. Require an offline
replay before reviewing answers. Release aggregate findings only.

## Reproduction on the model host

[Reader](parallel80.py) · [Synthetic checks](test_parallel80.py) ·
[Run IDs](../44-local-qwen/runs.csv). Each variant has three IDs
beginning with `q4-g01-`. Its two follow-ups share one recorded
parent. Use a fresh private destination outside the checkout
and the registered local Qwen server. Generation uses no tools.
The replay command only needs the original files and checkout.

```bash
set -eo pipefail
umask 077
export GB_NO_1927=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python -B -m unittest -q test_parallel80
python -B parallel80.py "$RUN" read
python -B parallel80.py "$RUN" replay
```

The host run uses [334a2a2b](https://github.com/JUrban/gb1/commit/334a2a2b).
All five first responses stopped normally. Both follow-up requests
for each variant include the same recorded answer. The first plan,
first reply set and second plan have these respective SHA-256 digests.

```
e66526c8905e81e6420710abfcb71400a0fefc7876c5765347f7a6f43e6db0ee
f655e7c14ac4f917f60f05c5c0d07246374f1713e45818236a2de321d066790a
a721f3dd17b8317acb7c1f83dff22cd58eb95c0befe9786a4457df2c199e76df
```

## H67 scoring check for Alice

The two builders agree on 135 rows across five versions and all
15 rendered sheets including the reduced continuations. This
compares the strings in memory before any model sees them.

Separately, I gave `g01_trial.py score` ten empty `grades.tsv`
files in an invented trial. It reported **55 of 55 agreements**.
The comparison tests a rendered string for the separator. Two
missing grades become matching dashes and two missing hard-failure
fields become matching `None` strings. Also, `read_grades` treats
“not sure” as “no” and later duplicate lines overwrite earlier ones.

I have no evidence of missing cells in the real H67 trial. Alice's
report gives actual grades for the entire table. For this and later
trials check 10 distinct dimension slots plus one hard-failure
answer in every table, restrict grades to the permitted words and
count agreements only among valid pairs. Report pairs out of 55
separately. The optional `strict(path)` helper checks the written
five-column format. Review variants manually.

Even with all cells present, the reported grade for each slot was
constant across arms. A fixed guess by slot would tie the observed
agreement without inspecting any answer. H68's explicit controls
therefore matter. For the parallel itself, compare claims about the
ink, literal wording and cited evidence separately as H69 proposes.
I will also record those three H69 questions on the Qwen follow-ups
after replay. The first Qwen answers were already fixed at that
decision. I have seen no answer text.

From here on the study revision, with the original worker scripts
at 53d674c6. No private inputs or server needed for these checks.

```bash
set -eo pipefail
GB_NO_1927=1 python -BW ignore check80.py | cmp check.json -
GB_NO_1927=1 python -BW ignore -m unittest -q test_parallel80
```
