# Do short Qwen choices help assess the long reader's edits?

The [earlier audit](confidence-audit.md) found 13 correct changed
tokens among 18 with declared confidence on the pilot and 14 among
41 with the real next passage. The stated percentages and the
pipeline's historical confidence table did not transfer reliably.
We also have a [numbered choice](choice-plan.md) on the same inputs.
It has to select an entire displayed alternative. Does it independently
select a spelling that the longer reading introduced? Because both
passes use the same model, treat agreement as a feature to test.
Do not multiply their confidence scores.

## Plan before linking the earlier decisions or running the fold 1 GPU pass

Use exactly the 59 changed strict emissions with declared certainty and
scored references in those two panels, excluding the distant-passage
repeat. Keep the existing spacing convention, declaration assignment,
word alignment and correctness check. Use only forward choices, with
the registered fallback on a failed page. Do not select or exclude
rows using the outcome.

For an edited token at position j in strict, count support only when
**every** minimum word-edit alignment from strict to the short reading
pairs j with the same word position and that word is identical.
Competing positions, a possible gap, or a substitution give no support.
A short answer may support one edit even if the rest of the line
differs. This does not assign a physical location or prove the token
is visible. Report how often the short answer kept the whole first
reading on supported cases.

Fit two probabilities, supported and unsupported, from the pooled 59
cases using (correct+1)/(cases+2) in each group. Freeze counts and
use them unchanged for all predictions on [the 22 separate development
pages](selective1.md). Run the test even if support has the wrong sign
in the fit. Compare against three predictions on exactly the same new
tokens, the pooled constant 28/61, the raw stated certainty and the
existing strict calibration table. Report mean squared probability error
(Brier score), mean prediction, exact hits and total by group. Also report
the [earlier audit's anchored subset](confidence-audit.md) separately.
Use paired resampling of whole pages for the difference against the
constant, with 10,000 draws, seed 4441 and empty redraws counted. The
interval describes sensitivity to page mix.

I predict higher precision on supported edits. To warrant a second
test require at least 35 scored changes overall with at least 10
in each group, a supported hit rate higher by at least 15 percentage
points, mean predicted accuracy within ten points of observed overall,
and a Brier reduction of at least .010 versus **each** comparator.
Use exact ratios. Count fallback calls, changes lacking declarations
and unsupported changes on unscored rows too. Keep this assessment
separate from the existing group-routing test. It measures the
correctness of emitted edits and says nothing about deleted words
or omissions. No modification of a reading, displayed confidence
or notebook procedure.

## Fit on 20 pages

[Implementation](support.py) · [Frozen counts](support-fit.json) · [Checks](test_support.py)

| Panel | Supported hits | Unsupported hits | Difference in percentage points |
|---|---:|---:|---:|
| Four pilot pages | 10/11 | 3/7 | +48.1 |
| Sixteen fold 0 pages | 6/19 | 8/22 | −4.8 |
| Pooled training sample | 16/30 | 11/29 | +15.4 |

**The effect reversed on fold 0.** The pooling rule was fixed in
advance, so carry the two fractions **17/32** and **12/31** into the
next test. The pilot and fold 0 also differ in recogniser conditions
and whether a continuation is supplied. The pooled difference does
not show that the feature will transfer. In all 30 supported scored
cases the short reader changed the line. There were no forward
fallbacks. Two runs of the fit agreed and reproduced the original
token counts, raw and table scores, and the anchored subset before
joining support.

Use the original [pilot](README.md), [continuations](next-plan.md)
and [numbered choices](choice-plan.md). The second command reads
only the sealed [fold 1 experiment](selective1.md) and its score
file after completion. Its estimates come from the checked-in
counts. Both steps are offline.

```bash
D=advice/adviser/44-local-qwen
(cd "$D" && python -B -m unittest -q test_support test_confidence_audit test_shared_words test_selective1_eval)
python -B "$D/support.py" fit --data "$DATA" --pilot "$RUN" --later "$NEXT" \
    --packet "$EARLY" --choice "$CHOICE" > "$WORK/fit.json"
cmp "$D/support-fit.json" "$WORK/fit.json"
python -B "$D/support.py" test --data "$DATA" --packet "$FOLD1" --out "$SHORT" --gpu "$FULL"
```
