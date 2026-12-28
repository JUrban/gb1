# Were the reported strokes in the recognizer's input?

Worker through 87264aac, starting at 76880210. In study 102 both
handwriting readers supplied signs at five of the eight still open
places where the H91 argument reader said nothing was missing. Does
the [row image](../../../src/lines.py) seen by the optical recognizer
contain the ink at the locations they describe? In particular, could
the line assignment have put it in a neighbouring strip? Studies
[18](../18-ownership/README.md) and [46](../46-unassigned/README.md)
give reasons to check, but I have not yet run this test.

## Pixel intervention

Reconstruct the original page and segmentation, checking the requested
row's vertical bounds against H90. Count mismatch as unavailable.
For a point use that point. For a range use **both ends** with the
reported y. A gap report describes the flanks, not the middle. Take the
nearest connected ink component of at least 30 pixels within a disk
of radius 30 page pixels at each point (after normal cleaning). Track
whether it was assigned to the requested row, another or none.

Set just that component's pixels inside the disk to zero in the
masked darkness image before warping. Freeze all geometry, including
the final trim and centering. A hit requires at least five output
pixels to fall by at least 16 grey levels on the 0–255 scale. Verify
the unmodified strip byte for byte against the project renderer.
Count hits in the full warped image before cropping and in the actual
96 pixel strip. As a sensitivity check ablate the entire disk. Also
ask whether the same component pixels reach the preceding or following
row using that row's own transform. Compare to mere containment of the
reported point in the line rectangle. A response passes if every
endpoint hits, a site if both responses pass.

## Controls and predictions

* Use the 39 hand centres from 1929/30 development pages 122 and 123,
  then the eight hidden formula and six empty controls of H90 in
  1927. I expect at least 35 hand hits and both reports visible on
  at least six formula controls. Report failures and adjacent hits.
* Group the 28 real questions only after measuring geometry. Report
  separately the eight open empty predictions, the five with two
  written readings, the two removals and the three doubtful formulas.
  I expect at least one of the five to have a missed endpoint with
  the same pixels reaching an adjacent row. A miss with no nearby
  stroke is different from a crop or ownership failure.
* Report aggregates only. No independent key for the real marks.
  This probes the input, not word error, sign identity, authorship
  of a line or what the recognizer learned. A positive response
  requires some local signal, never a legible or complete sign.
