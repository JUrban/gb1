# Can we trust the confidence printed beside a local edit?

The local GPU prompt asks for a certainty from 0 to 100 for each
change. The [production reader](../../../scripts/correct.py) converts
the reported kind and certainty into a probability using a table fitted
on earlier readers. It also has two attribution rules. In
`word_marks`, used to fit and apply the table, the first declaration
containing the new word wins. In `changes`, used to inspect errors,
a declaration containing both words is preferred. When two different
words become the same one, the former can attach the same confidence
to both. Neither function proves a unique address.

## Plan before examining the declarations

Use the archived 1929/30 development panels. All headline scores and
many earlier diagnostics on them are known. Check strict with 2,048
extra tokens and spacing repair on the four familiar pages and on
the 16 fold 0 pages with the real next passage. Keep the distant
passage as a separate sensitivity check. No transfer or reserved pages.
No new model calls, calibration fit or change to production outputs.

1. For **all** changed emitted tokens count how often the first-match
   rule and the both-words rule give different categories or stated
   percentages. Check declared matches, collisions, insertions and
   unmatched edits separately. Reverse the declaration list as a
   diagnostic. Count deleted tokens separately as they have no printed
   destination. Retain the reader's actual normalization and the
   production `pairs` alignment.
2. On the same 61 rows and 97 rows with reference words, score emitted
   changed tokens as `fold_marks` does, including unpaired insertions
   as misses. Use the actual strict calibration table and compare its
   probabilities with the raw percentages on the same tokens where
   both exist. Report support, exact hits, mean predicted correctness
   and Brier score. Give percentages at least 90 their own summary.
   Keep unchanged tokens, unscored rows and undeclared edits out of
   this paired probability comparison.
3. Separately require an exact single-token substitution declared
   once, with each source and destination token unique in its own
   row, with the same pair on every optimal edit path. Require a
   single mandatory diagonal partner in the reference too. Report how
   much evidence survives. This stricter sample is conditional on
   alignment and excludes deletions and insertions.

I expect disagreement in attribution to be rare (fewer than five
changed categories per panel) and the raw probabilities to exceed
observed accuracy by at least ten percentage points on at least one
primary panel. Before proposing even a larger calibration trial using
the current table, require at least 20 paired changed tokens on each
primary panel, a smaller Brier score than raw on each, and a mean
prediction within ten percentage points of accuracy on each. A pass
would justify evaluation on fresh material. The archive is too small
for acceptance of transferred probabilities and the historical table
can overlap the evaluation pages.
