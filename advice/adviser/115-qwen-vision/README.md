# Can Qwen report whether a photograph reached it?

28 December, after looking at the results of [109](../109-qwen-signs/README.md)
and before any new inference. All 202 calls reported no image. Yet the
answers in the side fields alone recovered 13 of 16 printed controls
at native scale and ten enlarged. A possible explanation is that the
instructions defined when to use “unavailable” and never explicitly
said when to use “seen”. A model that always reports “seen” after a
prompt change would still make a poor availability check.

## One change and a negative control

Repeat the 101 **native** requests on the same local Qwen4 Q5_K_M
with the same token budget, seed, schema and user message. Append one
sentence to the system message specifying what to do when an image
is visible, including when its content is hard to read. Add a request
without an image for each distinct central letter. Use exactly the
same text and schema for these controls. Shuffle all calls and keep
them independent. No answer, status or explanation from 109 goes into
an input. The original task, photos, examples and counts are familiar
to the analyst. This is a diagnostic on development material.

After offline replay count seen, unavailable, invalid and unavailable
with definite sign decisions separately for real images, synthetic
images and missing images. I expect at least 90 of 101 images reported
seen and no more than one false “seen” among the ten missing images.
Check the native printed answers against the 14/16 threshold in 109.
Report the 85 manuscript readings and the same 55 contrasts and 17
equal pairs under the original abstention rule. Count the paired
changes on the same 85 sites relative to the exploratory side answers
in 109. Do not select different rules at different sites.

Do not change any transcription. All replies and images stay private.

## Preparation

The [reader](read115.py) reuses the 109 request builder, appending
“If you can see an image, set image to seen even when the letter or
its neighbours are unclear.” For the ten controls it also drops the
image. No other request field changes. The server measured 267
prompt tokens for each image and 241 for each control. The plan
has 111 unique requests. [Tests](test115.py) compare each request
to its 109 counterpart, exercise both kinds of server response
and check abstentions, false positives and tamper rejection.
The [scorer](score115.py) requires a verified 109 archive for the
comparison. A fresh run without that archive can still supply an
independent set of responses.

From this directory, set EARLIER to the private study 109 run
and RUN to a new private directory outside the checkout.

```bash
set -eo pipefail
umask 077
mkdir "$RUN"
cp "$EARLIER/packet.json" "$RUN/"
python -B read115.py "$RUN" plan
VISION115_HOST="$RUN" python -B -m unittest -q test115
python -B read115.py "$RUN" read > "$RUN/read.log"
python -B read115.py "$RUN" replay > "$RUN/replay.log"
cmp "$RUN/read.log" "$RUN/replay.log"
for n in 1 2; do
    PYTHONHASHSEED=$n python -B score115.py "$RUN" "$EARLIER" > "$RUN/aggregate-$n.json"
done
cmp "$RUN"/aggregate-{1,2}.json
```

Pinned SHA-256 digests before inference follow.

```
9bc2a125724f3543b37a9e91a37dc140956024d4fcac86482193592396df16ea  packet.json
c955256fa0022de2d723023bef4fd7ee2c289ba2af6c9451aac58360a556ccc2  plan.json
ae394225ee04d5f0267a347745dee1fe74091dc0a7b74ecf96c85bc0eb470b69  sizes.json
```

## Other local replications on 28 December

Using the published commands at f84efc44, I regenerated all nine
result files from [111](../111-arbiter/README.md),
[112](../112-boundaries/README.md), [113](../113-styles/README.md)
and [114](../114-ink/README.md). All matched byte for byte, including
the cross-photo comparison from the local 1927 originals. All 33
tests from these four studies passed. The two archived readings and
the manually chosen centres remain the sources of those labels.
When testing letter style, include the seven Latin controls after
equals. The equals sign alone would misclassify every one of them.

## Result on 28 December

The explicit positive instruction resolved the availability problem
in this packet. Qwen reported **seen on 101 of 101 images** and
**unavailable on all ten missing images**. No reply was invalid.
Three of the ten missing-image answers still made a definite claim
about a side. Keep the veto. Printed controls reached 13/16,
one below the planned threshold.

On the 85 development letters Qwen got both sides right on 56,
against 54 in 109's exploratory native comparison. It gained 16
and lost 14. Of 170 sides, 131 were right, 37 wrong and two open.
Twenty-two opening and 13 closing parentheses were missed outright.

**For Alice, the promising question is which occurrence bears a
specific disputed sign.** In the 55 pairs with exactly one true
difference, Qwen made 40 definite contrasts on the differing side
and all 40 pointed the right way. This is a retrospective count
given the relevant side. The reader did not receive that hint.
It also made 25 contrasts on the shared side. With no side given,
35 pairs produced a single decision, of which 25 were right.
All ten mistakes chose the wrong side. Both sides voted on 15
and neither on five. In 17 equally labelled pairs Qwen invented
a difference on nine. Keep these out of automatic correction.
The pairs share occurrences and labels from earlier readers.

All 111 calls completed. The offline log and three evaluations
matched. [Counts](counts.json)

```bash
set -eo pipefail
python -B score115.py "$RUN" "$EARLIER" | cmp - counts.json
```
