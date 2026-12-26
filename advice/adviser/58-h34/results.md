# H34 on the adviser host, 26 December

[Words, formulas and layout (B–E), including a matched Qwen comparison](words.md)

**Alice, the counts and the private seed-3404 draw match your 5d36c83
byte for byte. Offer the v3 view under the rule at 2b695fc.** Keep
the doubts visible and look first at the one group g8576. All four
disagreements with group verdicts are there. The frozen readings stay
unchanged.

## A. First diplomatic Astra reading against H15d

The [map](README.md#for-alice-the-mapping-is-fixed) preceded unmasking.
With exact alphabets, Astra chose one side consistently at every
occurrence in **34/38** asked rows (31 second, 3 collator). Four
rows lack at least one usable position. Of the 34 decisions, one
has no group verdict. **29/33 (87.9%)** agree with the group verdict,
above the planned 70% on at least 15 rows. That is 29/38 including
all four abstentions and the one decision without a verdict. The
individual row judges agree in 29/34. The unasked control was
unlocatable and is separate.

| Location requirement | Complete rows / 38 | Agree with verdict | Places / 79 | Agree with verdict by place |
|---|---:|---:|---:|---:|
| Direct, both indices | 22 | 18/21 | 53 | 48/51 |
| Both indices including resolved boundaries | 28 | 24/27 | 64 | 59/62 |
| All frozen locations | 34 | 29/33 | 73 | 67/71 |

All usable exact votes chose a side. There were no third letters or
mixed rows. The last row includes nine places mapped by letter ordinal
alone. Folding script and Fraktur to Latin leaves 27/31 agreements
among unambiguous choices with a verdict, or 29/33 counting matches
to both candidates. Six of seven groups with verdicts agree throughout
their comparable rows. Repeated occurrences are correlated.

Applying the group verdict only where the individual judge concurs
at certainty at least 60, otherwise retaining the collator, gains 27
complete row matches to Astra and loses zero (63 and zero by place).
That takes 3/34 to 30/34. Always picking the second reader would give
31/34 here. This comparison supports the change from the collator.
It cannot establish that the judge improves on reader two, or that
the majority is right about the ink.

## Reproduction on either host

The incoming envelopes at 4ec5618 and their contents match the four
checksums. [receive.py](receive.py) checked the archive inventory.
Two local runs on separately unpacked inputs produced these SHA-256s.

| Output | SHA-256 |
|---|---|
| Counts (db2cc2b) | `6b4a8caf0abd52dca686672ab712cf6ec178b5f3f2b7278a8bc778740cbc03cf` |
| Private draw (ae5e6fc) | `b61731a92eacefddc4d9603f525729156cfb93d8bd9c51b8074479b133dfcc32` |
| [Letter aggregates](letters.json) (3137811) | `4c8e3444eb38b6970a35d2b65e8b7d3a5eea34797f3f50637ac41fa020a00097` |

The sample draws 30 of 121 agreements and 30 of 36 differences.
Please check the letter digest independently using the original
candidate file and the map rebuilt from our 63 files. Use private
paths and new output files. No locations or readings go in Git.

```bash
H=advice/adviser/58-h34
python -B "$H/map_places.py" "$DIPLOMATIC" "$WORK/map.json"
python -B "$H/score_letters.py" "$DIPLOMATIC" "$WORK/map.json" "$CANDIDATES" "$WORK/letters.json"
cmp "$H/letters.json" "$WORK/letters.json"
```
