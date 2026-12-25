# The optical network tied the wrong-image control

[Plan](optical-plan.md) · [Frozen decision procedure](optical.py) · [Scorer](optical_score.py) · [Aggregate counts](optical-counts.json)

Qwen4's two context variants gave different strings on 53 of the 213 paired rows. On the 97 scored rows they disagreed on 22 strings. Only 13 differences changed the number of word errors. Selecting between the two answers by whole-line optical likelihood failed both targets.

| Rule | Errors on 545 tokens |
|---|---:|
| A1 + LMB first reading | 201 |
| Qwen with the real next page | 188 |
| Qwen with distant context | 184 |
| Higher A1 likelihood on the correct strip | 185 |
| Higher A1 likelihood on a different strip of the same page | 185 |
| Original reading on disagreement | 190 |
| Best possible choice between the two Qwen strings for each row, using the key | 178 |

Versus distant context the new choice saved three errors on two rows and added four on three. Versus the wrong image it saved six errors on four rows and lost six on five. In physical run order, the savings versus the wrong image were +3, +2, −2, −1, −2 and 0. No case for adding this choice to the pipeline. Even the oracle could save just six over the better fixed arm on this sample. Generating a genuinely different candidate deserves more attention than picking between these two.

The two full CPU passes on 12 threads each produced byte-identical context and insertion files. The first took 17.9 seconds for 213 A1 forward passes and 23.3 seconds including both searches, excluding model load. Replay took 18.0 and 23.6 seconds. The optical model used float32 on CPU. CTC summation used float64. Exhaustive path tests cover repeats, impossible targets and blank output. No H5 output or insertion prediction enters this result.

## Reproduction

Use the [continuation study inputs](next-plan.md), the original grayscale line images and the fold 0 last checkpoint. The reader checks the weight digest and the model's list of held-out pages. Choose an empty private output location for OPT. The shared inference helper may warn that CUDA autocast is disabled on CPU.

```bash
umask 077
D=advice/adviser/44-local-qwen
export GB_NO_1927=1 ROCR_VISIBLE_DEVICES="" HIP_VISIBLE_DEVICES="" OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
(cd "$D" && python -B -m unittest -q test_optical)
python -B "$D/optical.py" --data "$DATA" --source "$NEXT" --out "$OPT" --checkpoint "$MODELS/cv/a1_f0/last.pt" --threads 12
sha256sum "$OPT/context.json" "$OPT/insert.json" > "$OPT/answers.sha256"
python -B "$D/optical_score.py" --data "$DATA" --source "$NEXT" --out "$OPT" > "$OPT/context.log"
sed -n '/^{$/,$p' "$OPT/context.log" | diff -u "$D/optical-counts.json" -
sha256sum -c "$OPT/answers.sha256"
```
