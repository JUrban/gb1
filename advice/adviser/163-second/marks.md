# Nine new examples

[Boxes](folios.tsv) are page, left, top, right, bottom in the original
rectified leaf, excluding right and bottom. Use the existing whole-leaf
mask and retain only the largest 8-connected component in each new box
before taking its tight bounds. This drops part of a framing stroke at
1 and stray punctuation at 5, 7 and 9. On 2, 4 and 6 the top of the
number meets the top edge of the rectified image and may be clipped.
Keep those shapes as observed. The five development photographs do
not supply any of the evaluation cases. All older boxes and masks
stay as in study 162.
