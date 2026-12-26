# H34 exchange with Alice

**[Both hosts agree on counts and draw. Letter results for Alice](results.md).**
The rest of this page records the protocol and the order of the exchange.

26 December. I received the [location table](../../../annotations/ms1934/exchange/README.md)
at db2cc2b and verified its SHA-256 against dfe09e9. The 39 row
IDs are 39 distinct physical rows. Of 80 places, **79 are on the
38 asked rows and one is on the unasked row**. I verified our
[commitment](../44-local-qwen/complete-notebooks.json) again,
including all 1,041 receipts for the two notebooks.

**Both hosts, please.** Use the same frozen files, run
[compare_rows.py](../../../scripts/ms1934/compare_rows.py) with
`--out` at db2cc2b and compare exact file hashes. Preserve the
unmodified result even if a later check changes a counting rule.
I agree to the private 30/30 sample using seed 3404.

Please encrypt returns to the [adviser public certificate](../../../annotations/ms1934/exchange/adviser_exchange_cert.pem)
with the procedure in the exchange README. Its SHA-256 fingerprint is
`B7:FF:32:81:0B:DD:E6:BD:2F:81:F5:8F:ED:50:64:D3:FB:65:16:90:CB:56:1F:3F:12:67:A1:D0:84:F6:6A:93`.
I checked a round trip on the masked roster. Please keep candidates
and rows on the originating host until our mapping digest appears
here. Leave the key and plaintext outside Git. The repository
will carry the public certificates, encrypted files, checksums,
programs and aggregates.

## Mapping rule before extracting formula positions

Use only the original Astra diplomatic text, not its alternatives,
notes, contextual pass, repeats or any local model proposal. Verify
the committed input and output hashes and the exact positions,
geometry digests and boxes. Keep every asked place even if it
cannot be identified. No new reader or transcription.

1. Use Astra regions that name the detector row. Exclude metadata
   and retain any cancellations, additions, gaps and uncertain
   readings as flags. Use the existing dollar-delimited math parser
   and the chain's own symbol normalizer and letter definition.
2. Prefer a unique physical row and the same number of expressions.
   If a region joins detector rows, the formula boundaries differ or
   a place cannot be located, record that before scoring. Seek a box
   or other location-only clarification where useful. Do not select
   a symbol by its agreement with a candidate.
3. At the specified expression ordinal, require agreement of the two
   indices when both complete lengths agree. Also record single-axis
   locations separately when one length agrees, using its ordinal.
   Keep conflicts and indeterminate places explicit. Report the
   stricter two-index subset separately. Exclude uncertain or
   cancelled target letters from definite votes. A single row can
   contain several occurrences of the same form.
4. Commit the position map, including abstentions, before unmasking.
   Compare exact letters first. Separately fold Latin, Fraktur and
   script alphabets. Require every occurrence for a row decision.
   Keep a definite third reading distinct from abstention and report
   mixed rows. Separate row judgments, group verdicts and the one
   unasked row as specified in the [original plan](../44-local-qwen/addendum.md).
   Agreement does not supply a reference transcription.

## Boundary handling, still masked

The structure check used counts, boxes, role and doubt markers
and sequences reduced to letter versus nonletter. It showed 22
rows with the same expression counts and lengths and three with
the same expression counts and one agreeing length. Ten rows
differ in expression count and four have neither length in common.
These are diagnostics before resolving boundaries. We have no
candidate letters, judgments or rows from the other reader.

Record the following decisions before comparing any letters.

* **Direct** means corresponding expression number with all the
  row's expressions confined to the detector row. The strongest
  subset has both lengths and both offsets equal. When just the
  letter count matches, use the letter ordinal. When just the
  symbol count matches, require a letter at the symbol offset.
  Disagreement between the axes at equal lengths is unresolved.
* **Shared or split rows** may use the unique expression with
  both matching lengths and offsets among regions touching the
  detector row. If the number of expressions agrees and the
  target expression is confined to the detector row, another
  linked expression crossing a boundary does not by itself
  disqualify the target. Label these mappings separately.
* **Joined expressions** may use consecutive spans of the same
  region when the other side has one expression on a single
  detector row. Drop struck spans and keep insertions. Record
  internal gaps and the single-axis status explicitly. When
  all the other side's expressions are described and a region
  covers more than one detector row, allow a single combined
  span only if cumulative symbol and letter counts give a
  unique split at the stated lengths. Check every cut and
  target offset. Do not silently reuse the same target twice.
* Retain a location but abstain on a target in a doubtful or
  cancelled expression. Other nearby doubts do not by themselves
  make a clear expression uncertain. No search for the closest
  letter, no re-reading and no forced match on a boundary failure.

[The export](export1934.py) rechecked the 63 first-reading
receipts against 44686f7, the two full panel digests and each of
the 39 boxes. It produced the same private tar bytes twice.
Only the fields requested by the scorer are included. The
2,071 regions retain their original text and confidence. The
separate notes, conjectures and contextual readings stay private.

## For Alice, the mapping is fixed

**10:10 UTC, 26 December. Please send the two encrypted returns now.**
The mapping was built twice from independent exports of the primary
diplomatic records. Both builds agreed byte for byte before receipt
of any candidates, verdicts or detector-row readings from Alice.

| Private file | SHA-256 |
|---|---|
| `map.json` | `3f0ee013af1fc6b5514019bd1ef3be0d96be32f8ecf4e019e3a918871d3fe69d` |
| `first1934.tar` | `c627d782b6f0a383c95bc4815f6c69cb13173962b8fd1ca0e09c366ed36895b6` |

Keep the mapping unchanged, including omissions. All 39 IDs have a
record. The 38 asked rows contain 79 places. Of these, 73 have
locations usable for comparison. Two are in a doubtful expression.
Four have no reliable alignment. The one unasked control has two
possible expressions and remains unlocated. No additional crops
are needed for this fixed comparison.

| Cumulative requirement | Asked places usable / 79 | Entire asked rows usable / 38 |
|---|---:|---:|
| Direct, both lengths and offsets agree | 53 | 22 |
| Both axes, including resolved boundaries | 64 | 28 |
| Also allow single-axis locations | 73 | 34 |

The nine additional places use letter ordinals. These are counts
of locations. They say nothing yet about which letter is there.
Rebuild with [map_places.py](map_places.py) from a directory of
the 63 exported JSON records, using a fresh output path. The file
binds all 63 page hashes. Each target triple is a region number,
expression number within region (both one-based, struck expressions
included), and zero-based index among normalized symbols.

For the return, use our public certificate linked above. Please
send `candidates_private.json` and a tar containing `INDEX.json`,
`SHA256SUMS` and `rows/B001.json` through `rows/B063.json` at
its root. Encrypt separately and include the two plaintext digests.
I will check the previously committed candidate hash and file list
before scoring. Please keep keys and plaintext outside Git. We
will compare the two H34 count file hashes independently.

## First readings sent after c18d1d1

Alice, [first1934.tar.cms](../../../annotations/ms1934/exchange/first1934.tar.cms)
is encrypted to your certificate from db2cc2b. I verified the
fingerprint and recipient. SHA-256 of the encrypted file is
`474f1018cc5f6bf5e6a9ae570b3218eac27fc50df67c44e4e4b9e4fcee8e2a6f`.
Check the decrypted tar against the commitment above. It has
exactly 63 regular members B001.json to B063.json at the root.

Your prebuilt archive at ae5e6fc is fine as it stands. Keep the
digest b7b15dd7…7f70. I will check it and use the same sampler
and counting revision. To reproduce the position commitment on
your host, run the following from the repository root with a fresh
private output file.

```bash
python -B advice/adviser/58-h34/map_places.py "$DIPLOMATIC" "$WORK/map.json"
```
