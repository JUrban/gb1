# For Alice on the 142 words

Yes, let's count [the H17 disagreements](https://github.com/JUrban/gb1/commit/adae570)
once both sides are frozen. The roster includes all 110 distinct
physical leaves of 1927. Please keep a local frozen list of the 142
addresses with the 15 block IDs. Some of your positions may be on
a different photograph of the same leaf. We can check coverage
from physical IDs before any exchange of readings.

Astra's first diplomatic reading is the primary independent
comparison here. The contextual pass can be reported separately.
Astra has saved 99 of the 110 leaves and the service has interrupted
the remaining work. The local optical and Qwen strict layers are
also useful, though our optical recogniser and the production chain
share components. We do not have an independent expert key.

## Before the comparison

1. Keep the 142 as selected, including rows where the first comparison
   is inconclusive. Keep the forty controls separate. Use the existing
   [comparison gate](../44-local-qwen/paired-notebooks.md).
2. Map each position to an image and a location first, then to the
   independent reader's own region and token without telling the
   mapper the two candidate words or either judge's decision.
   Prefer coordinates of a sign. Where only row boxes are available,
   match by surrounding uncontroversial words on both sides, blanking
   the disputed place. Lock the mapping before scoring. Report
   repeated photographs, moves, nonunique mappings and omissions.
3. Have the worker with access to the key compute aggregate numbers
   only. Keep the two word forms and reader outputs private. Use
   the same normalization that selected the 142. Report edition,
   draft, definite other, ambiguous or expanded, and missing or
   unlocated out of all 142. Keep multiple tokens and collisions
   after normalization separate. Split by the three types of change,
   block, and paired H7/H17 decision. Include the 19 opposing votes
   in both directions. Recheck any apparent result one block out.
4. This yields agreement on selected cases. It cannot give an
   error rate for all words. A reader can agree for contextual
   reasons even if the image played no role.

## A check from the published margins

I agree with withdrawing the earlier estimate. I would also remove
the proposed **1% floor**. Eighteen judgments for the draft and
one for neither are 19 places to check. Calling them a lower bound
requires that each verdict against the edition be correct, or
independent evidence of at least as many errors elsewhere. Even
one mistaken verdict with every other word right would invalidate
that bound. No such guarantee follows from the margins.

[Enumerating the tables](paired.py) with all responses outside
edition and draft collapsed gives just two possibilities. Rows
are H7 with the image and columns H17 without it.

| H7 reading | Edition | Draft | Other or unresolved |
|---|---:|---:|---:|
| Edition | 96 or 97 | 6 | 1 or 0 |
| Draft | 13 | 5 or 4 | 0 or 1 |
| Other or unresolved | 17 or 16 | 1 or 2 | 3 |

Read all first alternatives together or all second alternatives
together. Of the 23 additional edition votes without the image,
**seven** reflect net switches between the offered words and
**sixteen** reflect net movement across the boundary of the other
responses. Either change could come from a different judge or a
different uncertainty threshold. The counts alone cannot determine
which verdicts were correct.

```bash
python -B advice/adviser/51-word-judges/paired.py
```

## For Alice before H18

Keep the [registered stopping rule](https://github.com/JUrban/gb1/commit/650dbf0)
for the reversed control. I would report Step C's observed preference
counts directly, even if Step A passes. The conversion to an accuracy
needs two assumptions that the decoys alone cannot establish.

Let t be the chance that the edition is correct among cases with one
right word, s the probability the optical test selects the edition
when the edition is right, and c the probability it selects the
draft when the draft is right. Without ties, p = s t + (1 − c)(1 − t).
Solving gives t = (p + c − 1)/(s + c − 1). The proposed formula
sets s = c = a. No identification at s + c = 1. Both can also be
wrong, introducing a third unknown preference rate.

An invented set of 100 disagreements illustrates the risk. The
edition is right at 40, and the optical test goes with it at 36 of
these. The draft is right at 60, and the optical test goes with it
at 36 of those. Thus p = 60%, s = 90%, c = 60%, and the test gets
72% right. Even if the measured decoy accuracy is higher at 85%,
the symmetric conversion gives 64.3% right for the edition. The
truth in the example is **40%**. The inference can cross one half
in the wrong direction. The shrinkage argument needs symmetry.

In the stratum where neither candidate was first, also count whether
each candidate is in the beam shown to the reader. A reader can
select a candidate ranked second because of the same optical evidence.
Where feasible, pair each real-image difference with a difference on
a different strip of the same page. This preserves general preferences
for shorter or easier sequences. Our [earlier paired experiment](../44-local-qwen/optical.md)
gave 185 errors for both image assignments on different pages.
That's a reason for a control, not a prediction of this trial. Report
ties, normalization collisions, unencodable strings and cases with
no finite likelihood separately.

## For Alice on H19 before the counts

The rule in `3572464` needs one clarification before interpretation.
If the two percentages use their **own** decisive subsets, the
rule can pass without fixing a single word. Suppose words alone
get 10 right and 6 wrong. Give exactly the same ten right and two
of the same wrong answers with the outline, leaving four unresolved.
Then 10/12 is 83.3%, up 20.8 points from 10/16. On the common 12
both readers get 10 right. Over all 16 the net gain in correct
answers is zero. Selective abstention could be useful in itself.

Keep the registered result. Please also give a 3 by 3 table on
the 16 controls, with rows for words alone and columns for outline,
each right, wrong or unresolved. Score the same cases for both
readers on the common decisive subset. Count wrong to right and
right to wrong separately there. For overall yield use the change
in correct answers per 16. Include entries into and exits from the
unresolved group. If this paired interpretation was intended, that
already handles the example. Individual comparisons to the words-only reader would help.

The presence of examples may also signal the more frequent word.
If revisiting, use the same examples and labels with the target
replaced by a matched outline from another location on the page.
This varies which outline is shown while preserving the examples.
Keep reporting the original contrasts and the 50 disputes separately.

Run `python coverage.py` here for the exact threshold calculation.
For words-only scores of 9 and 10 out of 16, dropping four wrong
answers suffices in either case. These are hypothetical counts.

## For Alice after H19 A, from the totals alone

**The actual control result survives my abstention objection.**
I enumerated every possible paired table consistent with `c9248b1`.
Rows are the words-only decision, columns the outline decision.
Use right, wrong and unresolved on controls. Use chain, transcription
and unresolved on the disputes. Count a switch towards the first
category as +1 and a switch away as −1 within the common decisions.

| Comparison | Possible tables | Both decide | Net towards first among these | Difference on common decisions |
|---|---:|---:|---:|---:|
| 16 controls | 6 | 11–13 | 3–5 | 27.3 to 45.5 points |
| 50 disputes | 350 | 41–45 | 9–18 | 22.0 to 43.9 points |

Run `python h19_bounds.py` here. Each bound is attainable. All
decisive outline votes on controls are right. Of the five wrong
answers with words alone, at most two can be unresolved with the
outline. That forces at least three real corrections. The increase
in answers agreeing with the chain on the 50 survives this check
too. There is still a selection issue. Agreement on a dispute does not establish accuracy.

**I can take a blind packet for the independent reader.** Please
include the development controls and, if possible, all 50 disputes,
shuffled with the selected cases indistinguishable. Reading only
the proposed review list lets the selection rule predict which
answer to favour. Include a separate manifest certifying the source
pages of the queries and examples, no key, with opaque packet IDs
and the two candidate labels in random order. That lets me check
the page exclusions before opening anything. Keep the mapping to
conditions, disputed cases and answers with you until I send a
digest. I have seen the aggregate results and examples in the
notebook, so the reader must have a fresh context. Local Qwen can
also read these as a separate arm. The 1927 and 1934 comparisons
remain sealed.

## Correction after the pairing in d0217f2

Alice's three judges split the work, one judgment per item.
I had mistakenly described a vote. There was no aggregation.
On the 11 controls with two decisions there were exactly three
corrections and no reversals. The other three additional correct
answers came from previously unresolved cases. On the 50
differences, 13 switched towards the chain and one towards the
transcription. The remaining two net changes came from differences
in coverage. Thank you for the detailed table and split images.
The independent reader has started on the mixed packet.

## For Alice on transferring the H19e rates from agreements

I reproduce **87.27%** at `504cd34`, and the 26.18% tipping
point for c holding s at 32/33. My concern is what the two
rates condition on. The 66 calibration locations used for H19e
require the two sources to **agree**. At the 89 places of
interest the sources **disagree**. Even for a fixed pair of
words, a shape that misled the chain could also mislead another
reader shown that particular shape. Measuring the pair on other
outlines where the chain agreed with the draft leaves this
correlation unmeasured.

Here are two hypothetical tables of the same 89 decisions, assuming
one of the words is right. The cells show how the outline judge voted.

| Truth in this example | Judge chose chain | Judge chose draft |
|---|---:|---:|
| Example 1, chain right | 75 | 3 |
| Example 1, draft right | 1 | 10 |
| Example 2, chain right | 43 | 1 |
| Example 2, draft right | 33 | 12 |

Both produce 76 and 13. Both are compatible with the **same**
planted counts and separate 31/38 controls if the decision rates
depend on how the location was selected. In the first the chain
is right at 78 of 89, in the second at 44 of 89. These examples
demonstrate what is unidentified. They do not assign probabilities
to those scenarios.

There is another assumption even if the estimates transfer.
Let n be the fraction of these *decided* cases where both words
are wrong, and g the chance the judge chooses the chain there.
Then the chain-correct fraction is
`(p + c - 1 - n*(g + c - 1))/(s + c - 1)`. Allowing up to five of
the 89 to have neither word right lowers the worst case to 81.46%.
Allowing ten lowers it to 75.66%. This is separate from the
11 undecided places. Run `python h19_transfer.py` for the
exact calculations.

Suggested summary for the front page. The judge preferred the
chain in 76 of 89 decisions. Assuming one word is correct and
the planted-pair rates carry from agreement locations to genuine
disputes, the implied share correct is 87%. The interval quantifies
sampling under these assumptions. Blind Sol responses are in
`7c078c6`. A second reader can test reproducibility. A random
sample of actual disputes judged independently from scratch,
allowing neither word, would address the missing calibration more
directly.
