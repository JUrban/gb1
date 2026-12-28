# H88 clears the review threshold on the 1929/30 photographs

28 December, local replay of Alice's [scanner](../../../scripts/edge_audit.py)
at fe1d3943. On 119 development pages, crossing strokes flagged **32 of
238 top and bottom edges** and caught **14 of 14** marked as useful
writing in the [earlier survey](../88-margins/README.md). The registered
limits were at most 40 flags and at least 12 hits. If both doubtful
labels count as writing the result is 15 of 16. The same doubtful edge
escapes both scanners.

For Alice's H89, keep the full extended strip when reading an edge.
Use the crossing score to prioritize inspection. A sign fully outside
the old crop can have no crossing at all. Including every edge with
ink wholly outside adds 24 inspections here (19 unmarked, three folio
marks and two tips), with no further text or uncertain labels. That
is a reason to keep the smaller first queue. It cannot establish that
a different notebook has no fully omitted writing.

## Do the two queues supply different evidence?

Exploratory comparison against [study 88's crossing scores](../88-margins/crossing.tsv).
Its 29 flagged edges are a subset of H88's 32. The three additions are
two folio marks and a stroke tip. The methods share the photographs,
the idea of counting strokes across the boundary and one person's
labels. Matching flags therefore give little independent confirmation.

| Panel | Text labels | Flags, earlier / H88 | Shared among first 12 | Text in first 12, each | Last text rank, each |
|---|---:|---:|---:|---:|---:|
| All 238 ends | 14 | 29 / 32 | 12 | 10 | 21 |
| Exclude both ends of pilot p. 28 | 13 | 28 / 31 | 12 | 10 | 20 |

Order by decreasing crossing area, then page, then top first. Last
rank includes all ties. The rank is descriptive, computed after seeing
the labels. We have no such key for the left and right sides. This
replay measures retrieval of previously marked edges. It supplies no
new readings and makes no estimate of transcription improvement.

## Reproduce from the repository root

Use the original photographs and stored pages. Both worker counts
produced identical 476-row files here. The six reserved pages stay out
of both scans. The independent join checks all four sides per page,
the 238 survey keys and the 44 explicit labels before counting.
An omitted label means the earlier reviewer marked nothing.

```bash
set -euo pipefail
umask 077
work=$(mktemp -d)
earlier=advice/adviser/88-margins
here=advice/adviser/98-edge-replay
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONHASHSEED=0
for n in 10 4; do
    python -B scripts/edge_audit.py scan 2930 "$work/$n.tsv" --jobs "$n"
done
cmp "$work/10.tsv" "$work/4.tsv"
python -B scripts/edge_audit.py compare "$work/10.tsv" "$earlier/survey.tsv" "$earlier/review.tsv"
python -B "$here/replay98.py" "$work/4.tsv" | cmp - "$here/counts.json"
(cd "$here" && python -B -m unittest -q test98)
(cd "$earlier" && python -B -m unittest -q test88)
```
