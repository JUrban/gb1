# Some ink is lost between segmentation and recognition

[Prior test](plan.md) · [Census](audit.py) · [Counts and coordinates](counts.json)
· [Synthetic checks](test_audit.py)

The [two missing groups on 124.03](../45-ordnung/cut.md) are real,
but the prediction of ten more such cases failed. **Six components
on five other pages** passed the full test. No general change to
the detector or to reader evidence.

| Stage | All permitted pages | Excluding page 124 |
|---|---:|---:|
| Pages | 119 | 118 |
| Proposed rows | 2,830 | 2,806 |
| Components with at least 5 ink pixels | 35,241 | 34,910 |
| Assigned to no row | 427 | 422 |
| Of these, at least 60 pixels | 40 | 38 |
| Completely within at least one row rectangle | 10 | 9 |
| Within just one | 8 | 7 |
| Also flanked on both sides | 7 | 6 |

The omitted components contain 25,080 of 42,321,124 pixels (0.059%).
The fraction is small, but a short sign can change a reading. The
seven flanked components occur on 46.25, 63.05, 65.20, 90.13,
109.25 (two) and 124.03. No claim that all seven are writing.
This count begins **after** thresholding and removal of border
artefacts. It cannot detect ink that never entered the component set.

The [line finder](../../../src/segment.py) rejects a component if the
nearest eligible line ridge is more than two text scales away vertically.
That rule accounted for 418 losses, including all 40 substantial ones.
Nine more components belonged to groups with fewer than 60 pixels.
No loss was due to the complete absence of a nearby ridge.

The audit reconstructs the centroid and candidate ridge of each
component. It verifies the rejection set, checks that retained ridge
groups are never split between final owners and matches every pinned
row rectangle. The mask and ridge extraction are shared with the
original. Components rejected before the row stage did not appear in
the [earlier search index](../32-avoidance/README.md). That index
also has extra width, height and area constraints.

Use the pinned OpenCV **5.1.0.95** for this computation. An earlier
attempt with 4.12.0.88, used for a separate gradient descriptor,
failed the rectangle check and was discarded. No key files are used.

```bash
U=advice/adviser/46-unassigned
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
(cd "$U" && python -B -m unittest -q test_audit)
python -B "$U/audit.py" --workers 6 | diff -u "$U/counts.json" -
```

## Local follow-up fixed before decoding

On 124.03 component 39 extends three pixels above the proposed
rectangle. Only 47 passes the complete containment rule. Test both
on this known case, keeping all other geometry and recognition
settings fixed. Use the fold 2 A1 checkpoint and the matched fold
language model with page 124 excluded. Reconstruct the original
96-pixel strip byte for byte. Use four conditions, original, 39 only,
47 only and both. Use the original line rectangle even if ink extends
slightly beyond it, since the renderer pads each edge by six pixels.
Also check the effect of rotating the two added shapes by 180 degrees
within their own rectangles, retaining the positions and area.

Inspect the raw greedy output and the first 20 beam strings for each
condition. Report the first beam reading and the rank of the first
complete token match for the proposed verb *bestimmen*, the prior
reader's *liefern*, *einen*, *Schnitt*, *für*, *auf* and *Ordnung*.
I predict that restoring both moves *bestimmen* and *einen* into the
beam together and rotating both removes at least one. Use the beam
with both signs only as a local diagnostic. The conditioning changes
deskew and centering as well as local pixels. No authoritative key
is available for this passage.
