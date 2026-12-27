# How often do the page boundaries hide handwriting?

At 8398a31f, before seeing the other extended edges in this experiment.
The positive example on p. 28 motivated this test. Keep that page out
of the comparison. Exclude the six reserved 1929/30 pages throughout.

* Reconstruct the standard projective view and inspect an additional
  130 px above and below it wherever present in the camera frame. Keep
  the horizontal crop. Mask unsupported camera coordinates. Confirm
  pixel equality inside the old frame. Do not replace any project views.
* Compare two review queues on the 236 other edges. Baseline is distance
  to the closest detected row box. New score is total extra ink area
  in components on the extended page. Use the project ink mask, area
  at least 60, dimensions 6–300 px, at least 40 pixels and 5 px of
  depth beyond the boundary. Exclude components touching the outer
  5% left or right, those reaching the new outer border, and those with
  no strong ink (peak darkness below 0.35). Order by decreasing score
  or increasing baseline distance, then page, then top before bottom.
  Check the first 12 of each queue. I expect few other large omissions,
  and more useful edges in the new queue.
* Screen all edges on shuffled reduced strips with the old boundary
  indicated, without scores, IDs or edition text. Use full strips to
  check positives and ambiguities before looking at the rankings.
  Count visible additional writing that could help identify a word,
  letter or symbol. Record uncertain cases, page numbers, rules, stray
  ticks and tiny stroke tips separately from useful additions. This is
  one analyst's visual judgement. I have seen some standard page crops
  previously. This is neither a blind transcription nor an accuracy test.
* Check the hits against the worker's notes afterwards. The labels
  concern newly visible ink only. They do not imply a change to text.
