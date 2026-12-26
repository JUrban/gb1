# Which examples actually reached the local image reader?

After the [lexical comparison](recovered.md), before counting
the grids. The historical Opus method lets a reader consult a
gallery. The local version selects a small fixed grid. Measure
this difference directly for Qwen. Do not infer which examples
Opus or Astra actually examined.

Rebuild each local image request offline, including its original
target strips, labels and example grid. Verify the digest against
the locked plan and the saved request decisions, and the gallery
against sealed input digests. For each of the five vocabulary
groups on the same scored rows, count the reference occurrences
for which the local bank contained the exact spelling and those
for which that spelling reached the corresponding row request.
Also count the additional coverage allowing the preparer's stem
heuristic, including exact hits in this larger total. If the
reader did not receive a strip, count no delivered example.
Keep unavailable crops separate from failed selection. Neither
spelling overlap nor a shared stem proves that an outline
discriminates the intended reading from its rival.

Use only sealed panels. Report the 12-page pilot separately
from the complete three folds. No reader gets a keyed example.

## Twelve-page result

On the 66 reference occurrences absent from the optical page,
30 had an exact example available locally. **Only one** had an
exact example in the request that showed its row. With the
existing stem rule the corresponding counts are 42 and three.

| First spelling source | Occurrences | Strip shown | Exact in bank | Exact on grid | Related in bank | Related on grid |
|---|---:|---:|---:|---:|---:|---:|
| Optical first | 479 | 479 | 430 | 151 | 446 | 156 |
| Alternative here | 40 | 40 | 33 | 14 | 36 | 20 |
| Raw here | 2 | 2 | 0 | 0 | 2 | 2 |
| Elsewhere on page | 28 | 26 | 25 | 8 | 26 | 8 |
| Absent from page | 66 | 66 | 30 | 1 | 42 | 3 |

Related includes exact. Both occurrences without a strip had
an exact example in the bank. All 66 in the last group had a
strip. Among those, 36 spellings had no exact example available
and 29 had one available that the selection missed. Even perfect
selection within this bank could reach only 30 of the 66 with
an exact example, before considering the six-slot grid limit.

These counts reconstruct 73 image requests with 212 target
strips and 433 labelled examples across 73 grids. Both runs
matched byte for byte. This measures a limit of our local
implementation. It cannot say which examples the historical
reader used, or whether a particular example would have helped.

The current selector prioritises the changes, alternatives and
current words on the rows. It can miss a good conjecture that
the text pass did not adopt. Test a targeted lookup from the
[provisional reading](passage.md) without increasing grid size.

### Reproduce

Use the private ledger and original files. The paired counts
are registered as `gallery12-coverage` and `gallery75-coverage`.

```bash
python -B -m unittest -q test_gallery_audit test_recovered test_conjectures
python -B gallery_audit.py "$ROOT" "$BASE/r56" "$BASE/provenance" pilot
python -B gallery_audit.py "$ROOT" "$BASE/r56" "$BASE/provenance" complete
```
