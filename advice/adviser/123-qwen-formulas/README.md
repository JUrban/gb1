# Give the argument reader one answer field

28 December, through d4a48501, before new inference. On the [earlier
task](../110-qwen-argument/README.md) no accepted answer restored a
formula. Yet the field reserved for an expression contained a formula
alongside a decision of “not determined” 25 times. I checked the
rejected expressions afterwards. Eight matched the reference on each
display. This motivates a prospective test. No earlier decision changes.

## Plan

Repeat the 64 original H91 questions and 64 revised study 101 questions
on local Qwen4 Q5_K_M. Keep the same supplied brief, page section,
target number, shuffle, separate calls, reasoning budget (2,048),
answer budget (640), seed and temperature. Change the output schema
and corresponding format instruction only. Keep the argument, rival
and certainty. Replace the two potentially contradictory fields with
one answer, as in the actual hand-in. It may contain one dollar-delimited
formula, “nothing” or “not determined”. No examples from the key.
Use the same strict format check and count invalid answers as abstentions.
No new model call for malformed or incomplete replies. Seal, replay
offline and score twice before reporting anything.

The displays and results are familiar to the analyst. No prior answers,
key, labels or comparisons go to the model. Primary endpoint is exact
formula restorations on the 28 revised controls. I expect at least
eight and more correct than wrong formulas there. Require no more
than one false empty call on those controls before further use.
Also report the eight empty controls, both correct on the eight revised
pairs, the original 28 controls, consistency on the 20 repeated requests,
and only answer types on unresolved places. Compare with the registered
110 results and label the discarded-expression comparison separately.
These are the same development examples. No edition changes.
