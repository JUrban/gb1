# The small word before Ordnung remains open

[Prediction](plan.md) · [Physical cut and test](cut.md) ·
[Comparison](compare45.py) · [Counts](counts.json)

The row 124.03 hypothesis *für die* predicted a separable second
outline. I see one connected double slant with a low join. It is
compatible with a contraction. Counting connected components cannot
establish how many words the writer meant.

The simple image comparison ranks *für* first on both versions of
this ink. **Do not count this as an independent vote.** Only nine
of sixteen known signs were assigned correctly with the query page
held out. Five of sixteen false alternatives matched at least as
well as the original-page query. With the JPEG query, seven did.
The candidate library lacks the joined phrase and the proposed
abbreviation, so neither has been tested.

| True label | Predicted auf | der | die | für |
|---|---:|---:|---:|---:|
| auf | 2 | 0 | 0 | 2 |
| der | 1 | 1 | 2 | 0 |
| die | 1 | 0 | 3 | 0 |
| für | 1 | 0 | 0 | 3 |

The anchor preceding the sign scores .602 on the original mask
and .585 on the JPEG against the single labelled *Schnitt*.
With only one example and no labelled *Ordnung*, neither boundary
can be confirmed this way. Two ink groups earlier in the sentence
are absent from the recogniser input. See the [separate assignment
audit](../46-unassigned/plan.md).

## Reproduce

Use the [private training gallery](../44-local-qwen/gallery-plan.md)
and an environment with OpenCV 4.12.0.88, NumPy and Pillow. Use
OpenCV 5.1.0.95 separately for the full segmentation census. The
older version provides the histogram of oriented gradients used
here. This script checks the exact JPEG and pins five original
component positions, areas and assignments on page 124.

```bash
O=advice/adviser/45-ordnung
(cd "$O" && python -B -m unittest -q test_compare45)
python -B "$O/compare45.py" --data "$DATA" --gallery "$RUN/gallery" | diff -u "$O/counts.json" -
```
