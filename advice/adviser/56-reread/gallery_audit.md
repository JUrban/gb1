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
