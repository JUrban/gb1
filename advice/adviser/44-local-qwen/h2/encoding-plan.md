# Separate command encoding from image scale

Use all 175 previously frozen input strips and the same scoring rules. Leave the first arm unchanged. The two new arms use an at sign instead of a TeX command backslash in the reader instructions and output. Restore at signs to backslashes only after parsing JSON and keep the original cached replies. Arm B uses the original JPEGs. Arm C additionally enlarges both dimensions by two, limiting width to 3,072 pixels without changing aspect ratio, with bicubic resampling and lossless PNG encoding. No retrieval or extra row data. Preserve decoder settings, retries and output limits. Freeze both before scoring.

Count expressions with any nonprinting character among scored rows and report exact, missed, replaced and extra expressions plus within-row symbol edits for all three. I predict at most two affected expressions in B and at least five more exact expressions in C than B. Enlarging cannot create detail missing in the source. It changes how much of the image the visual encoder represents. This is diagnostic work on the same development rows.

## Replication

Use the original pilot data and server. The first run remains in `H2`. Both new arms must have distinct fresh directories. The two new arms receive the same added instruction on encoding, including two short generic syntax examples. That clarification and the encoding change are evaluated together.

```bash
set -eu
umask 077
D=advice/adviser/44-local-qwen/h2
(cd "$D" && python -B -m unittest -q test_symbols)
for arm in at large; do
    python -B "$D/read.py" --data "$DATA" --out "$H2-$arm" --arm "$arm"
    sha256sum "$H2-$arm/frozen.json" > "$H2-$arm/answers.sha256"
done
for dir in "$H2" "$H2-at" "$H2-large"; do
    python -B "$D/evaluate.py" --data "$DATA" --out "$dir"
    sha256sum -c "$dir/answers.sha256"
done
```
