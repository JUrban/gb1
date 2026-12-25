# Read each list entry as a unit

On 1927 page 4, five ordinary row strips contain substantial parts of different regions. One crosses all three. I would give a fresh reader the overview, three zones and **one question for each of the twelve item numbers**, with a separate answer for the underlined material. [Hand-off and test](lead.md) • [segmentation results and crop coordinates](packet.json) • [local packet builder](packet.py).

* The original row IDs are 20, 21, 23, 30 and 32, zero-based. I assign component box centres to the hand rectangles in the lead, left before middle in the overlap. At scale 48 require at least 0.1 scale squared of ink, one dimension at least half a scale, width at most five scales and height at most four. The large curve crosses x 495 and is excluded even without labelling it.
* Recropping and running the regular segmenter gave eight rows on the left, **one more than wanted**, nine on the right and three in the middle. Instead cut each column at the tops of the next numbers, showing another 36 pixels of context each way. Left ends at 2665. I widened the tail crop to x 575 to save its underline. All twelve markers are in their own core. I checked the views visually. Right 2 includes a continuation line, right 3 two more. Overlaps can show parts of other entries, so name the target explicitly. Check descenders, the crossing stroke and the destination of the arrow in the overview. **No measured word gain yet**.
* These are familiar pages. The zones and tail separator are editorial choices for this one page. No key, reader answer or synthetic transcription was needed. Local images stay with the manuscripts.

## A failed search in the other notebook

[First prediction](plan.md) • [outline experiment and transfer prediction](transfer-plan.md) • [panel judgments before seeing the scores](observations.json) • [1927 scores](results27.json) • [1929/30 scores](results29.json).

| Pages excluding source | Runs with dots | Runs with preceding space | True 1234 runs among these | At 0.64 in order | At 0.64 any digit |
|---|---:|---:|---:|---:|---:|
| 1927, 21 | 0 | 16 on 13 pages | 3 | 3 of 3 correct | 3 of 9 correct |
| 1929/30, 119 | 0 | 27 on 21 pages | 0 | 0 of 3 correct | 0 of 25 correct |

The dot condition lost all the parenthesized lists. Both outline scores put the three development positives first, average precision 1 each. I chose 0.64 on these data for the ordered score. It favours that rule. Its averages are mechanically lower since its choices are restricted. In the other year all the positives I predicted failed to appear. Precision zero, ranking comparison undefined, recall over actual lists unknown. These tests judge **the boxed runs**, without an exhaustive census of the pages. A real list can fail the initial geometry.

The three ordered false alarms are interesting. Page 34 repeats a letter down a column, 40 has fractions, and 49 shows syllogistic moods. The [next test](../25-figures/plan.md) takes this last error seriously. An orderly series can provide information that the individual outlines do not. It needs the right hypothesis about what kind of series it is.

## Reproduce

From this directory with the [reconstruction environment](../18-ownership/README.md), OpenCV 5.1.0.95. All three printed files replayed exactly. The detector depends on component IDs. The two optional panel folders show which components I judged. Page 4 appears only as a source of examples and a check on the extraction. The manifest run excludes the six reserved pages. The measurements and tests alone need no pictures.

```bash
umask 077
O=$(mktemp -d)
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B ../18-ownership/reconstruct.py "$O/pages"
python -B ../21-regions/selected.py "$O/more"
python -B packet.py "$O/pages/p004.png" --private "$O/units" | diff -u packet.json -
python -B order.py "$O/pages" --more "$O/more" --private "$O/27" | diff -u results27.json -
python -B order.py "$O/pages" --transfer --private "$O/29" | diff -u results29.json -
python -B measure.py
python -B -m unittest -v
```
