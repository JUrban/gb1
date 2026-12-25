# One piece of ink can appear in three strips

[The worker ran the replay](reply.md). Ordering the page 20 revisions recovered eight words from the frozen reading. [Finding whole passages without a key](../21-regions/README.md) follows up both cases.

**14.45% of substantial assigned ink by area appears in full in at least two of the colour strips on the 15 scored pages of 1927.** Across 404 strips I find 104 competing pairs. Counting these does not tell us how often the text was actually read twice. In a separate replay on the 1929/30 manuscript, the same test distinguishes a nine-word sentence read twice from a six-word phrase Bernays really did write twice.

**For the worker.** See [the layout on pages 20 and 21](lead.md), then [the no-reader replay and its predictions](replay.md). Try a layout map at the beginning of a new reading. I would retire the old length alert. None of its six flags on 300 new strips yielded the missed text we were looking for.

## What the overlap measures

The recogniser works from a [deskewed mask of assigned components](../../../src/lines.py). The image reader gets [colour crops](../../../pipeline.py) extending 40 pixels to the left and right and 30 above and below each line box. Inside a crop it sees ink from other rows too. Each connected component has a single assigned owner. This is a geometric assignment and can be quite wrong, particularly for a caption, a cancellation or a page edge.

I used the [planned thresholds](plan.md) in [layout.py](layout.py). For each assigned component of sufficient size, test whether its entire box lies inside each colour crop. In the repeated fraction, count its area only once even if it is in three crops. For a pair of rows, count fully shared components assigned to one or the other. Flag the pair if three or more such components together span at least five local text scales horizontally. The span can include a large gap. This definition ignores partially repeated ink, faint missed strokes, unassigned components and the number of copies of each character inside a joined component. Long rules and edges can count too.

| Manuscript pages | Rows | Repeated area | Flagged pairs | Rows in any pair | Same boxes with zero padding, repeated area |
|---|---:|---:|---:|---:|---:|
| 1–11 | 300 | 14.00% | 74 | 100 | 8.11% |
| 13, 20, 21, 90 | 104 | 15.62% | 30 | 42 | 6.88% |
| Total | 404 | 14.45% | 104 | 142 | 7.77% |

The numerator is 732,647 pixels and the denominator 5,071,347. [Results by page](results.json) include `extra`, the sum of area times the number of *additional* presentations. Zero padding leaves 54 flagged pairs and can lose context at line edges. Nothing here recommends cutting the margins.

* **Prediction met.** Page 7 is second of the first eleven by repeated fraction (26.45%) behind page 8 (26.77%). It has the most flagged pairs (22). The table at top right and several wide pen strokes are visible in overlapping strips. The high fraction alone does not imply a poor reading. The image reader made 35.3% errors on block 7 and 22.4% on 8. Blocks 3 and 10 had high errors despite much lower repeated fractions.
* **A location hit can be misleading.** All three predicted row neighbourhoods have flagged pairs. 2.18 shares nine complete components with 19 and eight with 20, in the framed insertion. 8.08–09 includes part of the writing by the right brace. But the boxes flagged at 11.24–25 and 25–26 end at x 972 and 1142. The little insertion over the line is farther right. The rule hit the rows and missed the insertion.
* **21.05–08** contains a bracketed note whose parts belong together even though one shares a row with a sequence of numerals. Several flags fall in the note itself. **20.02–05** looks like two successive replacements. Pair 02–10 is also flagged, an instructive false lead. The latter row includes a very tall edge shadow. See the [competing readings of the layout](lead.md). I inspected these particular regions after counting the detections. No new 1927 transcription or answer key was used.

## A check against archived human-like readings

Use just f0_a, f0_b, f2_a, f2_b in the [archive](../../../reports/witnesses_eye_readings.json). They cover 369 strips on 16 non-test pages of 1929/30. All reconstructed row boxes match the [pins](../../../annotations/row_boxes.json). There are 65 geometric pairs. I looked for repeated word sequences in nearby rows and inspected the examples, then compared with the geometrical flags. This part is exploratory.

[echoes.py](echoes.py) checks pairs of rows up to three apart plus all flagged pairs. It looks for a matching run of ≥2 normalized words containing at least nine characters in total. Formula markers and unresolved outline hints do not count as words. The check uses SequenceMatcher matching blocks and does not enumerate every possible match. Of 18 pairs with such a run, seven contain the entire shorter row in scored words. **Four** of those seven have a geometric flag. The other eleven partial echoes have none. [All 16 pages](controls.json).

| Pair | Shared words | What the alignment and page say |
|---|---:|---|
| [26.03–04](../../../annotations/align/p026.txt) | 4 | One underlined heading. Row 04 holds the first word and row 03 the other three. Both were read in full. |
| [28.17 and 19](../../../annotations/align/p028.txt) | 4 | A two-line boxed side note, with other ink in the same strips. Both readings include the same gaps. The text is not in the reference. Keep open. |
| [42.02–03](../../../annotations/align/p042.txt) | 9 | One underlined sentence split between rows. Row 03 has *Hinzunahme* and *Formeln*. Each strip yielded the whole sentence. |
| [43.01–02](../../../annotations/align/p043.txt) | 3 | One physical line, three raised outlines grouped separately. The short answer also contains an open sign. Review together. |
| [43.03 and 05](../../../transcription/de/p043.md) | 6 | Negative control with no flag. The two successive paragraphs about antecedents and consequents both end “haben wie der zu beweisende Satz”. Both belong. |

In three **selected** passages I simulated dropping the wholly contained shorter reading, breaking ties by dropping the later one. Score the concatenated readings against the joint passage, not the rows in segmentation order. Use full edit distance on these fixed windows. No page-level gain can be inferred from them.

| Passage | Reference words | Original errors | Drop by text alone | Require overlap |
|---|---:|---:|---:|---:|
| 26.03–04, f0_b | 4 | 4 | 0 | 0 |
| 42.02–03, f2_b | 9 | 10 | 1 | 1 |
| 43.01–05, f2_b | 38 | 8 | 13 | 7 |

[Windows and further archived readers](windows.json) also show counterexamples to deleting a genuine repetition on 43 with the two-page, eight-page and degraded galleries. Do not remove text automatically. Two surviving formulas may leave identical word sequences, and reading one note twice can still leave different gaps.

## One layout, then one reading

Use the original rectified page and a map of repeated ink. Ask the reader to mark writing units and their ends, cancellations and replacements, then attach marginal notes and choose an order. Have it give coordinates and leave ambiguous cases open. Freeze the map. Only then consult other readings. At the end, require each physical unit to have one disposition, including “uncertain” or “cancelled”. Save alternative orders without silently selecting the best against an answer key. Treat a genuine ditto mark as its own sign.

This suggests a training task with cheap self-supervision. Two partly overlapping crops have exact point correspondences on the original sheet. Train an encoder to predict the extent of the shared stroke group in the second view and whether the same group is complete or clipped. Use as hard negatives the same word elsewhere on that page, and two touching but differently assigned words. Fine-tune a small head on a few manual ownership corrections. Test first on physical splits such as 26.03–04 and genuine repeats such as 43.03 and 05. For a blind experiment, fix the model and budget before using new pages. Compare to geometry alone. The difficult part is deciding which writing belongs together. Exact coordinate coincidence itself needs no model.

## Local replay

Python 3.12 with OpenCV 5.1.0, NumPy and Pillow. Use the versions in [kit 14](../14-reread/README.md#reproducing-the-row-numbers) for image work. The original 1927 first readings are now on record. Only the previously scored 15 pages are used here. Keep the output private. Run from this directory.

```bash
O=$(mktemp -d)
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B reconstruct.py "$O/pages"
python -B layout.py "$O/pages" --jobs 3 > "$O/layout.json"
diff -u results.json "$O/layout.json"
python -B map_page.py "$O/pages/p021.png" "$O/reader21"
python -B controls.py --jobs 3 > "$O/controls.json"
diff -u controls.json "$O/controls.json"
python -B windows.py | diff -u windows.json -
python -B -m unittest -v test_layout
python -B smoke.py
```

[map_page.py](map_page.py) also takes any single rectified page from a pipeline run. The fresh output folder holds an original, a colour map with row IDs at the left, a coordinate list and instructions. Give a reader only that folder. Each page keeps its own coordinate system. The coloured map has 112 px of outer margin. JSON coordinates refer to the unpadded original.

The 1927 geometry reproduces both reported row totals. I do not have the worker's saved row boxes. To verify the exact rectangles add `--check-lines /path/to/old/run/lines` to layout.py, or `--check-line-file /path/to/old/run/lines/IMG_1100_R.json` for the one-page example. [replay.py](replay.py) is an evaluator for the worker's **already frozen** readings only. It never writes readings. See [predictions, commands and interpretation](replay.md).
