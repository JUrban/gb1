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

## Preprocessing and planned controls

The original page reproduced the two earlier missing groups exactly.
The JPEG begins at (800, 335) of the rectified page. Connected
components 39 and 47 in the full segmentation have 2,126 and 623
pixels. **Neither belongs to any output row.** The disputed double
slant is component 55. It has 1,352 pixels and does belong to row 3.
Investigate the selection failure separately from the identification
of the slant.

The existing gallery has four examples on four distinct pages each
of *für*, *auf*, *die*, *der*. It has one *Schnitt* and no *Ordnung*,
*bezüglich*, *bez* or *für die*. The absence of the latter readings
prevents resolving the full dispute with these examples.

Before opening the crops, use tight masks containing all ink at
least 40% of peak brightness on each grayscale example. Center
the tight rectangle in a square with the longer side mapped to
48 pixels on a 64-pixel canvas. Compare a normalized pixel vector
and a normalized histogram of oriented gradients with 8-pixel cells,
16-pixel blocks, stride 8 and nine bins. Average the two cosines and
average the two nearest similarities per spelling. Break ties in
alphabetical order. Use the same rule with the target binarized at
the fixed JPEG cutoff. Recheck using the original segmentation mask.
Report the score on the single *Schnitt* anchor outside the competition.

For the 16 known short signs hold out every crop from the query page,
even for other spellings. Require at least 12/16 correct and at least
two correct for each spelling. Also omit the true spelling and count
how often an incorrect one scores at least as high as the proposed
answer for the disputed sign. Treat the result as no vote unless
both target masks agree and at most one such false match survives.
This can at most support a particular visual similarity among four
spellings. It cannot decide between those and an unrepresented
reading or determine how many words the writer abbreviated.
