# Locating the handwriting before the score changes

I inspected the 33 image crops with a grid and checked the resulting
masks over the grey images. [Regions](regions.txt) are polygons enclosing
the intended strokes, clipped to pixels near ink by [this rule](regions108.py).
First column is the zero-based index in study 106's `centres106.read()`.
Next comes the immediate mark, followed for negatives by the next glyph.
The dot denotes the centred multiplication dot. For each shape, coordinates
are in pixels from the target letter's centre horizontally and from 81 px
above the centre vertically, increasing downwards. A vertical bar separates
the two shapes. The gradient samples can reach 99 px to the right. Page
edges repeat as in the original feature extraction.

* At 23 the closing sign of `(u)` touches the opening sign of `(v)`.
  I assigned the left part of the joined stroke to the closing sign.
  This is an uncertain division. At 17 the letter comes close to its arc.
* At 59 the long less-than sign reaches the edge of the crop and the
  following a lies outside. Its region is empty (`-`). Keep this as a
  zero change. At 81 only part of the following n is in view. At 18 the
  x reaches the right edge. Strokes at the edges of other regions can
  also contribute at only a subset of shifts.
* The two negative u examples on p. 50 are 24 and 25. The negative and
  positive x on p. 53 are 34 and 35. These four separations look clear.
  The visible y following the mark is distinct at 1, 12, 20, 24, 29 and
  34. The bottom of a long descender can extend outside the nominal band.

No score changes measured yet. These annotations use the previous
readings, so their purpose is to test the detector's behaviour.
