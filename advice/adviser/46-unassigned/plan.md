# Ink found by the detector and lost before recognition

On [124.03](../45-ordnung/cut.md), two substantial components present
in the original ink mask never reach a line image. They precede a
disputed outline. Audit how often this occurs within the physical
bounds of a proposed line. Do not assign new text, change training
labels or write to existing line directories.

Use all 119 non-test pages in the 1929/30 geometry inventory. Remove
the six test pages from the manifest before opening any photograph.
Require an exact match to all pinned original line rectangles. Rebuild
the component list and line assignments, retaining only components
of at least five pixels as in the segmentation code. Verify that no
component has two owners. Count components without an owner and
their ink area. Separate those with at least 60 pixels of ink,
the minimum for retaining a line. Count how many of these lie
completely inside a line rectangle, in exactly one such rectangle,
and inside the horizontal span of assigned ink on both sides. For
the last test use the component's complete horizontal extent and
require a distinct assigned component wholly to the left and another
wholly to the right, each with at least 30 pixels.

Classify omissions by the actual rule that rejected the component.
As a check, exactly reproduce the line ownership partition before
using the internal rejection labels. Never infer the number of words
lost just from the number of components.

I expect at least ten substantial components with no owner inside
exactly one row and flanked by substantial writing, on three or more
pages beyond 124. If so, try making paired line images for recognition
under exactly these conditions. Preserve original geometry and output
identities. Test whether any gains exceed those of adding unrelated
ink. If this condition fails, investigate 124.03 as a local issue.
No 1927 or 1934 data, manuscript answers or reference-based selection.
