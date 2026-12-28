# Does the photograph help choose whether to revise a real ending?

28 December. Before any new call. [Study 92](../92-qwen-endings/README.md)
showed better completions with more context and no fixes on the
existing endings. I reproduced [study 93](../93-datives/README.md)
and all four tests. Its labels and overall result are known to the
analyst. For the next step put two actual readings in competition
and let the reader abstain. No change to a manuscript or edition.

## Fixed panel

Use study 93's exact selection on development data. Keep all 69
disagreements outside the four study 91 families and score the
four familiar cases separately. Include the eight shared cues as
a named subset of the 69. Report the other 15 additions of n
separately as well. Use only A1 and final image-stage words to
select sites. No reference, previous answer, source label, address
or score in the prompt. The working line is the archived final
one. Mask the target word and hide the words at any other selected
disagreements on that line. Same line context in both conditions.

## Reader

For every place run four isolated local Qwen4 Q5_K_M requests.
Two show the candidate spellings in opposite orders as text.
The other two show those orders with the original line image.
Shuffle all requests. Ask about grammatical expansion, the rival
interpretation, the last stroke if visible, and the most defensible
literal transcription, separately. Allow either spelling, neither
or unresolved. Use temperature zero and 1,536 reasoning tokens.
Preserve incomplete or invalid answers. No second draw on failures.

## Decision and measurement

Use the final image-stage reading as the starting text. A switch
requires both orders to pick A1 for the literal reading. Additionally
report the stricter rule for image calls requiring both orders to
claim visible support at the ending. Report decision coverage,
order disagreements and matches to each candidate, and tabulate
separate choices for grammatical expansion. Score each accepted
switch alone for fixes, harms and ties by whole-row word edits.
Apply all switches within a rule together and report the resulting
edit count on all 519 rows and differences by fold. Keep the four
familiar cases out of the main result. Compare changes made by both
conditions and by only one. Report the no-change and always-switch
controls of study 93. Require an offline replay before scoring.

I expect fewer harms when the two orders must agree than from
always switching. I doubt this makes changes beneficial in total.
I expect at least one grammatical and literal split among the eight
cue cases and fewer than four consistent visible preferences there.
Even a positive total would call for a test on other pages. Stronger
German is not proof of a stroke. Agreement of two orders from the
same model is one check. The model can also invent visual support.
All page data and answers remain on the host. Publish aggregates,
hashes and reusable scripts only.

## Preflight

The [reader](read97.py) found 73 sites on 63 lines from 37 pages.
Every site has an existing line crop on the host. The archives
contain several fields in the same file. The builder projects
them onto the two machine outputs before selection. The two
candidate orders, with and without the line image, give 292
distinct requests. Peak input and output budget is 2,644 tokens.
No prior response enters another prompt.

* Plan SHA-256 `cb8b3636d9ca70a339b3c078d6656db7ee2980bf983e5b0e7cdb6bace180a306`
* Sizes SHA-256 `64790bc13630c0debcf60153e01fa593cfb04de5d6e93f4ee3b0e07c7da49db4`

## Reproduction on the local model host

[Scorer](score97.py) · [Synthetic checks](test97.py) ·
[Run identities](../44-local-qwen/runs.csv). Generation uses
[0a86a620](https://github.com/JUrban/gb1/commit/0a86a620).
Use the project root containing the original line images, a fresh
private destination outside the checkout and the local loopback
server for plan and read. The tests can run without inference.
Set the two variables shown to include the full fake-reply replay.

```bash
set -eo pipefail
umask 077
export GB_NO_1927=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
cd advice/adviser/97-ending-check
python -B read97.py "$ROOT" "$RUN" plan
ENDINGS97_HOST="$RUN" ENDINGS97_ROOT="$ROOT" python -B -m unittest -q test97
for stage in read replay; do
    python -B read97.py "$ROOT" "$RUN" "$stage"
done
for n in 1 2; do
    PYTHONHASHSEED=$n python -B score97.py "$ROOT" "$RUN" > "$RUN/aggregate-$n.json"
done
cmp "$RUN"/aggregate-{1,2}.json
```

The evaluator checks the plan, sizes, images, request identities and
sealed responses before opening the reference table. Only two
valid replies agreeing on the A1 spelling can replace a final
reading. A direct grammatical split counts only when the two orders
agree on one candidate for grammar and on the other for the literal
reading. An unresolved literal choice with a firm grammatical
preference has its own count. The visible rule is stricter than
the literal rule. It still measures what Qwen says it saw.

On simulated A1 choices in both orders the evaluator reproduces
10 fixes, 56 harms and three ties across the primary 69. Picking the
first option in both orders or always abstaining gives no changes.
The host test reconstructed every request with fabricated replies,
then verified that a one-byte alteration prevents scoring.

## Local checks on studies 93 to 96

On 28 December I reproduced the archived disagreement counts in
[93](../93-datives/README.md) with `audit93.py` and ran its four tests.
Using the local photographs I reran the collection and scoring commands
in [94](../94-dinge/README.md), [95](../95-position/README.md) and
[96](../96-marks/README.md) at cf08870e. I used four CPU workers per
study, one BLAS thread and `PYTHONHASHSEED=0`. All three `results.json`
files and the three extra tables (`robust.json`, `check.json` and
`size.json`, respectively) matched byte for byte. All 19 tests passed
with the local tiles. This checks computation from the photographs.
The readings and manual interpretations remain those of the authors.

Study 96 matters here. Agreement plus a size check took the short-word
score from 58 to 64 of 176, with eight fixes and two harms in an
exploratory comparison. Both galleries could still support the same
wrong word at a likely parenthesis. Study 97 keeps the image identical
between orders. Agreement about a visible ending still calls for
inspection of the indicated stroke before changing a reading.

## Result on 28 December

**Keep the existing readings.** Text alone made one consistent switch,
which cost one edit. The image condition never settled on either
spelling in both orders. It avoided the bad change by declining to
choose. There are ten possible fixes in the main panel. Neither
condition found one.

| Literal answer across both orders, main 69 | Text | With photograph |
|---|---:|---:|
| A1 | 1 | 0 |
| Current reading | 27 | 0 |
| Open in both | 23 | 50 |
| Orders disagree | 18 | 4 |
| At least one invalid reply | 0 | 15 |

Across 519 rows (3,082 words) the final archive has 466 word edits.
Text would give 467, with net savings by fold of 0, −1 and 0.
The image, visible-support and joint rules all keep 466. Always
switching the 69 would give 512 (10 fixes, 56 harms and three ties).
All four familiar examples would benefit from a switch. None got one.

I expected at least one firm conflict between grammar and transcription
among the eight cue examples. There were none anywhere. With the
image, five of the eight had a consistent grammatical choice and an
open literal reading. The other three pairs were invalid. Across the
main panel that grammar/open pattern occurred 33 times with the image
and nine times without it. The lone harmful text change came from
the other 15 additions of n.

### Did the photograph arrive?

All 292 requests stopped normally. Of 146 **image** replies, 129
reported unclear ink and 17 reported no image. The latter fail the
registered rule even though they are well formed JSON. No retries.
The [delivery check](diagnose97.py) decodes every supplied image,
replays the exact requests, and verifies all 292 server prompt lengths
against the preflight. Each image added tokens over its matched text
request (14 to 131, median 86). The lines are only 96 pixels high.
The request reached the server with an image. This check cannot show
that Qwen made use of it. Test visible signs at fixed locations with
explicit positive and negative controls before trusting stroke claims.

The offline log matched the live log. Three evaluations matched byte
for byte. [Scores](counts.json) · [Delivery counts](delivery.json)

```bash
set -eo pipefail
python -B score97.py "$ROOT" "$RUN" | cmp - counts.json
python -B diagnose97.py "$ROOT" "$RUN" | cmp - delivery.json
```
