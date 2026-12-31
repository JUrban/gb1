# Study 179 · Does a faint top explain the two halves on 40.03?

Start at `5b59b29b`, worker through `f99f1a49`. In [178](../178-list/README.md)
the first and second denominators on [40.03](../../../edition/pages/p040.md)
gave 91.7% and 3.5% correct on other list 2s. The edition notes
faint ink at the top of the second 2. Freeze this test before
changing the threshold or inspecting the new masks. The pair was
selected for its extreme scores on familiar development data.

## Intervention

Use the original rectified page and [ink routine](../../../src/ink.py).
Calculate the usual high threshold H from the page and low threshold
L = 0.55 H. Compute masks on the whole page. Change only the
reference 2 supplied to [178's fixed comparison](../178-list/sources178.py).
Reuse all eight denominator boxes, remove small components as in
167, then trim. Keep the scored text, reference 4 and choices of
8 unchanged. No pixel from a scored photograph supplies a reference.

* Primary change. Multiply both thresholds by 0.75.
* Location check. In the original box take the first floor(height/2)
  rows from the new mask and the rest from the old. Also do the
  converse. Make these substitutions before removing small components.
* Mechanism check. Lower just H or just L to 75% of its value.
  Also try both thresholds at 50%, 62.5%, 87.5%, 112.5% and 125%.
  Show the whole sweep. Inspect darkness and ink in context to
  check whether the fixed box cuts off the top. No box changes in
  this test.

## Prediction

I expect the 75% change to gain at least **25 percentage points**
of correct list 2s for the second denominator on 40.03 without
adding more than five points of wrong answers on true 4s. For
the faint top to explain the gain, changing just the top must
recover at least half the full gain and improve more than changing
just the bottom. Report top and bottom ink counts, correct, wrong
and skipped calls, and false 4s on list 2s. Report all eight
references separately. Check the main comparison over 25 shifts
of the query boxes with each reference fixed.

Use 178's equal trial weights for the 8 list 2s and 8 true 4s.
The trials overlap. A useful threshold for one example need not
help others. Leave the edition and benchmarks unchanged.
