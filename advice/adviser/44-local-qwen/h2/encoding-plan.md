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

## Protocol exception during B, before scoring either new arm

The reader stopped on shuffled strip 33 because two of the seven returned array elements were blank strings. The request produced a syntactically valid reply and was cached before validation. Keep the reply as supplied. Resume from that cache with **no regeneration**. Retain all blank entries, count and disclose them and score each empty token sequence as one unmatchable symbol. Thus a blank entry can incur a replacement or extra expression, never a match. Keep other schema checks and reject blank references. This conservative exception is applied uniformly on replay. The first run had no such entries. Reader times for a resumed run exclude the first attempt unless listed separately.

## Twice-truncated row

B also stopped on a second end-of-length response, for shuffled position 114 (zero-based). The 1,024-token attempt and the allowed 2,048-token retry both failed. Retain the failure explicitly and charge every marked reference expression on that row as missing. Never ask again for that strip in that condition. Apply this same rule to C. Record times across resumed attempts and count tokens only for successful replies.
