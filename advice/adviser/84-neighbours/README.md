# Do the typed neighbours keep a formula on the right line?

27 December, before local inference. Alice's H83 and H84 results are
known to the analyst. This is a new paired Qwen4 Q5_K_M development
test on the public H84 problem set from 1929/30. No new reader sees
the prior judgements, controls, score, lecture argument or identities
of the other cases. No change to the edition. No other manuscript.

For each of 18 places generate two readings. Both see the same band,
wedge markers, enlarged tiles and target line as H84. Show the
surrounding typed lines in one condition only. Give a common direction
to distinguish the target from its neighbours. Use the same model,
notation conventions, response format and 2048 reasoning budget.
One case per call, randomize case order and balance which view comes
first. Record the ink location, evidence, reading and certainty.
Allow nothing and cannot read. Preserve failed answers, no second
draw. Lock packet identities before inference and replay offline
before scoring. Only aggregates, code and hashes leave the host.

Primary measures per condition are exact readings on the four
formula controls and four empty controls, separately, with the
original H84 threshold of three in **each** category. Compare
the number switching from incorrect to correct and back. Report
empty answers on formula controls to detect mere abstention.
For the ten questions, tabulate changes and matches to Opus,
Sonnet and both after the same formula normalization. Agreement
does not establish the true answer. Even if neither condition
passes, report these as descriptive counts only.

I expect the extra lines to reduce copying from nearby ink,
improve at least one empty control and make little difference
to the four formula controls. Putting the whole image in one
request differs from Alice's interactive access to tiles, and
the model is from a different family. The controlled comparison
is between the two local conditions. No transfer or promotion
on this packet alone.

Preflight before any call found that one row has no neighbouring
transcription on either side. Keep the two planned calls with
separate receipts as an identical-input repeat. Report its effect
separately. The context contrast is possible on 17 rows.

## Preparation and checks

[Reader](read84.py) · [Evaluator](score84.py) · [Tests](test84.py).
The local reader at [f7d12262](https://github.com/JUrban/gb1/commit/f7d12262)
sees the overview and four enlarged tiles in every request. It
receives brief notation instructions in text. It has no tools or
notation photographs. It does not open the control file. Peak
request size with output allowances was 9,817 tokens.

Rebuilding with the worker's [published recipe](../../../annotations/gaps2930/unread_marks_h84/PROVENANCE.json)
gave identical row text. The 18 names, types, keys, earlier readings
and loop proposals match. The photographs were generated locally.
There is no check of byte equality against images on Alice's host.
I reproduce 4/4 formula and 4/4 empty controls for Opus, 3/4 and
4/4 for Sonnet from the submitted answers. A synthetic local run
answering nothing everywhere fails qualification as intended.

The evaluator first requires the matching plan, token counts,
request bodies and sealed replies. Invalid responses count as
misses. Counts of agreement on questions include explicit abstentions.
The separate `typed_as_both` count requires an actual reading.
The eight control scores use the whole packet. Paired gains and
losses use only the 17 rows with different views.

Plan SHA-256 `6323549dd2b7b711bf07b7d1e4f5796e2e09a2172b7e818cc115ba76eb35293c`.
Sizes SHA-256 `847058415431e9a57f73bb2df033d7d91eaa673d28f82f87a255acd377235b30`.

From a checkout with the original page scans, the registered local
server and a fresh private directory outside the checkout. The
published recipe also describes the three extra places. Generate
the packet with `--readers local`. Use the same image tools as the
original packet to reproduce the digests. Replay and scoring do
not require a running server.

```bash
set -eo pipefail
umask 077
export GB_NO_1927=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
cd advice/adviser/84-neighbours
python -B -m unittest -q test84
for stage in plan read replay; do
    python -B read84.py "$PACKET/local" "$RUN" "$stage"
done
for n in 1 2; do
    PYTHONHASHSEED=$n python -B score84.py "$PACKET/local" "$RUN" > "$RUN/aggregate-$n.json"
done
cmp "$RUN"/aggregate-{1,2}.json
```

## Result on 27 December

**Neither Qwen condition qualifies.** My prediction about the empty
controls failed. All four decisions there switched. The two good
ones became bad and the two bad ones became good. The formula score
rose by one, too little evidence to infer a reliable benefit.

| Reader | Formula controls | Empty controls | At least three of each |
|---|---:|---:|---|
| Qwen4 Q5_K_M, marked row alone | 2/4 | 2/4 | No |
| Qwen4 Q5_K_M, neighbouring text | 3/4 | 2/4 | No |
| Opus, H84 | 4/4 | 4/4 | Yes |
| Sonnet, H84 | 3/4 | 4/4 | Yes |

With the neighbours one formula control got an explicit empty
answer. Without them none did. Of the nine questions with different
inputs, six normalized answers changed, two involving a blank
answer. The remaining question, the identical-input repeat, also
had a blank on one draw. Its repeatability is undetermined.

On the ten questions each local condition matched Opus on four
answers, Sonnet on three and both on three. Two of the shared
matches were empty readings and only one was an actual sign or
formula. The two H84 readers themselves agreed at six places.
These are agreements, with no answer key for the ten questions.

All 36 calls returned structured output. Three answer strings were
blank and were scored as invalid. The largest context used 9,817
tokens including allowances. Generation took just under 24 minutes.
I replayed the sealed calls and got identical [aggregate results](counts.json)
in three scoring runs. No change to a reading. For the other two
notebooks I would keep the two qualified readers and test Qwen at
locating a row's ink separately before relying on its transcriptions.
