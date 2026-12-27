# How far should the reader look for the ending?

**Finish reading the line first.** On 83 real Bernays words the extra
text on the same line corrected 22 choices and spoiled three. Looking
across the next two line breaks changed just one answer. That change
brought the German closer to what I expected, but further from the
transcription.

## A case where the noun helps

On [84.04](../../../edition/pages/p084.md), card 78, I saw *es ergibt
sich also jed…* and guessed *jedes*. The rest of the line supplied
*im Prädikatenkalkül ableitbare Formel*. I changed to *jede*, which
matches the hand index. The first noun after the gap would have been
the wrong one to rely on. The phrase *im Prädikatenkalkül* tells us
where the formula is derivable. It is *Formel* that governs the ending.

On [72.01](../../../edition/pages/p072.md) the immediate *Sachverhalt*
was enough to change *diese* to *dieser*. On
[17.19](../../../edition/pages/p017.md) the combination of *aus* on the
left and *Formel* on the right changed *diesen* to *dieser*.

## What happened on all 41 pages?

One reader, three successive views, same target every time. Each number
is a count of exact matches to the indexed word. The first column of
scores is a baseline that picks the most frequent ending for that stem
on the other pages of this panel.

| Family | Words | Other pages | Left context | Add rest of line | Also read ahead |
|---|---:|---:|---:|---:|---:|
| jed… | 23 | 12 | 11 | 17 | 16 |
| dies… | 37 | 14 | 18 | 29 | 29 |
| solch… | 15 | 11 | 13 | 14 | 14 |
| welch… | 8 | 3 | 7 | 8 | 8 |
| **All** | **83** | **40** | **49** | **68** | **67** |

* Same-line context raised exact matches from 59.0% to 81.9%. Of 22
  gains only five went to the most common form on the other pages.
  Three more changes traded one miss for another. Twenty pages gained
  matches, two lost matches and 19 had no net change.
* The longer view exposed at least one additional indexed token on 63
  cards, going from 48 to 47 matches there. Only four cards had no
  indexed slot to their right on the current line. Three of those
  four were already right and none changed. This is weak evidence
  about the cases where a noun genuinely falls beyond the break.
* Two checks added after scoring reduce the weight of repeated passages.
  Keeping only the first card in shuffle order on each page gives
  23 → 33 → 32 out of 41. On the 18 pages with a single card the
  counts are 7 → 14 → 14. They are subsets of the same experiment.

## The one change across a line break

At [112.12–13](../../../edition/pages/p112.md), card 56, my guesses
were *jedem*, *jede*, then *jeder*. Seeing *in jed… nicht leere Menge*
suggested *jede*. Seeing *gibt es ein Element* on the next line suggested
a location and hence dative *jeder*. Standard agreement would also
change *leere* to *leeren*. The diplomatic text and the hand index
both have *jede*. At 112.17–18 even *mit jede / Element* is recorded.
A reader supplying grammatical case can understand the argument and
still miss the reference spelling. Which endings are visible in the
shorthand remains an independent question.

**For the scholar loop** keep both the proposed grammatical expansion
and the sign reading. When they disagree, ask for a check of the actual
ending alongside the adjective. For the next test select cases where
the noun or finite verb is still missing at the end of the row. Withhold
all other cards from that passage, compare an adjacent row with an
unrelated one, and count damaged correct readings on real recognizer
output. The earlier [neighbor study](../70-context/README.md) found a
gain of just one answer in 38 forward cases.

## How to interpret this test

The [plan](plan.md) predates the cards. The source at
[d31bbbfa](https://github.com/JUrban/gb1/commit/d31bbbfa) supplied
5,277 hand-aligned positions after the initial exclusions. The four
families yielded 83 targets after dropping all five illustration pages,
including Hertz and page 100. All five endings were available every time.
No candidate order, address, length, handwriting or correct answer was
shown on the cards. Words were normalized, and all target endings were
masked throughout. Gaps can conceal words and formulas.

The left view includes up to one earlier line. The same-line view adds
up to ten slots to the right. The last view allows up to two following
lines, stopping after twelve right-side slots including row boundaries.
Each pass was fixed as a separate Git commit before the next view or
scoring. I saw my previous row guesses in the last pass. One reader
saw all cards in a fixed order and knew this manuscript from earlier
experiments. Other cards could give away the context. For example, the
noun for card 13 also occurs in the left view of card 52.

These are completions given the correct stem, a restricted set of endings
and unusually clean surrounding text. The test measures neither raw
handwriting recognition nor the effect of replacing an existing reading.
It does not establish that the exact noun caused every improvement or
that further lines are usually unhelpful.

## Reproduce

From this directory with Node.js 18 or later, the first three commands
print masked cards without opening the answer files. Use the same input
revision to reproduce the scores.

```sh
node run.mjs left
node run.mjs row
node run.mjs ahead
node run.mjs score | diff -u totals.json -
node run.mjs rows | diff -u results.tsv -
```

[Card generator](panel.mjs) · [Scoring](run.mjs) ·
[Left](left.txt) · [Same line](row.txt) · [Longer view](ahead.txt) ·
[Reasons recorded before scoring](reasons.md) ·
[All decisions](results.tsv) · [Paired counts](totals.json)

Card numbers start at one. Addresses use page, line and zero-based
word position in the hand index. The `more` flag records whether the
last pass showed any additional indexed token. The scoring target is
the normalized word in `transcription/occurrences.tsv`.
