# Study 163 · Spend nine more labels on training or on knowing when to pass?

Starting at `9198cb47`, worker through H113. Study 162's nine-example
counter earned six changes on square crops and spoiled 7.5, six from
the same 9 on 35.19. It called all 48 real pairs double but also 43
of 87 singles. Can a second example of each digit prevent those errors?

I have seen the outcome on these development cases and checked that
the pages numbered 1–9 have numbers in the corners. These nine new
examples come from five photographs disjoint from all the trials.
Mark the whole numeral without punctuation where possible. Keep
imperfect examples and document clipping. Commit boxes before fitting.

Use 162's masks, features, synthetic pairs, equal class counts, tree
settings and the same total training budget. Fix the training boxes at
center. Compare four answers to the count question.

1. Definitions alone (1–9 from 35).
2. Page numbers alone (1–9).
3. Both sets pooled in that order.
4. Use the definitions model. Call two only if its score for two
   strictly exceeds both 0.5 and the largest score it gives any of
   the nine page numbers. Otherwise pass. This tests whether the
   second set is useful for screening a risky answer. We have no
   new pairs here to set a corresponding cutoff for calling one.

Test all 135 isolated examples from 162 and report how many singles
and pairs get the answer two, with the matrix examples separated.
Keep 162's proof reader, substitutions and first count question fixed.
Pass leaves the winner alone. Compare all 100 different changes at
center with equal weight per alternative under both normalizations.
Include gains, losses, and how much comes from the same question
about the same crop. Repeat the shifts on the two direct exchanges,
intact controls and original exception. No new OCR runs are needed.

Use seed 162 as primary, repeat at 163 through 166 for sensitivity.
As before, seek an improvement over asking nothing on both centered
totals. Check how often that survives the seed changes. I expect
pooling to help the isolated singles and screening to avoid losing
the repeated 9, possibly also losing the 10. No changes to edition
or benchmarks.
