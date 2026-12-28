# Can we recognize the two parentheses independently?

Starting at 169257e8 with the worker through 87264aac. [Study 104](../104-contrast/README.md)
found that two 1927 H91 disagreements turn on round parentheses around
the same final letter. The image classifier was sensitive to pointing error
and often treated a single adjacent parenthesis as a pair. This is further
development on the same 269 Bernays examples. I have seen the 104 results
and examples of the formula skeletons. I have not measured these new scores.

* Keep study 104's photo folds, labels, 10 px cells and outer 60 px bands.
  Split the feature into left and right, normalize each separately and
  predict just the immediately adjacent parenthesis on that side. As in
  104 use mean cosine similarity to positives minus that to negatives.
  Call a pair when the lower of the two scores exceeds zero. Keep a
  separate control that learns the same labels from the opposite bands.
* For small pointing errors average the nine feature vectors at offsets
  −10, 0 and 10 on each axis and normalize again, for both training and
  testing. Do this at every probe, including the eight shifted probes.
  Compare the original joint score, joint with averaging, separate sides
  without averaging and **separate sides with averaging**. Also train the
  latter withholding all two-parenthesis examples, so it has to assemble
  pairs from observations of single signs. Omit any vote lacking a class.
* Report calls at the nominal centre for pairs, singles and neither, with
  hand centres separate, plus changes across the nine positions. The
  principal contrast is the fraction of 49 positives called a pair at
  **all nine** and of 95 singles ever called a pair. I expect separate
  averaged scores to recover at least 15 stable pairs (previously five)
  and fewer false pairs at the centre than the old 15 on singles, though
  averaging the joint features may account for much of the stability gain.
  Check whether any gain simply reflects a loss of sensitivity at centre.
* To separate local evidence from letter identity and style, compare
  every pair vs single with the same letter and photo, and within a row
  where possible. The sign under test is the one missing on the single.
  Which example gets the higher score for that sign? Compare averaged
  separate models using its own band, the opposite band and the version
  trained without pairs. Include ties as half and report support by photo
  since comparisons sharing examples are dependent. I expect the own
  band to win more often than the opposite one.
* Recheck the two unresolved 1927 examples on both H90 readers' right
  endpoints with the same nine probes. Count side and pair votes only.
  Positions are approximate, and skeletons are indirect labels for ink.
  These are sensitivity checks, with no adjudication or publication of
  case identities, images, keys or changes to the edition.
