# First cut on 124.03

[Prediction before viewing](plan.md) · I have now inspected the natural
colour row strip and its normalized detector counterpart. No labelled
example was opened in making these cuts. Coordinates below are in
`data/linecrops/p124/l03.jpg`, 1208 by 243, x rightwards, y downwards,
with exclusive upper endpoints.

* The large outline I provisionally take for *Schnitt* occupies
  (652, 31) to (833, 162). A narrow double slant lies underneath its
  right end. That slant is the disputed interval, (772, 94) to
  (828, 179). The long descending stem I take for *Ordnung* belongs
  to the next outline, (876, 89) to (978, 182). The last symbol looks
  like the formula letter A. The bounding rectangles of the first
  two outlines overlap. Their ink is separate.
* The two nearly parallel strokes of the middle sign are joined low
  on the left. There is no separate small sign before the next word.
  A threshold on OpenCV grayscale below 100 yields one eight-connected
  component. At 84 the thinner, higher stroke loses part of its top
  and separates. By 88 the two are together again. This looks like
  a single sign or a joined group. **My prediction of an independent
  second article is unsupported.** It would be premature to conclude
  there is no article.
* In the 679 by 96 detector strip the candidate is also present at
  (435, 44) to (468, 93) for brightness above 80. The natural row
  has two earlier outlines, near x = 460 and 585, missing from this
  strip. Identify where those went before using the recogniser as
  corroboration for the rest of the sentence.

For the next comparison use the entire disputed component selected
at (795, 132) or the unique component matching the bounding box above
at threshold 100. Do not select one slant as the article after seeing
training examples. Check the two neighbouring signs as anchors.
Candidate spellings, in advance, are *für*, *auf*, *bezüglich*,
*die*, *der*, with *für die* considered separately if the gallery
contains an actual joined specimen. Also check for a literal *bez*.
Use every available eligible gallery example, preserving its source.
