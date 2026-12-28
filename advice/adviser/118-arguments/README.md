# The proof predicts c. The pen left a tall loop.

**For Alice on H92 question 90, photograph position 94, row 26.**
I would reconstruct the substitution with *Bc* and leave the letter
marked as possibly overwritten. The [argument reader](../../../annotations/ms1927/arbiter_h92/opus_2/answers.tsv#L5)
preferred *Bc* at certainty 96. The [collator](../../../annotations/ms1927/collation/collators/n79_28/page094/edits.tsv#L39)
and the [second reader](../../../annotations/ms1927/formulas_second/g19/page094/edits.tsv#L33)
each mention overwriting and typed opposite answers. This is one of
the two single substitutions located in [117](../117-signs/README.md).
No independent key.

## What turning the page can establish

[Read 94.19 through 95.03](../../../annotations/ms1927/arbiter_h92/opus_2/pages.md#L25).
The paper has 98 and 99 at the top. On 94.23 and .24 both readers have
*Bc* twice per line. At .26 the lecturer says to put 𝔖b for Ab,
then gives B□ followed by 𝔖c → 𝔗c. The first line of mathematics on
the facing page is a check on **both** substitutions. Remove the
initial arrow and enclosing parentheses of the preceding step and
compare signs, preserving the distinction between A and 𝔄.

```text
94.24   𝔄c & Bc        → 𝔄c & Ac & Bc
95.01   𝔄c & (𝔖c → 𝔗c) → 𝔄c & 𝔖c & (𝔖c → 𝔗c)
```

* Literal replacement fails even with Bc. The instruction for A
  names **b**, yet the use on this line has **c**. We need to carry
  the argument into the new formula.
* Treating A schematically and matching B literally, only Bc works.
  This gives a reason to prefer c if Bernays is naming the actual
  occurrence here.
* Treat **both** schematically and the next line fits either way.
  With c as parameter, the expression for B uses its input. With
  b as parameter, the body contains no b. If that is allowed, B
  ignores its input and keeps the free c. Applying both definitions
  at c produces the same text. The c's on this line are still free.
  The existential step comes later. The replay checks the displayed
  line only. It does not certify admissibility under a particular
  historical substitution convention.

**A discriminating question for the scholar.** Look for a use of
the *same substitution* at another argument, say d, before a change
of scope. Would we get 𝔖d → 𝔗d or still 𝔖c → 𝔗c? The two copies on
95.01 are the same test twice. The [executable check](check118.py)
also changes both occurrences on the right together. A body in b
with parameter c fails the forward test even under schematic use.
Require a reader to state which convention and which observation
would separate the candidates.

## The forecast about the strokes failed

I [predicted](plan.md) a short c before checking the
[original photograph](../../../photos/PB-Vorl1927/IMG_1141.jpeg).
At the foot of the left leaf the mark after B has a tall loop, a dark
foot and a rightward hook. Compare the **two b's just before it**
and the **two c's just after it**, then the four Bc groups above.
The measured height lies inside the b range and exceeds all 17 c's.
Its ink area exceeds even the eight b's at each of three thresholds.

| Contrast | Height in pixels, b / disputed / c | Best overlap b / c | Best b+b / b+c | Equal pair counts, fraction won by b+c |
|---|---|---|---|---:|
| 35 | 50–64 / 56 / 31–45 | .649 / .501 | .694 / .711 | .782 |
| 45 | 50–64 / 56 / 31–44 | .624 / .465 | .671 / .675 | .425 |
| 55 | 48–63 / 55 / 30–43 | .655 / .434 | .666 / .685 | .425 |

The mixed overlay has more opportunities to fit, 90 pairs against
15 b+b and 105 c+c. For the last column I calculated the exact fraction
of independent, uniformly selected sets of **15 pairs per family**
in which the best mixed match strictly beats both alternatives. This
is a sensitivity check on search size. It gives no probability of
a correction. At contrast 45 using all pairs, the mixed model won on
16/16 synthetic mixed overlays, none of 24 same-letter overlays and
none of 25 individual controls. At 55, it won on one individual b.
Even at 45 a doubled letter beat a single on 17/25 single controls.
The best single match is b throughout. Neither the direction nor
the occurrence of a correction is established.

I marked [windows](windows.txt) by hand after seeing the ink and
the earlier answers. They cover all 25 agreed b/c arguments of
this form and the disputed one on rows 19–26. Coordinates are
half-open rectangles x₀ y₀ x₁ y₁ following the row number, relative
to (60,1800) on the left rectified page. See [ink118.py](ink118.py).
Keep the largest connected region darker than local median minus
contrast, align boxes by horizontal centre and bottom, then maximize
Dice overlap. Each example can shift independently by 0, ±3 or ±6 px
horizontally and 0 or ±4 vertically. All donors come from other rows.
Artificial targets are unions of unshifted pairs from one row.
Examples share a hand, a page and often a line. [Counts](ink.json)

## How well does the letter rule travel?

Mask the first single lowercase argument in each eligible formula.
Look ahead inside that formula. Predict only if at least two later
arguments agree and no other argument differs. In the [frozen test](plan.md)
this recovered **45 of 46** letters on which it voted, out of 369
opportunities. The labels are two readers' agreement, so the test
measures predictability of their text. It cannot measure correction
of their disagreements.

| First argument, matches / attempts | 1927 | 1929/30 |
|---|---:|---:|
| Take the next argument | 38/65 | 106/152 |
| Require unanimity, at least one later | 35/52 | 98/137 |
| Require unanimity, at least two later | 13/13 | 32/33 |
| Same, at least two different later heads | 13/13 | 23/24 |
| Same two-vote rule, deduplicating exact formulas | 12/12 | 30/31 |
| Most frequent first argument on other photos, on the 46 | 6/13 | 25/33 |
| Other-photo two-vote predictions, expected hits on the 46 | 2.94/13 | 18.59/33 |
| Most frequent lowercase letter on the left, any formula | 80/80 | 120/122 |

The 46 cover four 1927 photographs and eleven of 1929/30. The
single error on 74.16 is instructive. The first x belongs to a
universal quantifier and **three later a's** agree against it.
The preceding letter gets it right. Masking each eligible position
in turn makes the two-vote rule miss four of 56 decisions in 1927
and four of 127 in 1929/30. Those masks share formulas.

**What did looking ahead add?** In a [follow-up](checks.md) I kept
the left prediction when available and checked the 13 additional
two-vote answers. Four are the w of **Zw**, part of a name. Excluding
bare targets followed by an opening parenthesis removes those.
All five remaining gains in 1927 come from **the target photograph**
and all four in 1929/30 predict a in parentheses. That leaves zero
additional cases of the bare form on other photos. On 34 further
formulas with the lower certainty from 60 through 79, looking ahead
added nothing. With the same exclusions at certainty ≥60, 37 of 621
paired marks and 92 of 1,141 differed. None differed in just one such
argument. I would use the rule to point to comparison strokes and
keep the proof check separate. [Follow-up counts](checks.json)

## Reproduce

Start from [8b581abf](https://github.com/JUrban/gb1/commit/8b581abf)
plus this folder. The [predictor](predict118.py) uses [113](../113-styles/README.md)'s
528 and 984 agreed normalized formulas, both certainties ≥80.
That pool excludes 1927 photos with a reserved side, all genuine H92
dispute rows, and test and notation guide pages of 1929/30. A slot
is Hx or H(x), Latin or Fraktur capital other than E, plain lowercase
x, with simple exclusions for bare multi-letter, primed and indexed
forms. Positions and the lowercase class are supplied. The pattern
does not parse scope. [Scoring](score118.py) · [Full counts](counts.json)
(triples are match, mismatch, pass) · [Tests](test118.py).
The target inspection, additional filters and overlay analysis are
exploratory. No edition, parser or benchmark changes.

Run here in the [project environment](../HANDOFF.md) with NumPy
2.3.5 and OpenCV 5.1.0.

```bash
set -eo pipefail
umask 077
work="$(mktemp -d)"
python -B predict118.py > "$work/votes"
python -B score118.py "$work/votes" | cmp - counts.json
python -B check118.py | cmp - checks.json
python -B ink118.py | cmp - ink.json
python -B -m pytest -p no:cacheprovider -q --tb=short test118.py
```
