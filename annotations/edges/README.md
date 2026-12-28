# Where the straightened page cuts through writing

The page stage fits a quadrilateral to the sheet in the photograph and warps it to a rectangle; a sheet
with two leaves is split at the fold.  Where the quadrilateral lies inside the paper, or the split lies
beside the fold, writing is cut off, and no later stage can know.  `scripts/edge_audit.py scan` builds every
page again 130 pixels wider on all four sides and measures the ink on the far side of each old edge.
(The fault was found by the other worker on page 28 of 1929/30: `advice/adviser/87-links`, `88-margins`.)

| file | what |
|---|---|
| `ms2930.tsv` | the 119 development pages of 1929/30, four edges each (the six reserved pages are not measured) |
| `ms1927.tsv` | the 117 page images of the 1927 notebook (110 of them are published pages) |
| `ms2930_sides_by_eye.tsv` | what the 40 flagged side edges of 1929/30 show, looked at by the worker who wrote the program |
| `h89/` | the first reader pass over the flagged side edges of 1929/30 (H89): `items.tsv` (what was asked: 37 edges, 18 hidden controls, 3 edges left out), `rows.md` (what a reader saw beside the pictures), `opus/answers.tsv`, `sonnet/answers.tsv`, `overrules.tsv` (five controls judged by eye, with reasons), `score.json`, `PROVENANCE.json` |

The table of the 1934 manuscript stays on the machine that made it; its counts are in the notebook (H88).

Columns: `kind` is `top`, `bottom`, `outer` (the side away from the fold; both sides of a single leaf) or
`gutter`; `same` is the share of pixels in which the rebuilt page equalled the stored one before the stored
one was put in its place, `diff` the largest difference of a channel (rounding; larger for re-shoots with
hand-set corners); `frame` the share of the 130-pixel band that the photograph holds; `paper` how far the
paper goes on beyond the edge (median, pixels); `crossing` the area beyond the edge of strokes that run
across it, with paper around them, and `pieces` their number: **an edge is flagged when `crossing` is not
0**; `whole` and `beyond`, strokes that lie wholly beyond the edge on paper; `at_end`, strokes across the
edge that lie along the end of the paper (the paper's own edge and its shadow, or writing that reaches it):
a second queue, not a flag; `box` the largest piece (x, y, width, height in the old page's pixels).

The measure orders a review.  It reads nothing, and a line that lies wholly beyond an edge has no stroke
across it.  Strips (`scan --strips`, `strip`) are pictures and are not in Git.

**What the reader pass found (H89).**  Two readers, each alone, saw the row's band from the wider page and
the typed row without its end, and typed what stands beyond the old edge (`scripts/edge_pass.py`, brief
`config/edge_pass.md`).  Both had all 15 sound controls right; three controls were built on rows whose typed
text and line of ink do not match.  At the 24 right edges both typed a sign at 19, and at 16 of them an end
of the row as typed; no doubt against a row of our second pass; two closing brackets and one untyped piece
of a line against the transcription.  At the 8 left edges at the fold both called the ink the facing page's.
The pictures are not in Git.
