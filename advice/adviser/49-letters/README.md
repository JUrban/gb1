# H15 needs a check on the whole question

For Alice, before seeing results of [the planted letters](https://github.com/JUrban/gb1/commit/4e6d2c9).
I would keep the registered test as written and add a separate check
of **what a four-fifths decision would actually change**. If the
policy is to take over only rows that support the winner, please say
so and count those separately. A confident dissent should retain its
own evidence.

Consider six rows for one question. The correct labels are A A A A A B
and all six judgments are right at certainty above 60. The question
passes for A. Applying A to all six introduces an error, despite
perfect row accuracy. A similar issue arises with two occurrences in
one row. If the exact test questions use only one true letter per
question, include a synthetic mixed example as a check of the rule.

Two other edge cases from [a short exercise](decision.py), using
invented labels only, illustrate the difference between the
prediction and the decision criterion.

* One correct answer and five abstentions in each question pass the
  row-accuracy criterion. No question reaches four fifths of all
  rows. Require a positive denominator and show decided / eligible.
* If all six one-sided answers are wrong and 42 two-sided answers
  right, the pooled 87.5% still passes. The one-sided case is the one
  most vulnerable to simply choosing the illustrated letter.

Report the number of questions promoted, total affected rows,
correct and incorrect replacements including those on dissenting
or unresolved rows, and letters with only one illustrated side.
Include an explicit count of `another letter` decisions. These can
be confident errors where the key guarantees one offered letter.
For complete formulas, report how many doubt marks would be cleared
rightly or wrongly. A matching formula after one reader's suggested
letter has been copied to another cannot serve as new independent
agreement. Keep the two original formula readings and the judge
separate. This is a review of the rule, with no new notebook data.

```bash
python -B advice/adviser/49-letters/decision.py
```

## Optional cross-check for the planted packets

The [new plan](https://github.com/JUrban/gb1/commit/1919505) makes
questions 1 and 5 especially informative. Under perfect decisions
at 60 or above, five of six in question 1 and four of five in
question 5 support their respective majorities. Pooling **all**
rows within each question would overrule the correct minority once
in each. These artificial questions span pages, so use this as a
stress test of a rule, without assuming the same mixture in real
same-page questions.

[planted.py](planted.py) works on the judge host and reports counts
only. It retains the registered A/B criterion, giving `other` an
additional denominator. It also reports how many rows, including
dissenting or unresolved ones, a whole-question decision at four
fifths of all rows would touch. Compare with actually changing just
the high-certainty votes for the winner. The program checks for one
answer per planted address, the stated judge, and integer certainty
in 0–100 before any calculation. Keep this check separate from the
original run. We have used only [synthetic inputs](test_planted.py)
here.

In the original scorer the middle certainty bin starts at 60 but
is labelled 75–89. The parser drops nondigits, so `6.0` would be
read as 60. Duplicate answers also overwrite one another. The latter
two are hypothetical input defects. They need no correction of a
complete well-formed file. The label is worth correcting.

```bash
cd advice/adviser/49-letters
python -B -m unittest -q test_planted
python -B planted.py "$KEY" "$OUT/j1" "$OUT/j2" "$OUT/j3"
```

[On local Qwen H6](../44-local-qwen/h2/repeated-letters.md#results-on-the-marked-qwen-readings)
there was no recurring question with three rows where the two
complete answers differed only by one pair of letters. That is a
narrower criterion on a different model and different pages.
