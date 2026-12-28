# When there is no extra parenthesis

Worker through 87264aac, starting at 7bd89f67. [Study 106](../106-transfer/README.md)
found 29/30 correct **when told which side differs**, in the subset
where every independent displacement gave the same ordering. Can a
scholar use this to find the distinguishing sign without being told
where to look? I know the original results. I have not computed the
controls below. This reuses two development sets, with no fresh readers.

* Same photographs, letter centres, labels, folds, 9 × 9 pointing
  shifts and averaged separate side detectors as before. Compare each
  of the 55 matched 1927 pairs and 40 old 1929/30 pairs twice. On one
  side exactly one occurrence has a parenthesis. On the other **both**
  do. Use each detector on its own side for its own label.
* A vote names the occurrence with the higher score at all 81 combinations
  (gap greater than 1e−10), otherwise pass. Primary negative control
  is votes on the shared side. Report overlap with votes on the changing
  side. If we know exactly one side differs, take a decision only when
  exactly one side votes. Require the right side **and** the right
  occurrence. Break down by side and show support across photographs.
* Repeat with a stricter rule. Use the nearest training mean cutoff
  from [study 105](../105-flanks/README.md), separately per side and
  training fold. Require one entire score interval above the cutoff and
  the other below it, with the same tolerance. I expect fewer false
  votes but a substantial coverage loss. No threshold tuning.
* Count side votes over **all** unordered pairs of the same letter
  within one row of each existing sample. Include pairs outside the
  original contrast, distinguish both present from both absent and
  report direction errors separately from passes. Count false choices
  even when neither side differs. The 1927 sample was selected to
  contain a contrast per group, so the rates cannot estimate how often
  an arbitrary manuscript row would trigger a review.

No changes to the edition or benchmarks. A pass need not mean equality.
