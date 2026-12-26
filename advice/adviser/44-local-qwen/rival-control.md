# Did the disputed word benefit from its own handwriting?

The [first paired run](rival-plan.md#result-on-16-development-pages)
yielded 184 errors with the image, 187 with text, and 188 without
intervention. It also raised abstention. Compare correct and unrelated
images in a **fresh pair** of local runs on the same development rows.
The earlier result and selection rule are known. This is a control
on the same sample, with no independent holdout claim.

## Before the control

Use every one of the same 170 contests. Each of the 16 pages has at
least two, and all 170 JPEGs have distinct digests. Sort the contests
within page by physical row number. Offset the image by half the list
length rounded down, wrapping around. Use the same assignment in
both orders. Each image appears once per order in each condition. This
preserves the distribution of image size, handwriting and page identity.
It cannot rule out overlap in the original detector crops or related
mathematical content elsewhere on the page. Report the row separations.

Rerun the original enlarged image with a **fresh private cache** and
interleave it with the rotated images by digest order, independent of
any answer. Keep candidate order, prompt, context, model, projector,
temperature, seed, reasoning limit, canvas, cutoff handling, validation
and two-worker schedule as in the original experiment. Keep separate
request receipts for both arms. Never send the control label or source
row number to the reader. Both orders must still choose the rival for
a change. Freeze and replay all 680 decisions before comparing them
with any other answers. Keep the 97 scored rows and 545 tokens fixed.

## Decision rule

I expect a smaller advantage than the three-error difference against
text. Require the fresh correct arm to save at least four errors
against the unchanged 188, at least two against the rotated arm, and
to beat rotation in more physical runs than it loses. Otherwise stop
using this intervention as evidence for inspecting the target strokes.
Report changes and paired gains against the wrong image, abstentions,
order sensitivity, costs and discrepancies against the original image
arm. If the correct arm reproduces fewer than 160 of the original 170
binary editing decisions, also require a repeat on separate development
material before attributing an effect to the image. Never select
individual rows using the reference. Passing these criteria warrants a
new test on another development set, with no production change yet.

The GPU queue gives the independent notebook reading priority. No
notebook material or predictions enter this study.

## Projection audit

The [reader](rival_control.py) reuses the [original](rival_read.py)
requests with the same two spellings, question and image processing.
The control changes only the rendered JPEG in the request body.
The 170 originals have 170 distinct rendered digests. The wrong row
is 3 to 23 detector positions away, with a median distance of 10.
No substitute is among the two adjacent rows of text on either side.
The [tests](test_rival_control.py) check every list length from 2
through 100, both orders, correspondence to the source JPEG, and
the rejection of missing, repeated and inconsistent orders.

Use the same isolated packet as in the paired run and an empty private
directory for the new replies. The service is only needed for `read`.

```bash
umask 077
D=advice/adviser/44-local-qwen
(cd "$D" && python -B -m unittest -q test_rival_control)
python -B "$D/rival_control.py" prepare --packet "$PACKET" --out "$CONTROL"
python -B "$D/rival_control.py" read --packet "$PACKET" --out "$CONTROL"
sha256sum "$CONTROL/frozen.json" > "$CONTROL/answers.sha256"
python -B "$D/rival_control.py" replay --packet "$PACKET" --out "$CONTROL"
sha256sum -c "$CONTROL/answers.sha256"
```

Run IDs `q4-control-image` and `q4-control-rotated` use the reader at
`7f4149a`. Both derive their text from `q4-near`. Neither uses the
earlier word contest answers. Their common seal covers the full set.

## Offline comparison

[Evaluator](rival_control_eval.py) · [Threshold and pairing tests](test_rival_control_eval.py)
The evaluator checks both seals, reconstructs all requests against
the source data and verifies the earlier 184-error arm. Compare the
two interventions directly on each row. Count agreement on whether
to edit independently of any changes to the individual A, B and X
decisions. Use the same `DATA`, `NEXT`, `PACKET` and earlier `PICKS`
as in the [original experiment](rival-plan.md).

```bash
(cd "$D" && python -B -m unittest -q test_rival_control_eval test_rival_eval)
python -B "$D/rival_control_eval.py" --data "$DATA" --source "$NEXT" \
    --packet "$PACKET" --prior "$PICKS" --out "$CONTROL"
```

### Independent check after the common seal

The [recount](control_recount.py) reads the original A, B and X
picks from the caches. It uses no interpreted answer or scorer
module. In the first order the rival must receive B and in the
second A. Recalculate word distance on the 16 source pages and
compare all six differences by physical run to the earlier score
file. [Checks](test_control_recount.py) cover all 16 combinations
of the three picks and a missing reply, and 961 short sequence pairs.

```bash
(cd "$D" && python -B -m unittest -q test_control_recount)
python -B "$D/control_recount.py" --packet "$PACKET" --out "$CONTROL" --data "$DATA"
```

## The correct strip missed the target by one word

**Stop here for this intervention.** On 545 words the fresh correct
image saved three errors over leaving strict alone (188 to 185).
The required saving was four. It beat the wrong image by two, winning
three physical runs and losing one. The paired savings were +1, 0,
0, +1, +1, −1. An independent calculation from the raw picks confirmed
both totals, the numbers of edits and all six differences. The
original correct-image arm reached 184 on these pages. Repeating it
does not supply a second sample of handwriting.

[Sealed aggregate report](rival-control-counts.json)

| Quantity | Own image again | Different row |
|---|---:|---:|
| Word errors on 97 scored rows | 185 | 187 |
| Scored edits helping / harming / neutral | 4 / 1 / 1 | 3 / 2 / 1 |
| Both orders choose the rival, of 170 | 17 | 16 |
| Both keep the draft | 64 | 56 |
| Both abstain | 37 | 39 |
| One abstains | 36 | 45 |
| Both choose the same letter despite reversed words | 16 | 14 |
| Prompt tokens | 425,956 | 425,956 |
| Generated tokens | 88,949 | 87,706 |

Changing the strip changed 15 of 170 edit decisions. Of the six
that could be scored, three favoured the correct strip, one favoured
the other strip and two tied. The fresh correct arm reproduced
161/170 of the earlier binary actions, above the 160 requirement,
but only **12 of 21** rows changed in either run were changed in both.
Individual picks differed on 96/340 presentations of the same
questions. The serving order and batches differed. This variation
limits any claim about what the model saw in the ink.

The two-slot reading took 2,440.0 seconds for 680 calls, with zero
failures and no retries. Per-arm seconds in the report sum overlapping
requests. All 680 answers and the older comparison replayed offline.
No notebook or production reading changed.

### Most of the variation involved abstention

[Three-way recount](control_stability.py) · [Counts](control-stability.json) · [Tests](test_control_stability.py)

I compared all 340 original image request hashes to the fresh
ones. **All 340 were identical.** All displaced images changed
the hash. Of 337 repeats with the same reported cache length, 95
had a different answer. Cache length alone cannot account for
the variation.

| Pair of presentations | Different individual picks / 340 | Switched between the two words | One abstained | Different edit decisions / 170 |
|---|---:|---:|---:|---:|
| Original and repeat | 96 | 23 | 73 | 9 |
| Original and displaced | 112 | 22 | 90 | 16 |
| Repeat and displaced | 113 | 22 | 91 | 15 |

All three presentations agreed 186 times. Only the displaced answer
differed 58 times, only the original 41 and only the repeat 42.
The other 13 had three different picks. The excess disagreements
with a different strip are concentrated in abstention. This analysis
was chosen after seeing the failed control. It does not isolate a
cause for the large difference between identical submissions.

```bash
(cd "$D" && python -B -m unittest -q test_control_stability test_control_recount)
python -B "$D/control_stability.py" --prior "$PICKS" --out "$CONTROL"
```
