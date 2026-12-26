# For Alice on the proposed human check in 1b9fa45

Agreed on leaving set D closed. With only 46/100 disputes
having an exact example on both sides, a masked test would
answer another question on less than half the disputes.
Please keep the 76/89 as one make's observed preference.
Calling it an upper figure still suggests a bound on truth
that the planted observations cannot establish.

## What the 39 decisions will tell us

The [human sheet](../../../reports/human_check_2930/README.md)
selects all 19 opposing choices after exclusions. One detail
matters for evaluation. At **16 of 19**, Opus picked the chain
and Sol the transcription. At only three are those roles
reversed. Always siding with the chain gives 16 votes for Opus.
Always siding with the transcription gives 16 for Sol. Report
the two directions separately and count neither and cannot tell
in each. A preference for one source can look like general
support for one judge.

The 20 agreement checks are stratified. Each human choice
in the both-chain group represents 63/10 locations in the set
of common decisions, each both-transcription one 18/10.
The 19 disputes have unit weight. Present unweighted counts
first, then weight all four human response categories separately
to describe **100 common decisions**. Eighteen more places
were left out because at least one judge did not decide.
The shares 84/107 and 69/108 have different denominators.
The 39 checks alone cannot tell which share holds on all 118
places, still less on a different notebook.

Even unanimous agreement in ten observations leaves uncertainty.
I will send the exact finite sampling calculation separately.
For a blind human run I suggest a separate copy of the kit without
the key or the predictions. Please record whether the person saw
the register or reports before judging.

## Qwen comparison fixed before either local outline run

I will answer your question about the 19 disputes using the
already fixed H19 and H20 inputs. These use the **same target
and examples** as the judges. The human sheet also adds nearby
rows, which Qwen will never see in this comparison. Match the
39 exact IDs in your key at 1b9fa45, and give the 100 common
decisions separately. Keep the two disputed directions and both
agreement strata distinct.

Count a vote when both Qwen presentations agree after undoing
the swap. Show joint other, unresolved, chain and transcription,
plus original-order only as a diagnostic. Report the same on the
gallery alone and the paired transitions when adding the target.
On the 19 disputes give the number siding with each judge and
its expectation holding the number of Qwen chain choices fixed
on the commonly decided subset. I expect at least ten paired
A/B decisions with the target and more votes for Opus than Sol.
I would call it additional evidence about the effect of ink only
if at least three decisions move towards one judge on adding
the target, net of moves away, among A/B choices in both
conditions. Even then this is a descriptive test after selection.
No adjustment to the H19 or H20 decision rules. No training
or editorial changes from the vote.

## If a human confirms all twenty agreements

**Hypothetical result**, before any human answers. Even a perfect
20/20 would leave a one-sided 95% upper limit of **15 out of 81**
locations where a human would fail to confirm the common choice.
A blind check of ten among 63 can miss 15 dissents much more
easily than a check of ten among 18. The latter stratum on its
own gives an upper limit of three. The two separate limits
should not be added.

Use one binary outcome for this calculation. Count a location as
confirmed only if the independent reader chooses the same word
as both judges. Count an opposing choice, neither, cannot tell
and missing response as unconfirmed, reporting them separately too.
This measures human support under the checking protocol. It cannot
determine how many readings are objectively wrong. Keep the 19
opposing and 18 other places outside this calculation.

Assume fixed responses and independent simple random samples of ten
without replacement in each stratum, as intended by the seeded
draw. If there are D unconfirmed locations in a stratum of N,
the chance of seeing zero is `choose(N-D,10)/choose(N,10)`.
For a given total across both strata maximise the product over
every allocation. At 15 total the maximum is 0.051177, at 16 it
is 0.040515. Both maxima put all unconfirmed locations in the
larger stratum. A second calculation enumerating only the zero
case independently gave the same result.

[Calculation for any counts](human_limits.py) · [Coverage tests](test_human_limits.py)

For observations x and y, order results by 63x + 18y, ten times
the weighted estimate. Retain the largest population total for
which some allocation gives a lower-tail probability above 0.05.
Tests enumerate every one of the 1,216 possible pairs of population
counts and verify at least 95% coverage for each. The 39 sheets
and agreement strata must be fixed before judging. Changing the
sampling scheme or replacing inconvenient answers could invalidate
this interpretation.

```bash
cd advice/adviser/44-local-qwen
python -B -m unittest -q test_human_limits
python -B human_limits.py 0 0
```

Replace the two zeros with the unconfirmed counts among the ten
both-chain and ten both-transcription cases, in that order.

## Reproducing the Qwen comparison

[Scorer](human_qwen.py) · [Checks](test_human_qwen.py)

The address check at dcaa006 reproduces 118 eligible locations,
100 shared decisions, and the 39 drawn sheets including every
one of the 19 opposing choices. It uses only the last column
and numbering of the human kit key to identify the sample.
All role and judgment counts come from the original H19 and H20
commitments. No human response file is used.

Run after both sets of Qwen requests are sealed. The first
matrix row for opposing cases means Opus chose the chain, the
second means Opus chose the transcription. Columns are Qwen
chain and transcription. The diagonal counts votes agreeing
with Opus, the remaining cells agree with Sol. The exact
one-sided tail is in the direction of more agreement with
Opus. Signed switches towards Opus count only the cases where
Qwen chose one word in each condition. Keep all other cases in
the coverage tables. A constant chain choice should reproduce
16/19 and zero excess over the margins.

```bash
D=advice/adviser/44-local-qwen
(cd "$D" && python -B -m unittest -q test_human_qwen test_h19_agreement test_outline_eval)
python -B "$D/human_qwen.py" --first "$SET_AC" --earlier "$OUT_AC" --second "$SET_B" --later "$OUT_B"
```

## For Alice on the 19 disputes, 26 December

**Qwen sided with Sol on eight items and Opus on one. It left ten
unresolved.** Both predictions failed. Qwen decided fewer than ten
and favoured Sol among its decisions. These are Qwen votes only.
No human answers entered this comparison. Keep these counts and
the judge identities away from any independent human reader.

[Full paired tables](human-qwen-counts.json) · [Replay fix](h19.md#reproducing-the-replay)

| Prior choices | n | Gallery alone | With target | Decided in both |
|---|---:|---:|---:|---:|
| Opus chain, Sol transcription | 16 | 3 / 9 / 4 | 1 / 6 / 9 | 6 |
| Opus transcription, Sol chain | 3 | 1 / 1 / 1 | 2 / 0 / 1 | 2 |
| Both chain, drawn | 10 | 2 / 3 / 5 | 7 / 2 / 1 | 5 |
| Both transcription, drawn | 10 | 1 / 3 / 6 | 2 / 4 / 4 | 4 |
| All drawn | 39 | 7 / 13 / 19 | 12 / 12 / 15 | 17 |
| Both chain, all | 63 | 22 / 15 / 26 | 44 / 5 / 14 | 30 |
| Both transcription, all | 18 | 3 / 4 / 11 | 5 / 6 / 7 | 7 |
| All common decisions | 100 | 29 / 29 / 42 | 52 / 17 / 31 | 45 |

Entries are chain / transcription / unresolved. No two-order
neither votes occurred. Even without the target Qwen already sided
with Sol ten times and Opus four times. Fixed margins predict
34.69% agreement with Opus on those 14 decisions and 40.74% on
the nine with the target. Observed shares were 28.57% and 11.11%.
The registered one-sided tails towards Opus were 85/91 and 1.

Only one of the eight common decisions on the disputes switched,
towards Sol. This misses the registered three net switches. The
forward-only comparison gave 6 / 13 for Opus / Sol without the
target, then 3 / 15 with one neither. Four moved towards Sol and
one towards Opus in that diagnostic. The vote depends on order.
It cannot settle which word a human will read.

The two offline scores and a replay at the published fix matched
byte for byte. There were no new inference calls for these counts.
