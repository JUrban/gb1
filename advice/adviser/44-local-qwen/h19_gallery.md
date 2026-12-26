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
