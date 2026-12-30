# Study 148 · What if the same letter can occur twice?

[147](../147-contradictions/README.md) found a useful question by
looking for two copies of a name. In the proofs the two names always
differed. Can the handwriting itself tell the reader when to doubt
a repetition elsewhere? Does finding such a mistake teach the reader
more than asking for the least familiar writing?

## Before scoring

Use the [143](../143-recurring/README.md) development sample. In the
supplied skeleton, form every unordered pair of located Latin letters
in the same row and same dollar-delimited math span. Inventory check
before scoring gives 521 pairs on 16 photos, 246 positions. Several
pairs can use the same position. Report actual repetition prevalence.
Report separately what happens when photo 51 contributes neither a new
question nor a scored letter, given its overlap with the previous study.
Keep all 16 initial examples for comparability.

Start with one recurring example per photo as in 143. Also replay
2,048 galleries drawn uniformly one site per photo in 143 manuscript
order using Python random.Random(143). Reuse each gallery for all
comparisons. These draws measure sensitivity to the starting answers.
All answers are simulated with case-sensitive archive letters at the
supplied locations. Repeat with 143's alternative H77 and H78 readings.

Read each site by nearest example using the two widths together and
five horizontal positions as in [146](../146-stability/README.md).
Ties go to the earlier request. In each photo in turn, allow **one**
question about two as yet unasked positions. Start over for the next
photo. Compare these choices.

* Least familiar pair by sum of two best gallery similarities.
* First predicted repetition in page, row and blank order.
* Least familiar predicted repetition.
* Predicted repetition with **least similar shapes** by direct
  unshifted two-width matching between the two sites. Reverse that
  ranking as a control.

Use the least familiar pair if there is no repetition. Where no
pair is eligible do nothing. Separate out the cases with a choice
of repetitions. Also check a stricter version requiring both predicted
names to survive every placement of the examples within two half-scale
pixels in each width separately, including the nominal prediction.

Measure how often the two requested names really differ, how often
both were already correct and how often a new name enters the gallery.
For teaching value measure fixes, harms and **net correct letters**
on all other photos, excluding whole rows containing any starting
example. Count exact sets of two or more located letters within a
span as a second outcome. No credit for the two answers or anything
else on their photo. Report fixed and random results separately.
A useful error detector may be a poor teacher.
