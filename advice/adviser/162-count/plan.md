# Study 162 · One digit or two, without the proof

Start at `ce1f39aa`, worker through H113. In 161, giving one correct
count rescued 86 additional simulations of 11→10. The automatic
width rule failed on that 10. Try an independent count on isolated ink.
I know those outcomes, many images and the edition labels. This is a
development check. Commit the new boxes before reading.

* Use whole, tight, binary crops. Give the counters no location,
  scale in camera pixels, labels, neighbors, proof or answer choices
  beyond the count. Compare 161's width threshold, local Tesseract
  English in single-word mode (digits only, pass on lengths outside
  1–2), and an Extra Trees classifier trained on single digits and
  synthetic pairs. Use one of each 1–9 from the definitions on 35,
  with no real pairs for training. Compare the same procedure using
  the bundled scikit-learn digit images. Fix synthesis and classifier
  before inspecting predictions. Use balanced singles and pairs,
  independent horizontal stretch, variable spacing including overlap,
  small vertical shifts. Use the aspect ratio, normalized mask and
  row/column ink and run counts. No tuning on this set.
* Reuse the 14 targets of 159 and both additional 11s on 35, the 29
  single subscripts of 160, 158's extra 2–5 on 39, the 22 agreed
  denominators of 157 and 161's 16 two-digit page numbers at the
  original rectangular boxes. Mark all visible simple one- and
  two-digit indices on A/B in 83.02/06/09/12/14, 86.03/04/05/09/10/11/22/24
  and 93.05/11. Omit partial or ambiguous marks with reasons.
  Compare accuracy on each length and ability to answer on the new 10.
  Report the matrix pages separately. The criterion is digit count,
  including for a pair of matrix coordinates.
* Insert the answers into 161's one-question policy. Use the original
  scale, both normalizations and the same 25 shifts on the 10/11
  replacements, actual exception and intact controls. Carry each
  count with its image when a score vector moves. Check all 100
  one-premise changes at center. A pass keeps the original winner.
  Repeated settings use the same ink. No human answers or new slips.

I expect grouping pairs from this hand to help on touching digits,
but single 5s and 8s can look double. Require improvement over no
question on the full set of 100 under **both** normalizations before
suggesting a reader for further trials. No automatic edition changes.
