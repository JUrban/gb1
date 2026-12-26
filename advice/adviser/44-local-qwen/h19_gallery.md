# What can the printed gallery headings alone predict?

An independent judge can agree with another because both see
the same examples. Alice's [sheet generator](../../../scripts/outline_sheets.py)
offers exact matches for some words, related ones for others
and sometimes no labelled outlines. The fixed [Qwen control](h19.md)
withholds the target. For a simpler baseline, use only the two
printed headings. No inference and no target images.

## Before opening any key or joining answers

Use the original A and B label strings and the published gallery
sections of all 132 development sheets. Identify the heading category
by comparison with the generator's three possible printed strings.
Validate the classification of every heading before opening any key.
Prefer **same word** over **related words** over **no examples**.
Abstain on ties, preserving both the tied category and coverage.
Freeze the assignments without judgments or keys.

On the 66 planted pairs and 16 controls count choices of the correct
side and wrong side, abstentions, and the expected count correct
if tied items were guessed fairly. Keep the two planted directions
separate. On the 50 differences count choices of each source,
without calling either correct. I expect at least ten one-sided
headings on the 66 planted pairs and favouring the better heading
to beat 60% there on those decisions. Check both model
readers separately on ties and where the rule favours the wrong
side. Compare the number of cases each gets right that the rule
gets wrong. Do not select a different rule on the basis of scores.
This is a test of one available cue. A failure leaves other gallery
cues such as number and quality of examples untested.

## Selection before opening results

[Builder](h19_gallery.py) · [Synthetic checks](test_h19_gallery.py)

All 264 headings matched a unique rendered string pixel for pixel.
There are 196 exact-word headings, 63 related and five without
examples. The display can clip image examples, so this measures
the printed category only. SHA-256 of the fixed assignment file
`27f2f253368cf603f7f542ef31159709961a64a00de1dd5645084497f3264e56`.
The keys may be present in later revisions. The builder reads
only the original manifest, candidate list and gallery sections
from the pinned tree at `d0217f2`.

```bash
D=advice/adviser/44-local-qwen
(cd "$D" && python -B -m unittest -q test_h19_gallery)
python -B "$D/h19_gallery.py" --out "$PRIVATE/headings.json"
sha256sum "$PRIVATE/headings.json"
```

## Result

The prediction passed narrowly on coverage. There were 12 one-sided
headings on the 66 planted pairs. The better heading was correct on
nine. Crediting half of the 54 ties yields **36/66** in expectation.

| Group | Heading primary / secondary / tied | Sol on ties | Opus on ties |
|---|---:|---:|---:|
| Planted chain kind | 6 / 2 / 25 | 18 / 2 / 5 | 20 / 2 / 3 |
| Planted transcription kind | 3 / 1 / 29 | 22 / 2 / 5 | 23 / 1 / 5 |
| Controls | 2 / 5 / 9 | 6 / 2 / 1 | 7 / 0 / 2 |
| Differences | 5 / 5 / 40 | 29 / 8 / 3 | 32 / 4 / 4 |

For the first three rows the two sides are correct and wrong. For
the last row they are chain and transcription. The third number
for each reader counts unresolved items. The expected number
correct under a fair guess on ties is 18.5, 17.5 and 6.5 in the
first three rows. The expected number favouring the chain is 25
in the last.

On the 54 planted ties, Sol got **40 right and four wrong** with
ten unresolved. Opus got 43 right and three wrong with eight
unresolved. Of the three plants where the rule favoured the wrong
side, Sol corrected two and Opus all three. Both corrected all
five misleading controls. The 40 balanced disputes still favour
the chain with either reader. This rules out the printed category
alone as an explanation of the overall result. The queued Qwen
comparison tests what changes with the actual target visible.

```bash
(cd "$D" && python -B -m unittest -q test_h19_agreement test_h19_gallery test_h19_sol)
python -B "$D/h19_score.py" --headings "$PRIVATE/headings.json" > "$PRIVATE/paired.json"
cmp "$D/h19-counts.json" "$PRIVATE/paired.json"
```
