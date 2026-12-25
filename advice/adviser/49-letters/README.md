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
