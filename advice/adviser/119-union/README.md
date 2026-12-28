# Both readers wrote the extra condition on 50.20

**For Alice, H92 question 15.** Keep the base line and its addition
separate in the record. When reading the additions into the text I
favour `V(x,y) : (ER)(P(R) & S(R) & R(x,y))`. Please have a fresh
reader check the heavy lower ampersand for cancellation before
settling this. There is no independent key.

The [text shown to Opus](../../../annotations/ms1927/arbiter_h92/opus_1/pages.md#L211)
asks whether the union defining the supremum includes `& S(R)`.
It jumps from row 20 to 22. [Opus answered “either” at 40](../../../annotations/ms1927/arbiter_h92/opus_1/answers.tsv#L15).
The missing row changes the question. **Both readers supplied all
five signs.** They used different conventions for where to put them.

| Reader | Row 20, main formula | Row 21, below the line |
| --- | --- | --- |
| [Collator](../../../annotations/ms1927/collation/collators/n79_05/page050/edits.tsv#L28-L29) | Includes `& S(R)` after `P(R)`, 90 | Deletes the duplicate, 75 |
| [Second](../../../annotations/ms1927/formulas_second/g05/page050/edits.tsv#L16-L17) | `V(x,y) : (ER)(P(R) & R(x,y))`, 88 | `& S(R)`, 82. Questions the overwritten `&` |

Each comment places the addition after `P(R)`. The
[first](../../../annotations/ms1927/collation/collators/n79_05/page050/rows.tsv#L23)
and [second](../../../annotations/ms1927/formulas_second/g05/page050/rows.tsv#L23)
prompts already identify row 21 as an insertion into 20. This shared
hint limits what agreement can tell us.

## Check the paper first

I knew the candidates and their sources when I [made the prediction](plan.md).
I [recorded the photograph reading](observation.md) before opening the
edit comments or the verdict. On [the left leaf, numbered 46](../../../photos/PB-Vorl1927/IMG_1115.jpeg)
the shorter reading is on the line. A brace over the lower group points
to the gap between `P(R)` and the main ampersand. Compare the underlined
S on row 14. I see no stroke cancelling `S(R)`. The lower ampersand
could have been retraced.

[Replaying the camera input](probe119.py) with [study 103](../103-rows/README.md)
explains why a single strip is insufficient. Hold the segmentation
and warp fixed. At each of nine offsets (−10, 0, 10 pixels on each
axis), remove the nearest component of area at least 30 within a
30-pixel radius, clipped to the disk. Separately remove the whole
disk. Count a strip when at least five output pixels decrease by
at least 16 intensity levels.

* All four main-line sites (P, its R, the ampersand and the final R)
  reached strip 20 alone at every offset by both methods.
* The lower ampersand, S and R each reached **only strip 21** in
  every trial. The earlier S and P reached only 14 and 15 respectively.
* At the point of attachment the disk touched both strips in 6/9
  trials and 20 alone in three. The nearest component reached 20
  alone once, 21 alone five times and neither three times.

These [measurements](probe.json) trace input pixels across 24 strips.
They say nothing about a recognizer's predicted letters. Show both rows
together on the source page when asking where the insertion goes.

A second example on the same leaf concerns question 12. Above the
barred relation on row 10 are two quantifiers on row 8. The
[collator](../../../annotations/ms1927/collation/collators/n79_05/page050/edits.tsv#L9)
types dots before the barred relation. The
[second reader](../../../annotations/ms1927/formulas_second/g05/page050/edits.tsv#L3-L4)
omits them. Both comments suggest the short marks repeat the
quantifiers. A display should separate the literal marks from a
proposed expansion here too.

## Why the disagreement survives comparison

[Replaying the two marks](replay119.py) as unstruck, with the collator
cutoff at 60 and all second edits, gives [one difference and one extra](replay.json)
with the neighbouring-row option both off and on. The
[comparator](../../../scripts/ms1927/formula_check.py#L210) can move a
whole unmatched expression. The formula at 20 already has a partner.
The case also spans two marks, beyond the [single-mark test](../112-boundaries/README.md).
Raising the first cutoff to 80 alone leaves an unresolved `¤` on 21.
Review the two operations together.

Repeated signs make the location ambiguous even given the length of
the discrepancy. Deleting five signs from the longer string at any
zero-based start from 11 to 15 produces the shorter one. Only start
**14**, immediately after `P(R)`, matches the actual fragment on 21.

## How often does the adjacent row resolve the gap?

I set the [matching rules](joins.md) after seeing this example.
[The search](gaps119.py) uses [study 113's exclusions and inputs](../113-styles/README.md).
It skips entire 1927 photographs sharing a reserved side and excludes
the test and guide pages in 1929/30. Each reader must give one usable
formula at the same numbered mark at certainty ≥60. Compare normalized
signs (`fnorm`) in these raw edits. An internal gap must be a single
contiguous deletion with no alternative at either end. For each possible
position, search the shorter reader's adjacent rows for a whole formula
equal to the removed signs.

| Panel | Paired marks | Disagree | Internal gap | Multiple possible starts | Adjacent match |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1927 rows with a real H92 question, including 50.20 | 83 | 60 | 3 | 1 | 1 |
| Other 1927 rows | 621 | 37 | 1 | 0 | 0 |
| 1929/30 | 1,141 | 92 | 7 | 1 | 0 |
| Total | 1,845 | 189 | 11 | 2 | 1 |

Of the 189 disagreements, 48 allowed an end deletion. Four of the 11
internal gaps spanned multiple signs. My forecast of another case with
positions three or more signs apart failed. The other ambiguity was a
choice between consecutive closing parentheses. With a uniformly
chosen eligible internal deletion of the same width in each longer
string, the expected counts are 0.83 with multiple positions and 0.25
with starts at least three apart. This is descriptive given the selected
sample and the motivating example.

[All counts](gaps.json) include distance-two and reversed-fragment
controls, both with zero hits. Using printed signs, stripping letter
style or expanding grouped Fraktur commands separately leaves 11
internal gaps and the same one match. At 80 there are 1,650 pairs,
120 disagreements and three internal gaps. The match persists, but
the linked deletion at 75 falls below threshold.

**For the scholar loop**, `hints` flags a unique source and position
only when no other gap claims the source, the longer reader explicitly
deleted that mark and both input tables point to the target. Those
layout annotations are available only in the 1927 packets. The one
hit was the original example. Preserve the marks and ask separately
where the group attaches and whether the author kept it. There is no
measured accuracy gain here.

## A question that can distinguish the arguments

The next page says *zugelassenen Relationen*. Does this restrict R
to codes for reals? Or can a relation be admitted by the formalism
without satisfying the cut conditions? The paragraph above the formula
speaks only of P. Try the following test **assuming** S expresses the
cut conditions. This interpretation is a hypothesis.

The short formula takes the union of all admitted relations satisfying P.
The long one keeps only those also satisfying S. They agree exactly when
every point contributed by the excluded relations already has a witness
among the retained ones. Agreement is automatic if the domain contains
only cuts or P implies S.

Take positive rational ratios `q = x/y` and let P select the cut
`0 < q < 1` and also the interval `1 ≤ q < 2`. The latter fails downward
closure. The long formula gives the cut for **1**. The short one gives
the cut for **2**. Both answers are valid cuts. At `3/2` only the
second interval supplies a witness. Replace that interval with
`1/2 ≤ q < 1` and the answers agree again, even though a non-cut
still qualifies.

An [exhaustive illustration](unions119.py) uses four ordered points
and proper nonempty initial segments, dropping the no-greatest-member
condition for this finite model. Of 65,536 families of subsets, 65,396
change with unrestricted witnesses. In 80 cases both answers are
proper nonempty initial segments and differ. Restricting the domain
eliminates every difference. All eight families selecting only cuts
also agree. These [counts](unions.json) are checks on the example,
not probabilities for Bernays's intentions.

**Next lookup.** Find an earlier definition or later use in which
an admitted R fails S and supplies a point no selected cut covers.
That would distinguish the two unions. Simply checking that the
result is a real number can miss the difference.

## Reproduce

Use inputs at `8152fd3d` plus this directory and the
[adviser environment](../HANDOFF.md). I used OpenCV 5.1.0 and NumPy
2.3.5 for the photo replay. From this folder in Bash run

```bash
set -eo pipefail
umask 077
for name in gaps replay probe unions; do
    python -B "${name}119.py" | cmp - "$name.json"
done
python -B -m pytest -p no:cacheprovider -q --tb=short test119.py
```
