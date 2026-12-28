# Image observations before comparing with the example labels

I located all 27 targets using the photographed rows and formula positions,
then checked the individual crops. All 12 disputed positions could be joined
to unique original marks. They span ten questions on only five rows of two
photographs. The three z's are in one fraction. The first is hard to separate
from punctuation and the second touches the bar. Another formula just above
has a very similar opening. I used the fraction itself for all three points.
Approximate centres, including the unclear ones, are in [points.txt](points.txt)
by anonymous ID and rectified x and y. No scores yet.

Two exploratory additions suggested by the images, separate from the
[plan](plan.md), to be checked after freezing the centres.

* Some a's have a round enclosed space. Others look like an open zigzag.
  Predict Latin for a light island of at least 30 pixels in an 80 × 80
  window centred at the point, using Otsu's threshold, four-connected
  components away from the border and a centroid within 18 pixels of the
  point. Predict Fraktur otherwise. Also check at 10 px shifts.
* The first a after the equals sign looks unlike the a inside parentheses
  a short distance to its right. Take every example fitting the pattern
  `= a & ( a )`, add just this second a (three points at the end of the file)
  and ask whether the shapes contrast within the same formula. Use the
  same rule and compare against the original readings after scoring.
  Do not train on these. Also check whether preceding equals alone
  predicts the style of the eight original a's.
